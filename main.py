from datetime import datetime          # to stamp each task with the time it was created
from typing import Optional            # to say "this value is allowed to be missing/None"

from fastapi import FastAPI, HTTPException, status
#   FastAPI       -> the class that creates our app
#   HTTPException -> lets us send clean error responses (like 404)
#   status        -> named status codes, so we write HTTP_201_CREATED instead of a bare 201

from pydantic import BaseModel, Field
#   BaseModel -> the base class for defining data shapes
#   Field     -> adds validation rules (min length, max length, examples)


app = FastAPI(
    title="Task Manager API",
    description="A simple REST API to create, read, update and delete tasks. Used as a Backend for Android application.",
    version="1.0.0",
)

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, examples=["Finish FastAPI project"])
    #   str            -> title must be text
    #   ...            -> means REQUIRED (the client must send it)
    #   min_length=1   -> an empty title "" is rejected
    #   max_length=100 -> stops absurdly long titles

    description: Optional[str] = Field(None, max_length=500)
    #   Optional + default None -> the client can leave it out entirely

    completed: bool = False
    #   default False -> a new task starts as "not done" unless the client says otherwise


class Task(TaskCreate):
    id: int
    created_at: datetime

tasks_db: dict[int, Task] = {}   # key = task id, value = the Task object
next_id = 1                      # the id the next new task will get

@app.get("/")
def home():
    return {"message": "Welcome to the Task Manager API! Visit /docs to try it out."}

@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate):
    global next_id                      # we're going to change the module-level counter
    new_task = Task(
        id=next_id,                     # server assigns the id
        created_at=datetime.now(),      # server stamps the time
        **task.model_dump()             # unpack title, description, completed from the request
    )
    tasks_db[next_id] = new_task        # save it
    next_id += 1                        # get the next id ready
    return new_task

@app.get("/tasks", response_model=list[Task])
def get_all_tasks(completed: Optional[bool] = None):
    tasks = list(tasks_db.values())                       # all Task objects
    if completed is not None:                             # did the client ask for a filter?
        tasks = [t for t in tasks if t.completed == completed]
    return tasks


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    task = tasks_db.get(task_id)          # .get() returns None instead of crashing if missing
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task

@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, updated: TaskCreate):
    existing = tasks_db.get(task_id)
    if existing is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    new_version = Task(
        id=task_id,                        # keep the same id
        created_at=existing.created_at,    # keep the original creation time
        **updated.model_dump()             # take the new title/description/completed
    )
    tasks_db[task_id] = new_version
    return new_version


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    del tasks_db[task_id]