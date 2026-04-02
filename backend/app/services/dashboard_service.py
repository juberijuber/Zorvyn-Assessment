from app.database import fetch_one, fetch_all
from typing import Optional


def get_summary(date_from: Optional[str] = None, date_to: Optional[str] = None) -> dict:
    """Total income, total expenses, and net balance."""
    conditions = ["is_deleted = FALSE"]
    params: list = []

    if date_from:
        conditions.append("date >= %s")
        params.append(date_from)
    if date_to:
        conditions.append("date <= %s")
        params.append(date_to)

    where = " AND ".join(conditions)

    row = fetch_one(
        f"""
        SELECT
            COALESCE(SUM(CASE WHEN type = 'income'  THEN amount ELSE 0 END), 0) AS total_income,
            COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS total_expenses,
            COALESCE(SUM(CASE WHEN type = 'income'  THEN amount
                              WHEN type = 'expense' THEN -amount END), 0)       AS net_balance,
            COUNT(*) AS total_records
        FROM financial_records WHERE {where}
        """,
        tuple(params),
    )
    return row


def get_by_category(record_type: Optional[str] = None) -> list[dict]:
    """Totals grouped by category (optionally filtered by income/expense)."""
    conditions = ["is_deleted = FALSE"]
    params: list = []

    if record_type:
        conditions.append("type = %s")
        params.append(record_type)

    where = " AND ".join(conditions)

    return fetch_all(
        f"""
        SELECT category, type,
               COALESCE(SUM(amount), 0) AS total,
               COUNT(*) AS count
        FROM financial_records WHERE {where}
        GROUP BY category, type
        ORDER BY total DESC
        """,
        tuple(params),
    )


def get_monthly_trends(year: Optional[int] = None) -> list[dict]:
    """Monthly income vs expense for a given year (default: current year)."""
    conditions = ["is_deleted = FALSE"]
    params: list = []

    if year:
        conditions.append("EXTRACT(YEAR FROM date) = %s")
        params.append(year)

    where = " AND ".join(conditions)

    return fetch_all(
        f"""
        SELECT
            TO_CHAR(date, 'YYYY-MM') AS month,
            COALESCE(SUM(CASE WHEN type = 'income'  THEN amount ELSE 0 END), 0) AS income,
            COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS expenses
        FROM financial_records WHERE {where}
        GROUP BY TO_CHAR(date, 'YYYY-MM')
        ORDER BY month ASC
        """,
        tuple(params),
    )


def get_recent_activity(limit: int = 10) -> list[dict]:
    """Most recently created or updated active records."""
    return fetch_all(
        """
        SELECT fr.id, fr.amount, fr.type, fr.category, fr.date, fr.notes,
               fr.created_at, u.name AS created_by_name
        FROM financial_records fr
        LEFT JOIN users u ON u.id = fr.created_by
        WHERE fr.is_deleted = FALSE
        ORDER BY fr.created_at DESC
        LIMIT %s
        """,
        (limit,),
    )
