import string
from datetime import datetime, timezone

ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase
BASE = len(ALPHABET)  # 62


def encode_timestamp(dt: datetime | None = None) -> str:
    """Convert a datetime (defaults to current UTC time) into a short Base62 string."""
    if dt is None:
        dt = datetime.now(timezone.utc)

    # Convert to integer Unix timestamp (seconds)
    num = int(dt.timestamp())

    if num == 0:
        return ALPHABET[0]

    encoded = []
    while num > 0:
        num, rem = divmod(num, BASE)
        encoded.append(ALPHABET[rem])

    return "".join(reversed(encoded))


def decode_timestamp(code: str) -> datetime:
    """Decode a Base62 string back into a UTC datetime object."""
    num = 0
    for char in code:
        num = num * BASE + ALPHABET.index(char)

    return datetime.fromtimestamp(num, tz=timezone.utc)
