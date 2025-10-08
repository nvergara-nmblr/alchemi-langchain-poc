import logging
import time
from fastapi import FastAPI, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
import models
import schemas
from database import SessionLocal, engine, get_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    logger.info(
        f"Request completed: method={request.method} path={request.url.path} status_code={response.status_code} latency={duration:.3f}s"
    )
    return response

@app.post("/embeddings/", response_model=schemas.EmbeddingResponse)
def create_embedding(embedding: schemas.EmbeddingCreate, db: Session = Depends(get_db)):
    db_embedding = models.Embedding(
        embedding=embedding.embedding,
        owner=embedding.owner,
        type=embedding.type
    )
    db.add(db_embedding)
    db.commit()
    db.refresh(db_embedding)
    return db_embedding

@app.get("/embeddings/{embedding_id}", response_model=schemas.EmbeddingResponse)
def read_embedding(embedding_id: UUID, db: Session = Depends(get_db)):
    db_embedding = db.query(models.Embedding).filter(models.Embedding.id == embedding_id).first()
    if db_embedding is None:
        raise HTTPException(status_code=404, detail="Embedding not found")
    return db_embedding

@app.put("/embeddings/{embedding_id}", response_model=schemas.EmbeddingResponse)
def update_embedding(embedding_id: UUID, embedding: schemas.EmbeddingCreate, db: Session = Depends(get_db)):
    db_embedding = db.query(models.Embedding).filter(models.Embedding.id == embedding_id).first()
    if db_embedding is None:
        raise HTTPException(status_code=404, detail="Embedding not found")

    update_data = embedding.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_embedding, key, value)

    db.add(db_embedding)
    db.commit()
    db.refresh(db_embedding)
    return db_embedding

@app.delete("/embeddings/{embedding_id}", status_code=204)
def delete_embedding(embedding_id: UUID, db: Session = Depends(get_db)):
    db_embedding = db.query(models.Embedding).filter(models.Embedding.id == embedding_id).first()
    if db_embedding is None:
        raise HTTPException(status_code=404, detail="Embedding not found")
    db.delete(db_embedding)
    db.commit()
    return {"ok": True}

@app.get("/list", response_model=schemas.PaginatedEmbeddingResponse)
def list_embeddings(page: int = 1, length: int = 10, db: Session = Depends(get_db)):
    if page < 1:
        page = 1
    if length < 1:
        length = 1

    offset = (page - 1) * length
    total_records = db.query(models.Embedding).count()
    total_pages = (total_records + length - 1) // length

    db_embeddings = db.query(models.Embedding).offset(offset).limit(length).all()

    return {
        "results": db_embeddings,
        "total_pages": total_pages,
        "current_page": page,
    }