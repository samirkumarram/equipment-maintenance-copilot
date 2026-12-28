import base64
import json

import httpx

from agent.image_schemas import MachineImageExtraction
from api.config import get_settings

IMAGE_EXTRACTION_PROMPT = """
You are an industrial machine nameplate and error-display reader.

Inspect the supplied image and extract only text that is clearly visible.

Rules:
1. Extract the machine model when visible.
2. Extract the fault or error code when visible.
3. Do not infer missing characters or guess values.
4. If a field is not visible or cannot be read, return null.
5. Set confidence to HIGH, MEDIUM, or LOW based on image clarity.
6. Explain briefly what was visible or unclear.
7. Return data matching the supplied JSON schema.
"""


def extract_machine_details(
    image_bytes: bytes,
    content_type: str,
) -> MachineImageExtraction:
    """Extract machine model and fault code from an uploaded image."""

    if not image_bytes:
        raise ValueError("Uploaded image is empty")

    if content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise ValueError("Only JPEG, PNG and WebP images are supported")

    settings = get_settings()

    payload = {
        "model": settings.chat_model,
        "messages": [
            {
                "role": "user",
                "content": IMAGE_EXTRACTION_PROMPT,
                "images": [base64.b64encode(image_bytes).decode("utf-8")],
            }
        ],
        "format": MachineImageExtraction.model_json_schema(),
        "stream": False,
        "think": False,
        "options": {"temperature": 0.1, "num_predict": 256},
    }

    url = f"{settings.ollama_base_url.rstrip('/')}/api/chat"

    try:
        with httpx.Client(timeout=180.0) as client:
            response = client.post(url, json=payload)
            response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise RuntimeError("Image extraction timed out.") from exc
    except httpx.HTTPStatusError as exc:
        raise RuntimeError("Ollama image extraction request failed.") from exc
    except httpx.RequestError as exc:
        raise RuntimeError("Could not connect to Ollama.") from exc

    result = response.json()
    content = result.get("message", {}).get("content", "")

    try:
        return MachineImageExtraction.model_validate_json(content)
    except (ValueError, json.JSONDecodeError) as exc:
        raise ValueError("Ollama returned invalid image extraction data.") from exc