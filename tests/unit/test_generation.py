import pytest

from rag.generation import (
    extract_safety_warnings,
    generate_maintenance_answer,
    resolve_citations,
)
from rag.retrieval import RetrievedChunk
from rag.schemas import GeneratedAnswer


@pytest.fixture
def retrieved_chunks():
    return [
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


def test_resolve_valid_citation(retrieved_chunks):
    generated = GeneratedAnswer(
        status="ANSWERED",
        likely_causes=["Possible sensor feedback mismatch"],
        steps_to_check=["Review sensor feedback"],
        safety_warnings=["Do not enter guarded areas"],
        citation_indices=[1],
    )

    answer = resolve_citations(generated, retrieved_chunks)

    assert answer.status == "ANSWERED"
    assert len(answer.citations) == 1
    assert answer.citations[0].document_title == ("Filler FX-200 Troubleshooting Guide")


def test_reject_invalid_citation_index(retrieved_chunks):
    generated = GeneratedAnswer(
        status="ANSWERED",
        likely_causes=["Possible sensor feedback mismatch"],
        steps_to_check=["Review sensor feedback"],
        citation_indices=[2],
    )

    with pytest.raises(ValueError, match="invalid citation index"):
        resolve_citations(generated, retrieved_chunks)


def test_reject_duplicate_citation_indices(retrieved_chunks):
    generated = GeneratedAnswer(
        status="ANSWERED",
        likely_causes=["Possible sensor feedback mismatch"],
        steps_to_check=["Review sensor feedback"],
        citation_indices=[1, 1],
    )

    with pytest.raises(ValueError, match="duplicate citation indices"):
        resolve_citations(generated, retrieved_chunks)


def test_not_found_response_has_no_citations(retrieved_chunks):
    generated = GeneratedAnswer(
        status="NOT_FOUND",
        citation_indices=[],
        explanation="The documents do not cover this fault.",
    )

    answer = resolve_citations(generated, retrieved_chunks)

    assert answer.status == "NOT_FOUND"
    assert answer.citations == []
    assert answer.likely_causes == []


def test_empty_chunks_return_not_found_without_ollama():
    answer = generate_maintenance_answer(
        question="How do I troubleshoot an unknown fault?",
        chunks=[],
    )

    assert answer.status == "NOT_FOUND"
    assert answer.citations == []
    assert "No accessible document evidence" in answer.explanation


def test_safety_warnings_are_extracted_from_source_documents():
    chunk = RetrievedChunk(
        document_title="Filler FX-200 Troubleshooting Guide",
        machine_model="FX-200",
        section="Section 1 - Fault E-41",
        plant="PUNE",
        access_level="GENERAL",
        chunk_index=0,
        content=(
            "Synthetic training document. "
            "Fault E-41 indicates a possible sensor feedback mismatch. "
            "Record the displayed fault and check the machine status panel. "
            "Inspect the sensor area visually, but do not reach into moving equipment. "
            "Follow the plant-approved isolation procedure before any physical inspection "
            "requiring access to guarded areas. "
            "If the fault persists, stop troubleshooting and contact a certified "
            "maintenance engineer."
        ),
        distance=0.1,
    )

    generated = GeneratedAnswer(
        status="ANSWERED",
        likely_causes=["Possible sensor feedback mismatch"],
        steps_to_check=[
            "Check the machine status panel.",
            "Do not reach into moving equipment.",
            "Follow the plant-approved isolation procedure before physical inspection.",
        ],
        safety_warnings=["Generic model-generated warning"],
        citation_indices=[1],
    )

    answer = resolve_citations(generated, [chunk])

    assert answer.steps_to_check == ["Check the machine status panel."]
    assert answer.safety_warnings == extract_safety_warnings([chunk])
    assert len(answer.safety_warnings) == 3
    assert "Generic model-generated warning" not in answer.safety_warnings
