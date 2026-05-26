import json
import re


def clean_json_response(content: str):

    if not content:
        return {}

    # remove markdown blocks
    content = re.sub(
        r"```json|```",
        "",
        content
    ).strip()

    # find first json object
    start = content.find("{")
    end = content.rfind("}")

    if start == -1 or end == -1:
        return {}

    content = content[start:end + 1]

    try:
        return json.loads(content)

    except Exception as e:
        print("JSON CLEAN ERROR:", e)
        return {}