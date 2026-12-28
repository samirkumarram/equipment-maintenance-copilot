from collections import Counter
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from agent.approvals import decide_plant_manager_approval, decide_supervisor_approval
from agent.image_extraction import extract_machine_details
from agent.service import create_work_order
from api.config import get_settings
from api.schemas import (
    MaintenanceQuestionRequest,
    PlantManagerDecisionRequest,
    WorkOrderCreationResponse,
    WorkOrderDecisionRequest,
    WorkOrderRequest,
)
from cmms.data import ASSETS
from database.models import WorkOrder
from database.session import get_db
from integrations.cmms_client import get_asset_history
from rag.access import UserAccess
from rag.schemas import MaintenanceAnswer
from rag.service import ask_maintenance_question

settings = get_settings()

app = FastAPI(title=settings.app_name, version="0.1.0")

templates = Jinja2Templates(directory="templates")

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
def home(
    request: Request,
    plant: Literal["PUNE", "CHENNAI"] = "PUNE",
    role: Literal["TECHNICIAN", "CERTIFIED_ENGINEER", "SUPERVISOR"] = "TECHNICIAN",
):
    """Render the maintenance copilot home page."""

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "plant": plant,
            "role": role,
        },
    )


@app.get("/health")
def health_check() -> dict[str, str]:
    """Return the API health status."""

    return {"status": "healthy"}


@app.post("/api/maintenance/ask", response_model=MaintenanceAnswer)
def ask_maintenance(
    request: MaintenanceQuestionRequest, db: Annotated[Session, Depends(get_db)]
) -> MaintenanceAnswer:
    """Answer a maintenance question using permitted knowledge."""

    return ask_maintenance_question(question=request.question, user=request.user, db=db)


@app.post(
    "/api/maintenance/work-orders",
    response_model=WorkOrderCreationResponse,
)
def create_maintenance_work_order(
    request: WorkOrderRequest,
    db: Annotated[Session, Depends(get_db)],
) -> WorkOrderCreationResponse:
    """Validate and save a work-order draft."""

    try:
        draft, saved = create_work_order(
            db=db,
            request=request.request,
            user=request.user,
        )

        return WorkOrderCreationResponse(
            draft=draft,
            database_status=saved.status,
        )

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/maintenance/work-orders/{work_order_id}/decision")
def decide_work_order(
    work_order_id: str,
    request: WorkOrderDecisionRequest,
    db: Session = Depends(get_db),  # noqa: B008
):
    try:
        work_order = decide_supervisor_approval(
            db=db,
            work_order_id=work_order_id,
            user=request.user,
            decision=request.decision,
            reason=request.reason,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "work_order_id": work_order.work_order_id,
        "plant": work_order.plant,
        "status": work_order.status,
    }


@app.post("/api/maintenance/work-orders/{work_order_id}/plant-manager-decision")
def decide_plant_manager_work_order(
    work_order_id: str,
    request: PlantManagerDecisionRequest,
    db: Annotated[Session, Depends(get_db)],
):
    """Record a plant-manager decision for a high-value work order."""

    try:
        work_order = decide_plant_manager_approval(
            db=db,
            work_order_id=work_order_id,
            manager_id=request.manager_id,
            plant=request.plant,
            decision=request.decision,
            reason=request.reason,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "work_order_id": work_order.work_order_id,
        "plant": work_order.plant,
        "status": work_order.status,
    }


@app.get("/api/maintenance/work-orders/{work_order_id}")
def get_work_order_status(
    work_order_id: str,
    db: Annotated[Session, Depends(get_db)],
):
    """Return the current status of a work order."""

    work_order = (
        db.query(WorkOrder)
        .filter(WorkOrder.work_order_id == work_order_id)
        .first()
    )

    if work_order is None:
        raise HTTPException(status_code=404, detail="Work order not found.")

    return {
        "work_order_id": work_order.work_order_id,
        "plant": work_order.plant,
        "asset_id": work_order.asset_id,
        "priority": work_order.priority,
        "status": work_order.status,
    }


@app.post("/ui/ask", response_class=HTMLResponse)
def ask_maintenance_ui(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    question: str = Form(...),
    plant: Literal["PUNE", "CHENNAI"] = Form(...),
    role: Literal["TECHNICIAN", "CERTIFIED_ENGINEER", "SUPERVISOR"] = Form(...),
):
    user = UserAccess(
        user_id=f"demo-{plant.lower()}-{role.lower()}",
        plant=plant,
        role=role,
        is_certified=(role == "CERTIFIED_ENGINEER"),
    )

    answer = ask_maintenance_question(
        question=question,
        user=user,
        db=db,
    )

    return templates.TemplateResponse(
        request=request,
        name="partials/answer.html",
        context={"answer": answer},
    )

@app.get("/ui/assets/history", response_class=HTMLResponse)
def asset_history_ui(
    request: Request,
    asset_id: str,
    plant: Literal["PUNE", "CHENNAI"],
):
    try:
        history = get_asset_history(asset_id=asset_id, plant=plant)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from exc

    fault_counts: dict[str, int] = {}

    for fault_code in history.recent_fault_codes:
        fault_counts[fault_code] = fault_counts.get(fault_code, 0) + 1

    repeated_faults = {
        code: count
        for code, count in fault_counts.items()
        if count >= 2
    }

    return templates.TemplateResponse(
        request=request,
        name="partials/asset_history.html",
        context={
            "history": history,
            "repeated_faults": repeated_faults,
        },
    )


@app.post("/ui/images/extract", response_class=HTMLResponse)
async def extract_machine_image_ui(
    request: Request,
    image: Annotated[UploadFile, File()],
):
    content_type = image.content_type or ""
    image_bytes = await image.read()

    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image must be smaller than 10 MB.",
        )

    try:
        extraction = extract_machine_details(
            image_bytes=image_bytes,
            content_type=content_type,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return templates.TemplateResponse(
        request=request,
        name="partials/image_extraction.html",
        context={"extraction": extraction},
    )


@app.get("/ui/supervisor/dashboard", response_class=HTMLResponse)
def supervisor_dashboard_ui(
    request: Request,
    plant: Literal["PUNE", "CHENNAI"],
):
    fault_counts = Counter()

    for asset in ASSETS.values():
        if asset["plant"] == plant:
            fault_counts.update(asset["recent_fault_codes"])

    top_faults = fault_counts.most_common()

    return templates.TemplateResponse(
        request=request,
        name="partials/supervisor_dashboard.html",
        context={
            "plant": plant,
            "top_faults": top_faults,
        },
    )