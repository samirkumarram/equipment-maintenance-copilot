from rag import service
from rag.access import UserAccess
from rag.retrieval import RetrievedChunk
from rag.schemas import Citation, MaintenanceAnswer


def test_ask_maintenance_question_connects_retrieval_and_generation(monkeypatch):
    user = UserAccess(
        user_id="pune-tech-01",
        plant="PUNE",
        role="TECHNICIAN",
    )

    question = "Filler FX-200 is showing fault E-41."

    chunks = [
        RetrievedChunk(
            document_title="Filler FX-200 Troubleshooting Guide",
            machine_model="FX-200",
            section="Section 1 - Fault E-41",
            plant="PUNE",
            access_level="GENERAL",
            chunk_index=0,
            content="Possible sensor feedback mismatch.",
            distance=0.1,
        )
    ]

    expected_answer = MaintenanceAnswer(
        status="ANSWERED",
        likely_causes=["Possible sensor feedback mismatch"],
        steps_to_check=["Check the machine status panel"],
        safety_warnings=[],
        citations=[
            Citation(
                document_title="Filler FX-200 Troubleshooting Guide",
                section="Section 1 - Fault E-41",
            )
        ],
    )

    retrieval_calls = {}
    generation_calls = {}

    def fake_retrieve_chunks(question, user, db, top_k):
        retrieval_calls["question"] = question
        retrieval_calls["user"] = user
        retrieval_calls["db"] = db
        retrieval_calls["top_k"] = top_k
        return chunks

    def fake_generate_answer(question, chunks):
        generation_calls["question"] = question
        generation_calls["chunks"] = chunks
        return expected_answer

    monkeypatch.setattr(service, "retrieve_chunks", fake_retrieve_chunks)
    monkeypatch.setattr(service, "generate_maintenance_answer", fake_generate_answer)

    answer = service.ask_maintenance_question(
        question=question,
        user=user,
        db=None,
        top_k=5,
    )

    assert retrieval_calls["question"] == question
    assert retrieval_calls["user"] == user
    assert retrieval_calls["db"] is None
    assert retrieval_calls["top_k"] == 5

    assert generation_calls["question"] == question
    assert generation_calls["chunks"] == chunks

    assert answer == expected_answer
