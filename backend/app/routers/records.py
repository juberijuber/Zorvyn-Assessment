from fastapi import APIRouter, Depends, Query
from typing import Optional
from datetime import date
from app.models.record import RecordCreate, RecordUpdate, RecordResponse, RecordFilters, RecordType
from app.services import record_service
from app.dependencies import get_current_user, require_role

router = APIRouter(prefix="/records", tags=["Financial Records"])


@router.get("/", summary="List records (All roles)")
def list_records(
    type: Optional[RecordType] = Query(None, description="Filter by income or expense"),
    category: Optional[str] = Query(None, description="Filter by category name"),
    date_from: Optional[date] = Query(None, description="Filter from date (YYYY-MM-DD)"),
    date_to: Optional[date] = Query(None, description="Filter to date (YYYY-MM-DD)"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    _: dict = Depends(get_current_user),
):
    """
    List financial records with optional filters.
    Accessible by all authenticated roles (viewer, analyst, admin).
    """
    filters = RecordFilters(
        type=type, category=category,
        date_from=date_from, date_to=date_to,
        page=page, limit=limit,
    )
    return record_service.get_records(filters)


@router.get("/{record_id}", response_model=RecordResponse, summary="Get record by ID (All roles)")
def get_record(record_id: int, _: dict = Depends(get_current_user)):
    return record_service.get_record_by_id(record_id)


@router.post("/", response_model=RecordResponse, status_code=201, summary="Create record (Analyst, Admin)")
def create_record(
    data: RecordCreate,
    current_user: dict = Depends(require_role("analyst", "admin")),
):
    return record_service.create_record(data, created_by=current_user["id"])


@router.put("/{record_id}", response_model=RecordResponse, summary="Update record (Analyst, Admin)")
def update_record(
    record_id: int,
    data: RecordUpdate,
    _: dict = Depends(require_role("analyst", "admin")),
):
    return record_service.update_record(record_id, data)


@router.delete("/{record_id}", response_model=RecordResponse, summary="Soft delete record (Admin)")
def delete_record(
    record_id: int,
    _: dict = Depends(require_role("admin")),
):
    """Marks the record as deleted (soft delete). Data is preserved in the database."""
    return record_service.soft_delete_record(record_id)
