from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import TodoRecord
from app.schemas.todo import TodoCreate, TodoRead, TodoUpdate
from app.auth.jwt_handler import get_current_user   # 🔥 ADĂUGAT

router = APIRouter(prefix="/api/todos", tags=["todos"])



# LIST TODOS - doar ale userului logat

@router.get("", response_model=List[TodoRead])
def list_todos(
    done: Optional[bool] = Query(None, description="Filtrează după status"),
    q: Optional[str] = Query(None, description="Caută în titlu (case-insensitive)"),
    skip: int = 0,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user),     # 🔥 ADĂUGAT
):
    query = db.query(TodoRecord).filter(TodoRecord.user_id == user_id)  # 🔥 user filtering

    if done is not None:
        query = query.filter(TodoRecord.done == done)

    if q:
        query = query.filter(TodoRecord.title.ilike(f"%{q}%"))

    return query.order_by(TodoRecord.id.desc()).offset(skip).limit(limit).all()



# GET TODO - doar dacă aparține userului

@router.get("/{todo_id}", response_model=TodoRead)
def get_todo(todo_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user)):
    todo = db.get(TodoRecord, todo_id)

    if not todo or todo.user_id != user_id:      # 🔥 securitate
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ToDo not found")

    return todo



# CREATE TODO - user_id atașat automat

@router.post("", response_model=TodoRead, status_code=status.HTTP_201_CREATED)
def create_todo(
    payload: TodoCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)   
):
    todo = TodoRecord(**payload.dict(), user_id=user_id)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo



# UPDATE TODO - doar dacă aparține userului

@router.put("/{todo_id}", response_model=TodoRead)
def update_todo(todo_id: int, payload: TodoUpdate, db: Session = Depends(get_db), user_id: int = Depends(get_current_user)):
    todo = db.get(TodoRecord, todo_id)

    if not todo or todo.user_id != user_id:     # 🔥 verificare proprietar
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ToDo not found")

    data = payload.dict(exclude_unset=True)
    for k, v in data.items():
        setattr(todo, k, v)

    db.commit()
    db.refresh(todo)
    return todo



@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user)):
    todo = db.get(TodoRecord, todo_id)

    if not todo or todo.user_id != user_id:     # 🔥 verificare proprietar
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ToDo not found")

    db.delete(todo)
    db.commit()
    return None