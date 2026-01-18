from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel):
    name: str

class UserOut(BaseModel):
    id: int
    name: str
    profile_url: Optional[str] = None

    class Config:
        from_attributes = True