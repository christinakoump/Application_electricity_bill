# app.py
#
# The app allows a user to:
# 1. Upload an electricity bill (PDF, JPG, JPEG, or PNG).
# 2. Send the file to the analyze_bill() function in extractor.py.
# 3. Review and edit the five fields extracted by the Gemini API.
# 4. Submit the corrected information.
# 5. Save the submission and performance/cost metrics in a JSON file.
# 6. Download either the current submission or all saved submissions.




# %%writefile app.py ---command only for google colab 

import streamlit as st
import json
from datetime import datetime, timezone
from extractor import analyze_bill
import hashlib
from pathlib import Path


# --------------------------------------------------
# 1. File paths and API pricing configuration
# --------------------------------------------------

# Folder where app.py is located
APP_FOLDER = Path(__file__).resolve().parent

# JSON file containing all submissions
SUBMISSIONS_FILE = APP_FOLDER / "submissions.json"

# Gemini API prices per one million tokens
INPUT_PRICE_PER_MILLION = 0.30
OUTPUT_PRICE_PER_MILLION = 2.50

# USD to EUR.
USD_TO_EUR = 0.932597


# --------------------------------------------------
# 2. Configure the Streamlit page
# --------------------------------------------------

# Set the browser tab title, page icon, and overall content layout.
st.set_page_config(
    page_title="Electricity Bill Form",
    page_icon="⚡",
    layout="centered"
)

# Display the main heading and a short explanation of the app.
st.title("Electricity Bill Information Extraction")

st.write(
    "Upload an electricity bill and the application "
    "will automatically extract the required information."
)


# --------------------------------------------------
# 3. Initialize session state
# --------------------------------------------------

# Streamlit reruns the script after user interactions.
# st.session_state keeps selected values available between those reruns
# within the same user's session.

# 'result' stores the extraction result returned by analyze_bill()
# It starts as None because no bill has been processed yet
if "result" not in st.session_state:
    st.session_state.result = None

# 'submitted_data' stores record after user submits the edited form
# It also starts as None.
if "submitted_data" not in st.session_state:
    st.session_state.submitted_data = None


# --------------------------------------------------
# 4. Save a submission to the JSON file
# --------------------------------------------------

def save_submission(submission):
    """
    Save one completed submission in submissions.json.

    The file contains a list of submission records. Each record includes:
    - a SHA-256 hash identifying the uploaded file;
    - the filename and submission timestamp;
    - the five user-confirmed form fields;
    - processing time and token usage;
    - the estimated API cost.

    If the same file hash already exists, its record is replaced rather
    than adding a duplicate. Otherwise, the new record is appended.
    """

    # If the JSON file already exists, read its current contents.
    if SUBMISSIONS_FILE.exists():

        with open(SUBMISSIONS_FILE, "r", encoding="utf-8") as file:
            submissions = json.load(file)

        # if file contains one dictionary instead of a list, convert it into a list of one record.
        if isinstance(submissions, dict):
            submissions = [submissions]

        # if JSON file has an unexpected structure, stop
        if not isinstance(submissions, list):
            raise ValueError("Invalid submissions.json format.")

    else:
        # for the first submission, start with empty list
        submissions = []

    # Search for an existing record with the same SHA-256 hash.
    # The hash is calculated from the uploaded file's bytes.
    existing_index = None

    for index, existing_submission in enumerate(submissions):

        if existing_submission.get("file_hash") == submission["file_hash"]:
            existing_index = index
            break

    # If the same file was submitted before, replace its old record.
    # Otherwise, add the new submission to the end of the list.
    if existing_index is not None:
        submissions[existing_index] = submission
    else:
        submissions.append(submission)

    # Write the updated list back to the JSON file.
    # ensure_ascii=False preserves Greek characters.
    # indent=4 makes the JSON file easier for a person to read.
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
# 5. File Uploader
# --------------------------------------------------


# Streamlit restricts the selectable file extensions to the listed types.
uploaded_file = st.file_uploader(
    "Upload your electricity bill",
    type=["pdf", "jpg", "jpeg", "png"]
)


# --------------------------------------------------
# 6. Extract information from the uploaded bill
# --------------------------------------------------

