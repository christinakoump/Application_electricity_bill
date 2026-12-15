%%writefile extractor.py

import os
import time
import mimetypes
import json

from google import genai
from google.genai import types


# Initialize Gemini client
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY environment variable is missing.")

client = genai.Client(api_key=api_key)


# Prompt for electricity bill extraction
PROMPT = """
You are an expert document information extraction system.

Analyze this Greek electricity bill.

Extract the following information:

1. full_name: Full name of the account holder.
2. address: Street name and street number.
3. postal_code: Greek postal code.
4. city: City or area.
5. supply_number: Electricity supply number (Αριθμός Παροχής).

IMPORTANT:
- Identify the actual account holder.
- Do not confuse the supply number with payment codes.
- Do not invent missing information.
- Return null if a field cannot be identified.
- Preserve Greek characters.
- Return only valid JSON.

Expected format:

{
    "full_name": null,
    "address": null,
    "postal_code": null,
    "city": null,
    "supply_number": null
}
"""


def analyze_bill(filename, file_bytes):

    mime_type, _ = mimetypes.guess_type(filename)

    supported_types = {
        "application/pdf",
        "image/jpeg",
        "image/png"
    }

    if mime_type not in supported_types:
        raise ValueError(f"Unsupported file type: {mime_type}")

    start = time.perf_counter()

    file_part = types.Part.from_bytes(
        data=file_bytes,
        mime_type=mime_type
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[PROMPT, file_part],
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    elapsed = time.perf_counter() - start

    extracted_data = json.loads(response.text)

    required_fields = [
        "full_name",
        "address",
        "postal_code",
        "city",
        "supply_number"
    ]

    for field in required_fields:
        if field not in extracted_data:
            extracted_data[field] = None

    usage = response.usage_metadata

    result = {
        "filename": filename,
        "extracted_data": extracted_data,
        "performance": {
            "response_time_seconds": round(elapsed, 2),
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        }
    }

    return result
