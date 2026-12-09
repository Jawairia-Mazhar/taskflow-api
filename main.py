import os
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from pydantic import BaseModel
from db import supabase

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

gemini = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

class TaskCreate(BaseModel):
    title: str
    done: bool = False

class TaskUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None

class Task(TaskCreate):
    id: int

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/tasks", response_model=list[Task])
async def list_tasks(done: bool | None = None):
    query = supabase.table("tasks").select("*")
    if done is not None:
        query = query.eq("done", done)
    return query.execute().data

@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
async def create_task(payload: TaskCreate):
    result = supabase.table("tasks").insert(payload.model_dump()).execute()
    return result.data[0]


@app.get("/tasks/summary")
async def summarise_tasks():
    result = supabase.table("tasks").select("*").execute()
    titles = [f"- {t['title']} ({'done' if t['done'] else 'pending'})" for t in result.data]
    if not titles:
        return {"summary": "No tasks yet."}
    response = gemini.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Summarise these tasks in two short sentences:\n" + "\n".join(titles),
    )
    return {"summary": response.text}

@app.get("/tasks/{task_id}", response_model=Task)
async def get_task(task_id: int):
    result = supabase.table("tasks").select("*").eq("id", task_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Task not found")
    return result.data[0]

@app.patch("/tasks/{task_id}", response_model=Task)
async def update_task(task_id: int, payload: TaskUpdate):
    changes = payload.model_dump(exclude_unset=True)
    result = supabase.table("tasks").update(changes).eq("id", task_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Task not found")
    return result.data[0]

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int):
    result = supabase.table("tasks").delete().eq("id", task_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Task not found")

