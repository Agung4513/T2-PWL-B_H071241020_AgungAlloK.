from pydantic import BaseModel

class ItemResponse(BaseModel):
    id: int
    title: str
    description: str | None = None

    class Config:
        orm_mode = True 

from pydantic import BaseModel

class ItemCreate(BaseModel):
    title: str
    description: str

class ItemResponse(BaseModel):
    id: int
    title: str
    description: str

    class Config:
        orm_mode = True 