from app.database import fetch_one, fetch_all, execute
from app.models.record import RecordCreate, RecordUpdate, RecordFilters
from fastapi import HTTPException


def _base_select() -> str:
    return """
        SELECT id, created_by, amount, type, category, date, notes,
               is_deleted, created_at, updated_at
        FROM financial_records
        WHERE is_deleted = FALSE
    """


def get_records(filters: RecordFilters) -> dict:
    conditions = ["is_deleted = FALSE"]
    params: list = []

    if filters.type:
        conditions.append("type = %s")
        params.append(filters.type.value)
    if filters.category:
        conditions.append("LOWER(category) = LOWER(%s)")
        params.append(filters.category)
    if filters.date_from:
        conditions.append("date >= %s")
        params.append(filters.date_from)
    if filters.date_to:
        conditions.append("date <= %s")
        params.append(filters.date_to)

    where = " AND ".join(conditions)
    offset = (filters.page - 1) * filters.limit

    count_sql = f"SELECT COUNT(*) AS count FROM financial_records WHERE {where}"
    total = fetch_one(count_sql, tuple(params))["count"]

    data_sql = f"""
        SELECT id, created_by, amount, type, category, date, notes,
               is_deleted, created_at, updated_at
        FROM financial_records
        WHERE {where}
        ORDER BY date DESC, created_at DESC
        LIMIT %s OFFSET %s
    """
    records = fetch_all(data_sql, tuple(params) + (filters.limit, offset))

    return {
        "records": records,
        "total": total,
        "page": filters.page,
        "limit": filters.limit,
    }


def get_record_by_id(record_id: int) -> dict:
    row = fetch_one(
        "SELECT * FROM financial_records WHERE id = %s AND is_deleted = FALSE",
        (record_id,),
    )
    if not row:
        raise HTTPException(status_code=404, detail="Record not found")
    return row


def create_record(data: RecordCreate, created_by: int) -> dict:
    row = execute(
        """
        INSERT INTO financial_records (created_by, amount, type, category, date, notes)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id, created_by, amount, type, category, date, notes,
                  is_deleted, created_at, updated_at
        """,
        (created_by, data.amount, data.type.value, data.category, data.date, data.notes),
        returning=True,
    )
    return row


def update_record(record_id: int, data: RecordUpdate) -> dict:
    record = get_record_by_id(record_id)

    fields = []
    values = []

    if data.amount is not None:
        fields.append("amount = %s")
        values.append(data.amount)
    if data.type is not None:
        fields.append("type = %s")
        values.append(data.type.value)
    if data.category is not None:
        fields.append("category = %s")
        values.append(data.category)
    if data.date is not None:
        fields.append("date = %s")
        values.append(data.date)
    if data.notes is not None:
        fields.append("notes = %s")
        values.append(data.notes)

    if not fields:
        return record

    fields.append("updated_at = NOW()")
    values.append(record_id)

    sql = f"""
        UPDATE financial_records SET {', '.join(fields)}
        WHERE id = %s AND is_deleted = FALSE
        RETURNING id, created_by, amount, type, category, date, notes,
                  is_deleted, created_at, updated_at
    """
    return execute(sql, tuple(values), returning=True)


def soft_delete_record(record_id: int) -> dict:
    record = get_record_by_id(record_id)
    return execute(
        """
        UPDATE financial_records SET is_deleted = TRUE, updated_at = NOW()
        WHERE id = %s
        RETURNING id, created_by, amount, type, category, date, notes,
                  is_deleted, created_at, updated_at
        """,
        (record_id,),
        returning=True,
    )
