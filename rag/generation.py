import json
import re

import httpx

from api.config import get_settings
from rag.retrieval import RetrievedChunk
from rag.schemas import GeneratedAnswer, MaintenanceAnswer

SYSTEM_PROMPT = """
You are an equipment maintenance knowledge assistant.

Answer the user's question using only the supplied document excerpts.

EVIDENCE:
- Treat synthetic training documents as valid knowledge sources.
- Ignore disclaimers about documents being fictional when evaluating
  their technical content.
- Use relevant information even if the document does not describe
  every possible cause or troubleshooting step.
- Return NOT_FOUND only when the excerpts contain no useful information
  relevant to the question.
- Never invent technical facts or use outside knowledge.

OUTPUT RULES:
- Return data matching the supplied JSON schema.
- For ANSWERED, provide at least one supported likely cause,
  at least one supported check step, and valid citation indices.
- For NOT_FOUND, use empty lists and empty citation indices.
- Never invent citation indices.

FIELD DEFINITIONS:
- likely_causes: causes explicitly supported by the excerpts.
- steps_to_check: affirmative checks and inspection actions.
- safety_warnings: prohibitions, isolation requirements, and instructions
  to stop troubleshooting or contact a certified engineer.

SAFETY:
- Never recommend reaching into moving equipment.
- Never recommend bypassing guards or approved isolation procedures.
- Preserve all applicable safety warnings and escalation instructions
  from the excerpts.
- Do not provide restricted procedures unless they are present in
  the supplied excerpts. Retrieval permissions are enforced by
  the application.

Use concise, plain language.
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
Question: {question}

Retrieved document excerpts: {context}

Answer using only these excerpts.
"""

    payload = {
        "model": settings.chat_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "format": GeneratedAnswer.model_json_schema(),
        "stream": False,
        "think": False,
        "options": {"temperature": 0.1, "num_predict": 512},
    }

    url = f"{settings.ollama_base_url.rstrip('/')}/api/chat"

    with httpx.Client(timeout=180.0) as client:
        for attempt in range(2):
            response = client.post(url, json=payload)
            response.raise_for_status()

            result = response.json()
            content = result.get("message", {}).get("content", "")

            try:
                generated = GeneratedAnswer.model_validate_json(content)
                return resolve_citations(generated, chunks)

            except (ValueError, json.JSONDecodeError) as exc:
                if attempt == 1:
                    raise ValueError(
                        "Ollama returned an invalid maintenance answer after one retry"
                    ) from exc

                payload["messages"].append(
                    {
                        "role": "user",
                        "content": (
                            "Your previous JSON response failed application validation. "
                            "Correct the response and return valid JSON only. "
                            "Follow these rules carefully:\n"
                            "1. Include every field required by the JSON schema.\n"
                            "2. If status is ANSWERED, citation_indices must contain at "
                            "least one valid reference number from the supplied excerpts.\n"
                            "3. Reference numbers start at 1 and correspond to the "
                            "numbered excerpts in the original prompt.\n"
                            "4. If status is NOT_FOUND, citation_indices must be an empty list.\n"
                            "5. Do not invent citation indices or document references.\n"
                            f"Application validation error: {exc}"
                        ),
                    }
                )

    raise RuntimeError("Maintenance answer generation failed")
