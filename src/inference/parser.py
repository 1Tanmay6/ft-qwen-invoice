import re


def parse_response(text: str) -> str:
    try:
        json_text = re.search(r"```json\s*(.*?)\s*```",
                              text, re.DOTALL).group(1)
    except AttributeError:
        json_text = "None"

    return json_text
