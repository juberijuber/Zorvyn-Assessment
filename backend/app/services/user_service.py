from app.database import fetch_one, fetch_all, execute
from app.services.auth_service import hash_password
from app.models.user import UserCreate, UserUpdate
from fastapi import HTTPException, status


def get_user_by_email(email: str) -> dict | None:
    return fetch_one("SELECT * FROM users WHERE email = %s", (email,))


def get_user_by_id(user_id: int) -> dict | None:
    return fetch_one("SELECT * FROM users WHERE id = %s", (user_id,))


def get_all_users(page: int = 1, limit: int = 20) -> dict:
    offset = (page - 1) * limit
    users = fetch_all(
        "SELECT id, name, email, role, status, created_at, updated_at "
        "FROM users ORDER BY created_at DESC LIMIT %s OFFSET %s",
        (limit, offset),
    )
    total = fetch_one("SELECT COUNT(*) AS count FROM users")["count"]
    return {"users": users, "total": total, "page": page, "limit": limit}


def create_user(data: UserCreate) -> dict:
    existing = get_user_by_email(data.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )
    hashed = hash_password(data.password)
    row = execute(
        """
        INSERT INTO users (name, email, password, role)
        VALUES (%s, %s, %s, %s)
        RETURNING id, name, email, role, status, created_at, updated_at
        """,
        (data.name, data.email, hashed, data.role.value),
        returning=True,
    )
    return row


def update_user(user_id: int, data: UserUpdate) -> dict:
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    fields = []
    values = []

    if data.name is not None:
        fields.append("name = %s")
        values.append(data.name)
    if data.email is not None:
        fields.append("email = %s")
        values.append(data.email)
    if data.role is not None:
        fields.append("role = %s")
        values.append(data.role.value)
    if data.status is not None:
        fields.append("status = %s")
        values.append(data.status.value)

    if not fields:
        return user

    fields.append("updated_at = NOW()")
    values.append(user_id)

    sql = f"""
        UPDATE users SET {', '.join(fields)}
        WHERE id = %s
        RETURNING id, name, email, role, status, created_at, updated_at
    """
    return execute(sql, tuple(values), returning=True)


def set_user_status(user_id: int, new_status: str) -> dict:
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return execute(
        """
        UPDATE users SET status = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING id, name, email, role, status, created_at, updated_at
        """,
        (new_status, user_id),
        returning=True,
    )
