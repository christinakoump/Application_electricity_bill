# Application_electricity_bill
Application link in Streamlit: https://applicationelectricitybill-trewws7w6bcrpvfsg74lwb.streamlit.app/

An application that uses the Google Gemini API to extract key information from Greek electricity bills in PDF, JPG, and PNG formats. The extracted information is displayed in an editable form so users can review and correct it before submission.
Features
- Upload electricity bills in PDF, JPG, or PNG format.
- Extract five fields:
  - Account holder's full name
  - Street name and number
  - Postal code
  - City or area
  - Electricity supply number 
- Display extracted information for user review and correction.
- Record processing time and token usage.
- Return missing fields as null rather than inventing information.
Requirements
- Python 3.10 or later
- A Google Gemini API key
- The Python packages listed in requirements.txt
Installation
1. Clone or download this repository.
2. Open a terminal in the project directory.
3. Create and activate a virtual environment (recommended):
   python -m venv venv
   Windows:
   venv\Scripts\activate
4. Install the dependencies:
   pip install -r requirements.txt
API Key Configuration
The application requires a Google Gemini API key.

Set the key as an environment variable named GEMINI_API_KEY.

Upload an electricity bill, review the extracted fields, make any necessary corrections, and submit the information.
Project Structure
project/
├── app.py          # Streamlit user interface
├── extractor.py    # Gemini API document extraction
├── requirements.txt
├── README.md
└── submissions.json  # Local submission data, if enabled
Extraction Process
1. The user uploads a PDF or image.
2. The application identifies the file type.
3. The document and extraction instructions are sent to the Gemini API.
4. Gemini returns the five requested fields in JSON format.
5. The application displays the results for review and correction.
6. Processing time and token usage are recorded.
