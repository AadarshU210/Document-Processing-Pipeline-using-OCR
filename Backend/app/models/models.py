from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship
from enum import Enum

if TYPE_CHECKING:
    from typing import List


class DocumentStatus(str, Enum):
    UPLOADED = "New"
    PROCESSING = "In-Progress"
    COMPLETED = "Completed"
    FAILED = "Failed"


class Document(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    filename: str
    uploaded_at: datetime = Field(default_factory=datetime.now)
    status: DocumentStatus = Field(default=DocumentStatus.UPLOADED)
    
    pages: list["Page"] = Relationship(back_populates="document", sa_relationship_kwargs={"lazy": "selectin"})


class Page(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    document_id: int = Field(foreign_key="document.id")
    page_number: int
    raw_image_path: str
    enhanced_image_path: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    
    document: "Document" = Relationship(back_populates="pages", sa_relationship_kwargs={"lazy": "selectin"})
    ocr_items: list["OCRItem"] = Relationship(back_populates="page", sa_relationship_kwargs={"lazy": "selectin"})


class OCRItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    page_id: int = Field(foreign_key="page.id")
    text: str
    bbox_xmin: float
    bbox_ymin: float
    bbox_xmax: float
    bbox_ymax: float
    confidence: Optional[float] = None
    bbox_type: Optional[str] = None
    
    page: "Page" = Relationship(back_populates="ocr_items", sa_relationship_kwargs={"lazy": "selectin"})