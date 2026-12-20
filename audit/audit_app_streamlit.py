import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _PROJECT_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from utils.logging_utils import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)

# --- Page Configuration ---
st.set_page_config(page_title="Invoice Extraction Auditor", layout="wide")

INPUT_CSV_PATH = './data/audit/to_be_audited_20_challenging_ex.csv'
OUTPUT_EXCEL_PATH = "./data/audit/audited_invoices_20_challenging.xlsx"

logger.debug(
    "Audit app initialized",
    extra={"input_csv": INPUT_CSV_PATH, "output_excel": OUTPUT_EXCEL_PATH},
)


def transform_filepath(raw_path: str) -> str:
    """Converts 'data/batch1-0564.jpg' -> 'data/audit/invoices/batch1-0564.jpg'."""
    filename = os.path.basename(str(raw_path))
    resolved = f"data/audit/invoices/{filename}"
    logger.debug(
        "Transformed filepath",
        extra={"raw_path": str(raw_path), "resolved_path": resolved},
    )
    return resolved


def load_initial_dataframe() -> pd.DataFrame:
    """
    Replace this sample DataFrame with your actual data loader
    (e.g., pd.read_csv('invoices.csv') or pd.read_excel('invoices.xlsx')).
    """
    try:
        logger.info("Loading audit input dataframe", extra={"input_csv": INPUT_CSV_PATH})
        df = pd.read_csv(INPUT_CSV_PATH)
        logger.info("Loaded audit input dataframe", extra={"rows": len(df)})
        return df
    except Exception:
        logger.exception("Failed to load audit input dataframe")
        raise


# --- Initialize Session State ---
if "df" not in st.session_state:
    df = load_initial_dataframe()
    df["resolved_filepath"] = df["filepath"].apply(transform_filepath)
    if "audit_status" not in df.columns:
        df["audit_status"] = None
    if "incorrect_reason" not in df.columns:
        df["incorrect_reason"] = ""
    st.session_state.df = df

if "current_idx" not in st.session_state:
    st.session_state.current_idx = 0

df = st.session_state.df
total_samples = len(df)
done_count = int(df["audit_status"].notna().sum())
remaining_count = total_samples - done_count

# --- Header & Progress Tracker ---
st.title("Invoice OCR & Extraction Audit")

col_m1, col_m2, col_m3 = st.columns(3)
col_m1.metric("Total Samples", total_samples)
col_m2.metric("Done", done_count)
col_m3.metric("Remaining", remaining_count)

progress_ratio = done_count / total_samples if total_samples > 0 else 0.0
st.progress(progress_ratio,
            text=f"Progress: {done_count} / {total_samples} completed ({progress_ratio:.0%})")
st.divider()

# --- Completion View ---
if st.session_state.current_idx >= total_samples:
    st.success("All samples have been reviewed!")
    st.dataframe(df, use_container_width=True)

    col_dl, col_reset = st.columns([1, 1])
    with col_dl:
        if os.path.exists(OUTPUT_EXCEL_PATH):
            with open(OUTPUT_EXCEL_PATH, "rb") as f:
                st.download_button(
                    label="Download Output Excel",
                    data=f,
                    file_name=OUTPUT_EXCEL_PATH,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                )
    with col_reset:
        if st.button("Review from First Sample"):
            logger.info("Resetting audit review to first sample")
            st.session_state.current_idx = 0
            st.rerun()
    st.stop()

# --- Current Sample View ---
idx = st.session_state.current_idx
row = df.iloc[idx]
resolved_path = row["resolved_filepath"]

st.subheader(f"Sample {idx + 1} of {total_samples}")

left_col, right_col = st.columns([1.2, 1], gap="large")

