import re

from pydantic import BaseModel
from sqlalchemy import or_, select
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
    question: str,
    user: UserAccess,
    db: Session,
    top_k: int = 3,
) -> list[RetrievedChunk]:

    if not question.strip():
        raise ValueError("Question cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    restricted_document_request = bool(
        re.search(
            r"\brestricted\s+(?:[\w-]+\s+){0,8}"
            r"(?:sops?|procedures?|instructions?)\b",
            question,
            re.IGNORECASE,
        )
    )

    if restricted_document_request and not user.can_access_restricted():
        return []

    query_embedding = generate_embeddings([question])[0]

    distance = DocumentChunk.embedding.cosine_distance(query_embedding).label("distance")

    statement = (
        select(DocumentChunk, Document, distance)
        .join(Document, DocumentChunk.document_id == Document.id)
        .where(Document.plant == user.plant)
    )

    # Enforce role-based access.

    if not user.can_access_restricted():
        statement = statement.where(Document.access_level == "GENERAL")

    if restricted_document_request:
        statement = statement.where(Document.access_level == "RESTRICTED")

    # Identify explicitly requested machine models.

    machine_models = set(re.findall(r"\b[A-Z]{2,}-\d+\b", question.upper()))

    if machine_models:
        statement = statement.where(Document.machine_model.in_(machine_models))

    # Identify explicitly requested fault codes.

    fault_codes = set(re.findall(r"\b[A-Z]-\d+\b", question.upper()))

    if len(fault_codes) == 1:
        fault_code = next(iter(fault_codes))
        fault_pattern = rf"\m{re.escape(fault_code)}\M"

        fault_statement = statement.where(
            or_(
                Document.title.op("~*")(fault_pattern),
                Document.section.op("~*")(fault_pattern),
            )
        )

        rows = db.execute(fault_statement.order_by(distance).limit(top_k)).all()

        # Support fault codes mentioned inside general manuals.

        if not rows:
            content_statement = statement.where(DocumentChunk.content.op("~*")(fault_pattern))

            rows = db.execute(content_statement.order_by(distance).limit(top_k)).all()

    else:
        rows = db.execute(statement.order_by(distance).limit(top_k)).all()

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
