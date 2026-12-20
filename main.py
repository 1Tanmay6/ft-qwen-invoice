import argparse

from scripts.run_data_pipeline import run_data_pipeline
from utils.logging_utils import configure_logging, get_logger

logger = get_logger(__name__)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fine-tuning invoice matching entrypoint.")
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging with verbose metadata.",
    )
    return parser.parse_args()


def main():
    args = _parse_args()
    configure_logging(debug=True if args.debug else None, force=True)
    logger.info("Starting fine-tuning-invoice-matching")
    run_data_pipeline()
    logger.info("Fine-tuning-invoice-matching finished")


if __name__ == "__main__":
    main()
