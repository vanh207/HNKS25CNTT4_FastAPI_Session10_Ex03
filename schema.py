from pydantic import BaseModel, Field
from typing import Generic, TypeVar
# from datetime import datetime

T = TypeVar("T")

class InventoryInputCreate(BaseModel):
    warehouse_code: str = Field(..., min_length=1)
    location: str = Field(..., min_length=1)
    
class ResponsiveAPI(BaseModel, Generic[T]):
    status_code: int
    message: str 
    error: str | None  = None 
    timestamp: str
    data: T | None = None 
    path: str