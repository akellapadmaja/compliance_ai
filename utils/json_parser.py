import json
import re


def extract_json(response: str):
    """
    Convert an LLM response into a Python object.

    Returns:
        - list, if the JSON is an array
        - dict, if the JSON is an object

    This function does NOT decide what the caller expects.
    It only parses valid JSON.
    """

    # Remove markdown code fences if present
    response = response.replace("```json", "")
    response = response.replace("```", "")
    response = response.strip()

    # Remove trailing commas before } or ]
    response = re.sub(
        r",\s*([}\]])",
        r"\1",
        response
    )

    try:

        return json.loads(response)

    except json.JSONDecodeError as e:

         raise ValueError(
        f"Invalid JSON returned by LLM.\n"
        f"Error: {e}\n"
        f"Response:\n{response}"
    ) from e