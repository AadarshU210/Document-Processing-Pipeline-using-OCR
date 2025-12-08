from datetime import datetime
from fileinput import filename
from typing import List
from pydantic import BaseModel

class PageRead(BaseModel):
    id:int
    page_number:int
    raw_image_path:str
    enhanced_image_path:str | None = None

    class Config:
        from_attributes = True

class DocumentRead(BaseModel):
    id:int
    filename:str
    uploaded_at:datetime
    pages:List[PageRead]

    class Config:
        from_attributes = True