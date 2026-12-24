import json
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

REQUIRED_FIELDS = {
    "client_name",
    "seller_name",
    "invoice_date",
    "invoice_number",
    "invoice_total",
}


def normalise_text(value) -> str:
    if value is None:
        return ""

    return " ".join(str(value).strip().split()).casefold()


def normalise_date(value):
    if isinstance(value, date):
        return value.isoformat()

    if not isinstance(value, str):
        return None

    formats = [
        "%m/%d/%Y",
        "%Y-%m-%d",
        "%d/%m/%Y",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value.strip(), fmt).date().isoformat()
        except ValueError:
            continue

    return value.strip()


def normalise_amount(value):
    """
    Converts common monetary representations into Decimal.

    Examples:
        232.95       -> 232.95
        316,10       -> 316.10
        1,250.00     -> 1250.00
        1.250,00     -> 1250.00
    """

    if value is None:
        return None

    if isinstance(value, (int, float, Decimal)):
        try:
            return Decimal(str(value))
        except InvalidOperation:
            return None

    value = str(value).strip()

    # Remove currency symbols and whitespace.
    value = re.sub(r"[^\d,.\-+]", "", value)

    if not value:
        return None

    if "," in value and "." in value:
        # The rightmost separator is treated as decimal separator.
        if value.rfind(",") > value.rfind("."):
            value = value.replace(".", "").replace(",", ".")
        else:
            value = value.replace(",", "")

    elif "," in value:
        parts = value.split(",")

        if len(parts[-1]) == 2:
            value = value.replace(",", ".")
        else:
            value = value.replace(",", "")

    elif "." in value:
        parts = value.split(".")

        if len(parts) > 2:
            decimal_part = parts[-1]
            value = "".join(parts[:-1]) + "." + decimal_part

    try:
        return Decimal(value)
    except InvalidOperation:
        return None


def quasi_exact_match(
    response: dict,
    ground_truth: str | dict,
    total_fields: int = 5,
) -> tuple[float, dict, int]:

    gt_dict = (
        json.loads(ground_truth)
        if isinstance(ground_truth, str)
        else ground_truth
    )

    correct_fields = 0
    unmatched_fields = {}

    normalisers = {
        "invoice_date": normalise_date,
        "invoice_total": normalise_amount,
    }

    for field in REQUIRED_FIELDS:

        predicted = response.get(field)
        expected = gt_dict.get(field)

        if field in normalisers:
            predicted_normalised = normalisers[field](predicted)
            expected_normalised = normalisers[field](expected)
        else:
            predicted_normalised = normalise_text(predicted)
            expected_normalised = normalise_text(expected)

        is_correct = (
            predicted is not None
            and expected is not None
            and predicted_normalised is not None
            and predicted_normalised == expected_normalised
        )

        if is_correct:
            correct_fields += 1
        else:
            unmatched_fields[field] = {
                "ground_truth": expected,
                "prediction": predicted,
            }

    field_score = correct_fields / total_fields

    # Extraction exact match: all five fields correct.
    exact_match = int(correct_fields == total_fields)

    return field_score, unmatched_fields, exact_match
