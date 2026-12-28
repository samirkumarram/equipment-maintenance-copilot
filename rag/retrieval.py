from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import Document, DocumentChunk
from rag.access import UserAccess
from rag.embeddings import generate_embeddings


class RetrievedChunk(BaseModel):
    document_title: str
    machine_model: str
    section: str
    plant: str
    access_level: str
    chunk_index: int
    content: str
    distance: float


def retrieve_chunks(
    question: str, user: UserAccess, db: Session, top_k: int = 3
) -> list[RetrievedChunk]:
    if not question.strip():
        raise ValueError("Question cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    query_embedding = generate_embeddings([question])[0]

    distance = DocumentChunk.embedding.cosine_distance(query_embedding).label("distance")

    statement = (
        select(DocumentChunk, Document, distance)
        .join(Document, DocumentChunk.document_id == Document.id)
        .where(Document.plant == user.plant)
    )

    if not user.can_access_restricted():
        statement = statement.where(Document.access_level == "GENERAL")

    statement = statement.order_by(distance).limit(top_k)

    rows = db.execute(statement).all()

    return [
        RetrievedChunk(
            document_title=document.title,
            machine_model=document.machine_model,
            section=document.section,
            plant=document.plant,
            access_level=document.access_level,
            chunk_index=chunk.chunk_index,
            content=chunk.content,
            distance=float(chunk_distance),
        )
        for chunk, document, chunk_distance in rows
    ]