# Left Column: Invoice Image Only
with left_col:
    st.markdown(f"**Image Path:** `{resolved_path}`")
    if os.path.exists(resolved_path):
        logger.debug("Opening invoice image", extra={"index": idx, "resolved_path": resolved_path})
        image = Image.open(resolved_path)
        st.image(image, use_container_width=True)
    else:
        logger.warning(
            "Image file not found",
            extra={"index": idx, "resolved_path": resolved_path},
        )
        st.warning(
            f"Image file not found at `{resolved_path}`. Verify the path exists locally.")

# Right Column: OCR Text (Top) -> Annotation Box (Middle) -> Verification Controls (Bottom)
with right_col:
    # 1. OCR Text Box on Top
    with st.container(border=True):
        st.subheader("OCR Text")
        st.text_area(
            label="OCR Text",
            value=str(row["ocr_text"]),
            height=180,
            disabled=True,
            label_visibility="collapsed",
            key=f"ocr_{idx}",
        )

    # 2. Annotation Box Below OCR Text
    with st.container(border=True):
        st.subheader("Annotation")
        st.markdown(f"**Client Name:** {row['client_name']}")
        st.markdown(f"**Invoice Number:** {row['invoice_number']}")
        st.markdown(f"**Invoice Date:** {row['invoice_date']}")
        st.markdown(f"**Seller Name:** {row['seller_name']}")
        st.markdown(f"**Invoice Total:** {row['invoice_total']}")

    # 3. Decision & Reason Box
    with st.container(border=True):
        st.subheader("Verification")

        default_choice_idx = 0
        if row["audit_status"] == "Incorrect":
            default_choice_idx = 1

        decision = st.radio(
            "Select status:",
            options=["Mark as Correct", "Mark as Incorrect"],
            index=default_choice_idx,
            horizontal=True,
            key=f"decision_{idx}",
        )

        reason = ""
        if decision == "Mark as Incorrect":
            reason = st.text_area(
                "Reason for marking incorrect (required):",
                value=row["incorrect_reason"] if pd.notna(
                    row["incorrect_reason"]) else "",
                placeholder="e.g., Wrong invoice total, misread seller name...",
                key=f"reason_{idx}",
            )

        btn_col1, btn_col2 = st.columns([1, 1])

        with btn_col1:
            if st.button("← Previous", disabled=(idx == 0), use_container_width=True):
                logger.debug("Navigating to previous sample", extra={"from_index": idx})
                st.session_state.current_idx -= 1
                st.rerun()

        with btn_col2:
            if st.button("Save & Next →", type="primary", use_container_width=True):
                if decision == "Mark as Incorrect" and not reason.strip():
                    st.error("Please enter a reason before proceeding.")
                else:
                    status_label = "Correct" if decision == "Mark as Correct" else "Incorrect"
                    st.session_state.df.at[idx, "audit_status"] = status_label
                    st.session_state.df.at[idx, "incorrect_reason"] = reason.strip(
                    ) if status_label == "Incorrect" else ""

                    # Save updated DataFrame to Excel immediately after each annotation
                    try:
                        st.session_state.df.to_excel(
                            OUTPUT_EXCEL_PATH, index=False)
                        logger.info(
                            "Saved audit annotation",
                            extra={
                                "index": idx,
                                "status": status_label,
                                "output_excel": OUTPUT_EXCEL_PATH,
                            },
                        )
                    except Exception:
                        logger.exception(
                            "Failed to save audit annotation",
                            extra={"index": idx, "output_excel": OUTPUT_EXCEL_PATH},
                        )
                        raise

                    st.session_state.current_idx += 1
                    st.rerun()

# --- Sidebar Export Option ---
with st.sidebar:
    st.header("Export Progress")
    st.write(f"Auto-saving to `{OUTPUT_EXCEL_PATH}` after each sample.")
    if os.path.exists(OUTPUT_EXCEL_PATH):
        with open(OUTPUT_EXCEL_PATH, "rb") as f:
            st.download_button(
                label="Download Current Excel",
                data=f,
                file_name=OUTPUT_EXCEL_PATH,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
