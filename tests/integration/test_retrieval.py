import pytest
from sqlalchemy import select

from database.models import DocumentChunk
from database.session import SessionLocal
from rag.access import UserAccess
from rag.retrieval import retrieve_chunks


@pytest.mark.parametrize(
    ("user", "expect_restricted"),
    [
        (
            UserAccess(
                user_id="tech-pune-01",
                plant="PUNE",
                role="TECHNICIAN",
            ),
            False,
        ),
        (
            UserAccess(
                user_id="engineer-pune-01",
                plant="PUNE",
                role="CERTIFIED_ENGINEER",
                is_certified=True,
            ),
            True,
        ),
        (
            UserAccess(
                user_id="engineer-pune-02",
                plant="PUNE",
                role="CERTIFIED_ENGINEER",
                is_certified=False,
            ),
            False,
        ),
        (
            UserAccess(
                user_id="supervisor-pune-01",
                plant="PUNE",
                role="SUPERVISOR",
            ),
            True,
        ),
        (
            UserAccess(
                user_id="supervisor-chennai-01",
                plant="CHENNAI",
                role="SUPERVISOR",
            ),
            True,
        ),
    ],
)
def test_retrieval_respects_plant_and_access_permissions(
    user,
    expect_restricted,
    monkeypatch,
):
    with SessionLocal() as db:
        query_embedding = db.scalar(select(DocumentChunk.embedding).limit(1))

        assert query_embedding is not None, (
            "No document embeddings found. Run document ingestion first."
        )

        # Reuse a real stored vector instead of calling Ollama.
        monkeypatch.setattr(
            "rag.retrieval.generate_embeddings",
            lambda texts: [query_embedding],
        )

        results = retrieve_chunks(
            question="Test retrieval permissions",
            user=user,
            db=db,
            top_k=100,
        )

        assert results, "Expected retrieval results, but none were returned."

        # No result may belong to another plant.
        assert all(result.plant == user.plant for result in results)

        restricted_results = [result for result in results if result.access_level == "RESTRICTED"]

        if expect_restricted:
            assert restricted_results, "Expected restricted documents to be accessible."
        else:
            assert not restricted_results, (
                "Restricted documents were returned to an unauthorized user."
            )