# Continue only if the user has selected a file.
if uploaded_file is not None:

    # Start extraction only after the user clicks the button
    if st.button("Extract information"):

        try:
            # Show a spinner while the Gemini API is processing the document.
            with st.spinner("Analyzing electricity bill..."):

                # Pass the original filename and the file's binary contents
                # to analyze_bill(), which is implemented in extractor.py.
                # That function sends the document to Gemini and returns
                # the extracted fields together with performance metrics.
                result = analyze_bill(
                    uploaded_file.name,
                    uploaded_file.getvalue()
                )

            # Keep the extraction result in session state so it remains
            # available when Streamlit reruns the script.
            st.session_state.result = result

            # Clear any previous submission because a new file was processed.
            st.session_state.submitted_data = None

        except Exception as e:
            # Display an error if file processing or the API call fails.
            st.error(f"Extraction failed: {e}")


# --------------------------------------------------
# 7. Display the extracted fields in an editable form
# --------------------------------------------------

# Display the form only after a successful extraction has been stored:
if st.session_state.result is not None:

    # Get the five extracted values from the result dictionary.
    extracted_data = st.session_state.result["extracted_data"]

    # Get the response time and token usage returned by the extractor.
    performance = st.session_state.result["performance"]

    st.success("Information extracted successfully!")

    st.subheader("Review and edit the extracted information")

    # The user can correct the automatically extracted values and submit
    with st.form("electricity_form"):

        # Account holder's full name.
        # If Gemini returned None for a missing field, show an empty string.
        full_name = st.text_input(
            "Full name",
            value=extracted_data["full_name"] or ""
        )

        # Street name and building number.
        address = st.text_input(
            "Street and number",
            value=extracted_data["address"] or ""
        )

        # Postal code.
        postal_code = st.text_input(
            "Postal code",
            value=extracted_data["postal_code"] or ""
        )

        # City or area.
        city = st.text_input(
            "City / Area",
            value=extracted_data["city"] or ""
        )

        # Electricity supply number.
        supply_number = st.text_input(
            "Electricity supply number",
            value=extracted_data["supply_number"] or ""
        )

        # This button submits the edited values from the form.
        submitted = st.form_submit_button("Submit information")


    # --------------------------------------------------
    # 8. Process and save the user's submission
    # --------------------------------------------------

    # Run this section only after the user clicks Submit information
    if submitted:

        # Collect the final values exactly as confirmed or corrected by
        # the user. These values, rather than the original AI predictions,
        # are stored as the submitted data
        final_data = {
            "full_name": full_name,
            "address": address,
            "postal_code": postal_code,
            "city": city,
            "supply_number": supply_number
        }

        # Calculate a SHA-256 hash from the uploaded file's bytes
        #to prevent duplicate records in submissions.json
        file_hash = hashlib.sha256(
            uploaded_file.getvalue()
        ).hexdigest()

        # Read the processing metrics from the extraction result.
        performance = st.session_state.result["performance"]

        # Number of tokens sent to Gemini and generated by Gemini.
        input_tokens = performance["input_tokens"]
        output_tokens = performance["output_tokens"]

        # Calculate input-token cost in USD.
        # Token count is divided by one million because the configured
        # price is expressed per one million tokens.
        input_cost = (
            input_tokens * INPUT_PRICE_PER_MILLION / 1_000_000
        )

        # Calculate output-token cost in USD using the output-token price.
        output_cost = (
            output_tokens * OUTPUT_PRICE_PER_MILLION / 1_000_000
        )

        # Total estimated API cost for this extraction request.
        total_cost_usd = input_cost + output_cost

        # Convert the estimated cost from USD to EUR using the fixed
        # exchange rate configured at the top of this file.
        total_cost_eur = total_cost_usd * USD_TO_EUR

        # Build one complete record to be stored in submissions.json.
        submission = {
            # File identifier used for duplicate detection.
            "file_hash": file_hash,

            # Original uploaded filename.
            "filename": st.session_state.result["filename"],

            # UTC timestamp indicating when the user submitted the form.
            "submitted_at": datetime.now(timezone.utc).isoformat(),

            # The five values confirmed by the user.
            "data": final_data,

            # Performance information from the Gemini extraction request.
            "performance": {
                "response_time_seconds": performance["response_time_seconds"],
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": performance["total_tokens"]
            },

            # Estimated API costs, stored with high decimal precision.
            "cost": {
                "input_cost_usd": round(input_cost, 10),
                "output_cost_usd": round(output_cost, 10),
                "total_cost_usd": round(total_cost_usd, 10),
                "total_cost_eur": round(total_cost_eur, 10)
            }
        }

        try:
            # Save the record in the JSON file.
            save_submission(submission)

            # Keep the saved record in session state so it can be displayed
            # after Streamlit reruns the script.
            st.session_state.submitted_data = submission

            st.success("Information saved successfully!")

            # Show the estimated cost breakdown for this API request.
            st.subheader("API cost calculation")

            st.write(f"Input cost: ${input_cost:.10f}")
            st.write(f"Output cost: ${output_cost:.10f}")
            st.write(f"Total cost: ${total_cost_usd:.10f}")
            st.write(f"Total cost in EUR: €{total_cost_eur:.10f}")

        except Exception as e:
            # Display an error if the record cannot be saved.
            st.error(f"Could not save submission: {e}")


    # --------------------------------------------------
    # 9. Display the submitted record and provide a download
    # --------------------------------------------------

    # Show this section only after the user has submitted the form.
    if st.session_state.submitted_data is not None:

        submission = st.session_state.submitted_data

        st.subheader("Submitted information")

        # Display only the five submitted fields in a readable JSON view.
        st.json(submission["data"])

        # Convert the complete submission record into a JSON-formatted string.
        # ensure_ascii=False keeps Greek characters readable in the download.
        json_file = json.dumps(
            submission,
            ensure_ascii=False,
            indent=4
        )

        # Provide a button to download the current submission as a JSON file.
        st.download_button(
            label="Download submitted information (JSON)",
            data=json_file,
            file_name="submissions.json",
            mime="application/json"
        )


    # --------------------------------------------------
    # 10. Display processing performance for the current bill
    # --------------------------------------------------

    st.subheader("Processing performance")

    # Show the time taken by the extraction request, in seconds.
    st.write(
        "Response time:",
        performance["response_time_seconds"],
        "seconds"
    )

    # Show how many tokens were sent to the Gemini API.
    st.write("Input tokens:", performance["input_tokens"])

    # Show how many tokens Gemini generated in its response.
    st.write("Output tokens:", performance["output_tokens"])

    # Show the combined input and output token count.
    st.write("Total tokens:", performance["total_tokens"])


