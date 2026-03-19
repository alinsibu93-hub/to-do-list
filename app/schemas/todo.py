
from pydantic import BaseModel, Field
from typing import Optional


class TodoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    done: bool = False  

class TodoCreate(TodoBase):
    pass

class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    done: Optional[bool] = None
    user_id: Optional[int] = None

class TodoRead(TodoBase):
    id: int

    class Config:
        from_attributes = True  
