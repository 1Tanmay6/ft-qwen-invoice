import pandas as pd
from pathlib import Path
from inference.parser import parse_response

from evals import quasi_exact_match, json_validation, schema_validation


def run_evaluation_pipeline(response_path: Path, save: bool = True, save_path: Path = Path("data/output/evaluation.csv")) -> pd.DataFrame:
    df_output_data = []
    df = pd.read_csv(response_path.as_posix())
    for rec in df.itertuples():
        model_inference = rec.model_inference
        expected_output = rec.expected_output
        parsed_res = parse_response(model_inference)
        if parsed_res == "None":
            df_output_data.append(
                {
                    "id": rec.id,
                    "parser_passed": 0,
                    "js_valid_score": 0,
                    "schema_valid_score": 0,
                    "schema_invalid_reasons": {},
                    "field_level_score": 0,
                    "unmatched_fields": {},
                    "extraction_exact_match": 0,
                    "end_to_end_success": 0
                }
            )
            continue
        is_valid, js = json_validation(parsed_res)

        if not is_valid:
            df_output_data.append(
                {
                    "id": rec.id,
                    "parser_passed": 1,
                    "js_valid_score": 0 if not is_valid else 1,
                    "schema_valid_score": 0,
                    "schema_invalid_reasons": {},
                    "field_level_score": 0,
                    "unmatched_fields": {},
                    "extraction_exact_match": 0,
                    "end_to_end_success": 0
                }
            )
            continue

        is_schema_valid, errors = schema_validation(js)

        field_score, field_errors, exact_match_score = quasi_exact_match(
            js, expected_output)

        df_output_data.append(
            {
                "id": rec.id,
                "parser_passed": 1,
                "js_valid_score": 0 if not is_valid else 1,
                "schema_valid_score":  0 if not is_schema_valid else 1,
                "schema_invalid_reasons": errors,
                "field_level_score": field_score,
                "unmatched_fields": field_errors,
                "extraction_exact_match": exact_match_score,
                "end_to_end_success": int(
                    is_schema_valid and exact_match_score == 1
                )
            }
        )
    df_output = pd.DataFrame(df_output_data)
    if save:
        df_output.to_csv(save_path.as_posix())
    return df_output


bs_path = Path("data/baseline_inference.csv")

print(run_evaluation_pipeline(
    bs_path,
    save=True,
    save_path=Path("data/output/bs_evaluation.csv")
))
