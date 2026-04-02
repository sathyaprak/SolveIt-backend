import re
from datetime import datetime, timezone
from typing import Any


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def is_valid_email(email: str) -> bool:
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
    return bool(re.match(pattern, email))


def is_valid_object_id(oid: str) -> bool:
    """Check if string is a valid 24-char hex MongoDB ObjectId."""
    return bool(re.match(r"^[a-f\d]{24}$", oid, re.IGNORECASE))


def sanitize_string(value: str, max_length: int = 255) -> str:
    """Strip whitespace and truncate."""
    return value.strip()[:max_length]


def paginate(items: list[Any], page: int, limit: int) -> dict:
    """Slice a list and return pagination metadata."""
    page  = max(1, page)
    limit = max(1, min(limit, 100))
    start = (page - 1) * limit
    end   = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page":  page,
        "limit": limit,
        "pages": max(1, -(-len(items) // limit)),  # ceiling division
    }


def success_response(data: Any = None, message: str = "Success") -> dict:
    return {"success": True, "message": message, "data": data}


def error_response(message: str, code: int = 400) -> dict:
    return {"success": False, "message": message, "code": code}
