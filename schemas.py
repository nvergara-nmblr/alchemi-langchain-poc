from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from datetime import datetime

class EmbeddingBase(BaseModel):
    embedding: List[float]
    owner: Optional[str] = None
    type: Optional[str] = None

class EmbeddingCreate(EmbeddingBase):
    pass

class EmbeddingResponse(EmbeddingBase):
    id: UUID
    created_at: datetime

    class Config:
        orm_mode = True

class PaginatedEmbeddingResponse(BaseModel):
    results: List[EmbeddingResponse]
    total_pages: int
    current_page: int