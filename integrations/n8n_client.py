import logging

import httpx

from api.config import get_settings

logger = logging.getLogger(__name__)


def notify_pending_work_order(payload: dict[str, object]) -> None:
    """Send a pending work-order notification to the n8n webhook."""
    settings = get_settings()

    try:
        response = httpx.post(
            settings.n8n_webhook_url,
            json=payload,
            timeout=10.0,
        )
        response.raise_for_status()
        logger.info(
            "n8n notification sent for work order %s",
            payload.get("work_order_id"),
        )
    except httpx.HTTPError:
        logger.exception(
            "Failed to send n8n notification for work order %s",
            payload.get("work_order_id"),
        )