from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
import logging

app = FastAPI()
logger = logging.getLogger(__name__)

class Task(BaseModel):
    id: int
    title: str
    completed: bool = False

tasks: List[Task] = []

# Health check endpoints for Kyma deployment
@app.get("/ready")
def readiness():
    """Readiness probe for Kubernetes"""
    return {"status": "ready"}

@app.get("/healthz")
def liveness():
    """Liveness probe for Kubernetes"""
    return {"status": "healthy"}

@app.get("/")
def root():
    return {"message": "Task Manager API is running"}

@app.get("/tasks")
def get_tasks():
    return tasks

@app.post("/tasks")
def create_task(task: Task):
    tasks.append(task)
    return task

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    global tasks
    tasks = [task for task in tasks if task.id != task_id]
    return {"message": "Task deleted"}