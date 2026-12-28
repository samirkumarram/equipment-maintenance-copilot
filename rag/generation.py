import json
import re

import httpx

from api.config import get_settings
from rag.retrieval import RetrievedChunk
from rag.schemas import GeneratedAnswer, MaintenanceAnswer

SYSTEM_PROMPT = """
You are an equipment maintenance knowledge assistant.

Use only the supplied document excerpts.
Synthetic training documents are valid sources within this training scenario.

Extract information relevant to the user's specific question.

RULES:

1. Include only documented possible causes and recommended checks.
2. When a specific fault code is requested, include only information
   explicitly applicable to that fault code.
3. Ignore causes belonging to other fault codes, even when the
   document compares multiple faults.
4. Do not repeat the same cause or recommended check using
   different wording.
5. Do not invent technical information or citation indices.
6. Preserve applicable safety warnings and escalation instructions.
7. Never invent restricted procedures.
8. If the requested information is unavailable, return empty lists
   and explain what information is missing.
9. Do not discuss document formatting, access-level labels or
   missing section headings in the explanation.
10. Keep explanations concise and relevant to the question.

Recording fault codes, reviewing status panels and collecting
observations are valid checks when supported by the documents.

Return JSON matching the supplied schema.
"""


def build_context(chunks: list[RetrievedChunk]) -> str:
    """Format retrieved chunks with stable, one-based citation indices."""

    sections = []

    for index, chunk in enumerate(chunks, start=1):
        sections.append(
            f"""
[Reference {index}]
Document: {chunk.document_title}
Machine model: {chunk.machine_model}
Section: {chunk.section}
Plant: {chunk.plant}
Access level: {chunk.access_level}
Content: {chunk.content}
"""
        )

    return "\n".join(sections)


def resolve_citations(
    generated: GeneratedAnswer, chunks: list[RetrievedChunk]
) -> MaintenanceAnswer:
    """Validate model references and construct citations from retrieved data."""

    if generated.status == "NOT_FOUND":
        return MaintenanceAnswer(
            status="NOT_FOUND",
            explanation=generated.explanation
            or (
                "The available documents do not contain enough information "
                "to answer this question. Escalate it to a senior engineer."
            ),
        )

    if not generated.citation_indices:
        raise ValueError("An answered response must contain at least one citation")

    if any(index < 1 or index > len(chunks) for index in generated.citation_indices):
        raise ValueError("The model returned an invalid citation index")

    if len(set(generated.citation_indices)) != len(generated.citation_indices):
        raise ValueError("The model returned duplicate citation indices")

    citations = [
        {"document_title": chunks[index - 1].document_title, "section": chunks[index - 1].section}
        for index in generated.citation_indices
    ]

    unique_citations = {
        (citation["document_title"], citation["section"]): citation for citation in citations
    }

    steps_to_check = [step for step in generated.steps_to_check if not is_safety_instruction(step)]

    if not steps_to_check:
        raise ValueError("An answered response must contain at least one safe check step")

    safety_warnings = extract_safety_warnings(chunks)

    return MaintenanceAnswer(
        status="ANSWERED",
        likely_causes=generated.likely_causes,
        steps_to_check=steps_to_check,
        safety_warnings=safety_warnings,
        citations=list(unique_citations.values()),
        explanation=generated.explanation,
    )


def is_safety_instruction(text: str) -> bool:
    """Identify safety restrictions and escalation instructions."""

    patterns = (
        r"\bdo not\b",
        r"\bdon't\b",
        r"\bnever\b",
        r"\bmust not\b",
        r"\bavoid\b",
        r"\bisolation\b",
        r"\blockout\b",
        r"\btagout\b",
        r"\bstop troubleshooting\b",
        r"\bcontact a certified\b",
        r"\bescalate\b",
    )

    return any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns)


def extract_safety_warnings(chunks: list[RetrievedChunk]) -> list[str]:
    """Extract safety and escalation instructions from retrieved documents."""

    warnings = []

    for chunk in chunks:
        sentences = re.split(r"(?<=[.!?])\s+", chunk.content)

        for sentence in sentences:
            clauses = re.split(r",\s*but\s+", sentence, flags=re.IGNORECASE)

            for clause in clauses:
                clause = clause.strip()

                if clause and is_safety_instruction(clause) and clause not in warnings:
                    warnings.append(clause)

    return warnings


def generate_maintenance_answer(question: str, chunks: list[RetrievedChunk]) -> MaintenanceAnswer:
    """Generate and validate a structured maintenance answer using Ollama."""

    if not question.strip():
        raise ValueError("Question cannot be empty")

    if not chunks:
        return MaintenanceAnswer(
            status="NOT_FOUND",
            explanation=(
                "No accessible document evidence was found for this question. "
                "Escalate it to a senior engineer."
            ),
        )

    settings = get_settings()

    context = build_context(chunks)

    user_prompt = f"""
The following excerpts describe synthetic training equipment.

{context}

Question: {question}

Extract the documented possible causes, initial checks, safety warnings
and supporting reference numbers.

Use only the supplied excerpts.
"""

    output_schema = GeneratedAnswer.model_json_schema()

    output_schema["properties"].pop("status", None)

    output_schema["required"] = list(output_schema["properties"])

    payload = {
        "model": settings.chat_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "format": output_schema,
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0.0,
            "num_predict": 768,
        },
    }

    url = f"{settings.ollama_base_url.rstrip('/')}/api/chat"

    with httpx.Client(timeout=180.0) as client:
        for attempt in range(2):
            response = client.post(url, json=payload)
            response.raise_for_status()

            result = response.json()
            content = result.get("message", {}).get("content", "")

            try:
                extracted = json.loads(content)

                if not isinstance(extracted, dict):
                    raise TypeError("Expected a JSON object")

                evidence = GeneratedAnswer.model_validate(
                    {
                        **extracted,
                        "status": "NOT_FOUND",
                    }
                )

                has_evidence = bool(
                    evidence.likely_causes and evidence.steps_to_check and evidence.citation_indices
                )

                generated = GeneratedAnswer.model_validate(
                    {
                        **evidence.model_dump(),
                        "status": "ANSWERED" if has_evidence else "NOT_FOUND",
                    }
                )

                return resolve_citations(generated, chunks)

            except (TypeError, ValueError) as exc:
                if attempt == 1:
                    raise ValueError(
                        "Ollama returned an invalid maintenance answer after one retry"
                    ) from exc

                payload["messages"].append(
                    {
                        "role": "user",
                        "content": (
                            "Correct the JSON response using only supported document evidence. "
                            "Include unique, valid citation indices for the extracted facts. "
                            "Return JSON matching the supplied schema. "
                            f"Validation error: {exc}"
                        ),
                    }
                )

    raise RuntimeError("Maintenance answer generation failed")
