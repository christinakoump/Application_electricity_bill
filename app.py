
import streamlit as st
import json
import os
from datetime import datetime, timezone
from extractor import analyze_bill
import hashlib  #unique identifier


from pathlib import Path

# Folder where app.py is located
APP_FOLDER = Path(__file__).resolve().parent

# JSON file containing all submissions
SUBMISSIONS_FILE = APP_FOLDER / "submissions.json"

# --------------------------------------------------
# 1. Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Electricity Bill Form",
    page_icon="⚡",
    layout="centered"
)

st.title("Electricity Bill Information Extraction")

st.write(
    "Upload an electricity bill and the application "
    "will automatically extract the required information."
)


# --------------------------------------------------
# 2. Initialize session state
# --------------------------------------------------

if "result" not in st.session_state:
    st.session_state.result = None

if "submitted_data" not in st.session_state:
    st.session_state.submitted_data = None


# --------------------------------------------------
# 3. Save submission to JSON file
# --------------------------------------------------


def save_submission(submission):

    if SUBMISSIONS_FILE.exists():

        with open(SUBMISSIONS_FILE, "r", encoding="utf-8") as file:
            submissions = json.load(file)

        if isinstance(submissions, dict):
            submissions = [submissions]

        if not isinstance(submissions, list):
            raise ValueError("Invalid submissions.json format.")

    else:
        submissions = []

    # Look for an identical file using its SHA-256 hash
    existing_index = None

    for index, existing_submission in enumerate(submissions):

        if existing_submission.get("file_hash") == submission["file_hash"]:
            existing_index = index
            break

    # Replace the existing record or add a new one
    if existing_index is not None:
        submissions[existing_index] = submission
    else:
        submissions.append(submission)

    # Save the updated JSON file
    with open(SUBMISSIONS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            submissions,
            file,
            ensure_ascii=False,
            indent=4
        )
        
#ONLY IF SMN WANTS TO DELETE THE WHOLE EXISTING JSON FILE:
# if SUBMISSIONS_FILE.exists(): SUBMISSIONS_FILE.unlink()
# --------------------------------------------------
# 4. File uploader
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload your electricity bill",
    type=["pdf", "jpg", "jpeg", "png"]
)


# --------------------------------------------------
# 5. Extract information
# --------------------------------------------------

if uploaded_file is not None:

    if st.button("Extract information"):

        try:

            with st.spinner("Analyzing electricity bill..."):

                result = analyze_bill(
                    uploaded_file.name,
                    uploaded_file.getvalue()
                )

            st.session_state.result = result
            st.session_state.submitted_data = None

        except Exception as e:

            st.error(f"Extraction failed: {e}")


# --------------------------------------------------
# 6. Display extracted information
# --------------------------------------------------

if st.session_state.result is not None:

    extracted_data = st.session_state.result["extracted_data"]

    performance = st.session_state.result["performance"]

    st.success("Information extracted successfully!")

    st.subheader("Review and edit the extracted information")


    # Editable form
    with st.form("electricity_form"):

        full_name = st.text_input(
            "Full name",
            value=extracted_data["full_name"] or ""
        )

        address = st.text_input(
            "Street and number",
            value=extracted_data["address"] or ""
        )

        postal_code = st.text_input(
            "Postal code",
            value=extracted_data["postal_code"] or ""
        )

        city = st.text_input(
            "City / Area",
            value=extracted_data["city"] or ""
        )

        supply_number = st.text_input(
            "Electricity supply number",
            value=extracted_data["supply_number"] or ""
        )

        submitted = st.form_submit_button("Submit information")


    # --------------------------------------------------
    # 7. Process submission
    # --------------------------------------------------

    
    # --------------------------------------------------
    # 7. Process submission
    # --------------------------------------------------

    if submitted:

        final_data = {
            "full_name": full_name,
            "address": address,
            "postal_code": postal_code,
            "city": city,
            "supply_number": supply_number
        }

        file_hash = hashlib.sha256(
            uploaded_file.getvalue()
        ).hexdigest()

        submission = {
            "file_hash": file_hash,
            "filename": st.session_state.result["filename"],
            "submitted_at": datetime.now(timezone.utc).isoformat(),
            "data": final_data
        }

        try:

            save_submission(submission)

            st.session_state.submitted_data = submission

            st.success("Information saved successfully!")

        except Exception as e:

            st.error(f"Could not save submission: {e}")



    # --------------------------------------------------
    # 8. Display submitted information
    # --------------------------------------------------

    if st.session_state.submitted_data is not None:

        submission = st.session_state.submitted_data

        st.subheader("Submitted information")

        st.json(submission["data"])

        # Prepare JSON for download
        json_file = json.dumps(
            submission,
            ensure_ascii=False,
            indent=4
        )

        st.download_button(
            label="Download submitted information (JSON)",
            data=json_file,
            file_name="submissions.json",
            mime="application/json"
        )


    # --------------------------------------------------
    # 9. Processing performance
    # --------------------------------------------------

    st.subheader("Processing performance")

    st.write(
        "Response time:",
        performance["response_time_seconds"],
        "seconds"
    )

    st.write("Input tokens:", performance["input_tokens"])

    st.write("Output tokens:", performance["output_tokens"])

    st.write("Total tokens:", performance["total_tokens"])


# --------------------------------------------------
# 10. Display all saved submissions
# --------------------------------------------------

st.subheader("All submitted bills")

if SUBMISSIONS_FILE.exists():

    with open(SUBMISSIONS_FILE, "r", encoding="utf-8") as file:
        all_submissions = json.load(file)

    st.write("Total submitted bills:", len(all_submissions))

    all_json = json.dumps(
        all_submissions,
        ensure_ascii=False,
        indent=4
    )

    st.download_button(
        label="Download all submissions (JSON)",
        data=all_json,
        file_name="submissions.json",
        mime="application/json"
    )

else:
    st.info("No submissions have been saved yet.")
