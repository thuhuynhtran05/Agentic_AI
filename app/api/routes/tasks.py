from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
from app.models.schemas import Task, TaskCreate, TaskUpdate
from app.dependencies import get_task_store
from typing import List

router = APIRouter()


@router.get("/", response_model=List[Task])
async def list_tasks(task_store: dict = Depends(get_task_store)):
    return list(task_store.values())


@router.post("/", response_model=Task)
async def create_task(payload: TaskCreate, task_store: dict = Depends(get_task_store)):
    task = Task(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
    )
    task_store[task.id] = task
    return task


@router.get("/{task_id}", response_model=Task)
async def get_task(task_id: str, task_store: dict = Depends(get_task_store)):
    task = task_store.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=Task)
async def update_task(task_id: str, update: TaskUpdate, task_store: dict = Depends(get_task_store)):
    task = task_store.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if update.status is not None:
        task.status = update.status
    if update.result is not None:
        task.result = update.result
    if update.priority is not None:
        task.priority = update.priority
    task.updated_at = datetime.utcnow()
    return task


@router.delete("/{task_id}")
async def delete_task(task_id: str, task_store: dict = Depends(get_task_store)):
    if task_id not in task_store:
        raise HTTPException(status_code=404, detail="Task not found")
    del task_store[task_id]
    return {"message": f"Task {task_id} deleted"}
