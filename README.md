## Day 1 – Mon 7 Dec: Health route
- Built: GET /health in main.py
- Ran: uv run uvicorn main:app --reload → /docs works
- Problem: uv not on PATH → full path workaround
- Fix: (pending, fix later after restart)
- Teaching note: students will likely hit PATH issues on Windows. Show them the full-path command first.

TaskCreate is the input shape. Pydantic checks it, so a missing title gets rejected with a 422 error automatically.
Task adds an id for the stored version.
tasks is a plain Python list. It lives in memory, so it resets when the server restarts. That's intentional until Day 6.
status_code=201 tells the client the resource was created.

find_task is a helper function. Three routes need the same lookup, so it lives in one place.
HTTPException(404) is how FastAPI returns "not found." It's raised, not returned.
TaskUpdate has optional fields. exclude_unset=True means PATCH only changes the fields the client actually sent.
204 means success with no body, which is the usual response for DELETE.

Test in /docs
POST /tasks with {"title": "Write notes"}. Expect 201.
GET /tasks/1. Expect the task. If the id is different, use the id from the response.
PATCH /tasks/1 with {"done": true}. Expect the task with done: true and the title unchanged.
GET /tasks/999. Expect 404. Note this in your notes.
DELETE /tasks/1. Expect 204. Then GET /tasks should be empty.

Problem: PATCH and DELETE returned 404 in /docs. Cause: the id no longer existed. Fix: use an id from GET /tasks.
Problem: <id> typed literally gives 422. Teaching point: FastAPI validates path parameters before your code runs.

async def: marks a function that can pause while waiting, such as for a database, so the server can handle other requests meanwhile. In this code it changes nothing yet, because nothing waits.
Decorator: @app.get(...) registers the function as the handler for that URL and method. It wraps the function without changing its body.

Built: done filter on GET /tasks, all routes async def
Problem: ?done=true returned nothing. Cause: no completed tasks existed yet. Fix: create one with "done": true.
Teaching note: async def changes nothing here because nothing waits. It matters once a database call is added on Day 6.

Problem: permission denied for table tasks. Cause: the backend role had no table privileges. Fix: the grant statements in the SQL Editor.
Teaching note: table privileges are a separate check from RLS. A new table may need the grant even when the key is correct.

RUN COMMAND: Invoke-RestMethod http://127.0.0.1:8000/tasks