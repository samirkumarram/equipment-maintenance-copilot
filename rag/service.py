from sqlalchemy.orm import Session

from rag.access import UserAccess
from rag.generation import generate_maintenance_answer
from rag.retrieval import retrieve_chunks
from rag.schemas import MaintenanceAnswer


def ask_maintenance_question(
    question: str, user: UserAccess, db: Session, top_k: int = 3
) -> MaintenanceAnswer:
    """Retrieve permitted knowledge and generate a maintenance answer."""

    chunks = retrieve_chunks(question=question, user=user, db=db, top_k=top_k)

    return generate_maintenance_answer(question=question, chunks=chunks)
