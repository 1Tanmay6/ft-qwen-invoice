import json
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
)


REQUIRED_FIELDS = {
    "client_name",
    "seller_name",
    "invoice_date",
    "invoice_number",
    "invoice_total",
}


class Response(BaseModel):
    model_config = ConfigDict(extra="forbid")

    client_name: str = Field(min_length=2)
    seller_name: str = Field(min_length=2)
    invoice_date: date
    invoice_number: str = Field(min_length=7)
    invoice_total: str

    @field_validator("invoice_date", mode="before")
    @classmethod
    def parse_invoice_date(cls, value):
        if isinstance(value, date):
            return value

        if isinstance(value, str):
            formats = [
                "%m/%d/%Y",
                "%Y-%m-%d",
                "%d/%m/%Y",
            ]

            for fmt in formats:
                try:
                    return datetime.strptime(value, fmt).date()
                except ValueError:
                    continue

        raise ValueError("Unsupported invoice date format")


def json_validation(response: str) -> tuple[bool, dict | None]:
    if not isinstance(response, str):
        return False, None

    try:
        result = json.loads(response)

        if not isinstance(result, dict):
            return False, None

        return True, result

    except (json.JSONDecodeError, TypeError):
        return False, None


def schema_validation(response: dict) -> tuple[bool, dict]:
    try:
        Response.model_validate(response)
        return True, {}

    except ValidationError as exc:
        errors = {
            ".".join(str(loc) for loc in err["loc"]): err["msg"]
            for err in exc.errors()
        }

        return False, errors
