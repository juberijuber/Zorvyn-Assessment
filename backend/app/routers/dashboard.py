from fastapi import APIRouter, Depends, Query
from typing import Optional
from app.services import dashboard_service
from app.dependencies import require_role

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

# All dashboard endpoints require at least analyst access
analyst_or_admin = Depends(require_role("analyst", "admin"))


@router.get("/summary", summary="Financial summary (Analyst, Admin)")
def summary(
    date_from: Optional[str] = Query(None, description="From date YYYY-MM-DD"),
    date_to: Optional[str] = Query(None, description="To date YYYY-MM-DD"),
    _: dict = analyst_or_admin,
):
    """
    Returns total income, total expenses, net balance, and total record count.
    Optionally filtered by date range.
    """
    return dashboard_service.get_summary(date_from=date_from, date_to=date_to)


@router.get("/by-category", summary="Category-wise totals (Analyst, Admin)")
def by_category(
    type: Optional[str] = Query(None, description="Filter by 'income' or 'expense'"),
    _: dict = analyst_or_admin,
):
    """Returns the sum of amounts grouped by category and type."""
    return dashboard_service.get_by_category(record_type=type)


@router.get("/trends", summary="Monthly trends (Analyst, Admin)")
def trends(
    year: Optional[int] = Query(None, description="Year to filter (e.g. 2024)"),
    _: dict = analyst_or_admin,
):
    """Returns monthly income vs expense breakdown for chart rendering."""
    return dashboard_service.get_monthly_trends(year=year)


@router.get("/recent", summary="Recent activity (Analyst, Admin)")
def recent(
    limit: int = Query(10, ge=1, le=50, description="Number of recent records to return"),
    _: dict = analyst_or_admin,
):
    """Returns the most recently created financial records with creator info."""
    return dashboard_service.get_recent_activity(limit=limit)
