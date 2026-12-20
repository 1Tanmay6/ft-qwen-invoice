import string
from datetime import datetime, timezone

from .logging_utils import get_logger

logger = get_logger(__name__)

ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase
BASE = len(ALPHABET)  # 62


def encode_timestamp(dt: datetime | None = None) -> str:
    """Convert a datetime (defaults to current UTC time) into a short Base62 string."""
    if dt is None:
        dt = datetime.now(timezone.utc)
        logger.debug("Encoding current UTC timestamp", extra={"timestamp": dt.isoformat()})
    else:
        logger.debug("Encoding timestamp", extra={"timestamp": dt.isoformat()})

    # Convert to integer Unix timestamp (seconds)
    num = int(dt.timestamp())

    if num == 0:
        logger.debug("Encoded timestamp", extra={"encoded": ALPHABET[0]})
        return ALPHABET[0]

    encoded = []
    while num > 0:
        num, rem = divmod(num, BASE)
        encoded.append(ALPHABET[rem])

    result = "".join(reversed(encoded))
    logger.debug("Encoded timestamp", extra={"encoded": result})
    return result


def decode_timestamp(code: str) -> datetime:
    """Decode a Base62 string back into a UTC datetime object."""
    logger.debug("Decoding timestamp", extra={"encoded": code})
    num = 0
    for char in code:
        num = num * BASE + ALPHABET.index(char)

    result = datetime.fromtimestamp(num, tz=timezone.utc)
    logger.debug("Decoded timestamp", extra={"decoded": result.isoformat()})
    return result