# --------------------------------------------------
# 11. Display all saved submissions and their total API cost
# --------------------------------------------------

st.subheader("All submitted bills")

# Display the history only if submissions.json exists.
if SUBMISSIONS_FILE.exists():

    # Read all saved records from the JSON file.
    with open(SUBMISSIONS_FILE, "r", encoding="utf-8") as file:
        all_submissions = json.load(file)

    # Support an older file format containing a single dictionary.
    if isinstance(all_submissions, dict):
        all_submissions = [all_submissions]

    # Show the number of records currently stored in the JSON file.
    st.write("Total submitted bills:", len(all_submissions))

    # Initialize accumulators for the total API cost across all records.
    total_cost_usd = 0
    total_cost_eur = 0

    # Go through each saved record and display its details.
    for index, record in enumerate(all_submissions):

        # Display the record number and original filename.
        st.write(f"**Bill {index + 1}: {record['filename']}**")

        # Display performance metrics if they are available in this record.
        if "performance" in record:
            st.write(
                "Response time:",
                record["performance"]["response_time_seconds"],
                "seconds"
            )

            st.write(
                "Input tokens:",
                record["performance"]["input_tokens"]
            )

            st.write(
                "Output tokens:",
                record["performance"]["output_tokens"]
            )

        # Display the API cost if the record contains cost information.
        if "cost" in record:

            bill_cost_usd = record["cost"]["total_cost_usd"]
            bill_cost_eur = record["cost"]["total_cost_eur"]

            # Display the cost of this individual bill in EUR.
            st.write(f"API cost: €{bill_cost_eur:.10f}")

            # Add this bill's cost to the running totals.
            total_cost_usd += bill_cost_usd
            total_cost_eur += bill_cost_eur

        # Add a visual separator between records.
        st.divider()

    # Display the total API cost for all saved submissions.
    st.subheader("Total API cost")

    st.write("Total bills:", len(all_submissions))
    st.write(f"Total cost in EUR: €{total_cost_eur:.10f}")

    # Convert the complete list of records into a formatted JSON string.
    all_json = json.dumps(
        all_submissions,
        ensure_ascii=False,
        indent=4
    )

    # Provide a button to download the complete submission history.
    st.download_button(
        label="Download all submissions (JSON)",
        data=all_json,
        file_name="submissions.json",
        mime="application/json"
    )

else:
    # Inform the user that no submissions have been saved yet.
    st.info("No submissions have been saved yet.")
