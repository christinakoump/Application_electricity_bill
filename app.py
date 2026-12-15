
import streamlit as st
import json
from datetime import datetime, timezone
from extractor import analyze_bill

# Page configuration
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

# Initialize session state
if "result" not in st.session_state:
    st.session_state.result = None

if "submitted_data" not in st.session_state:
    st.session_state.submitted_data = None

# File uploader
uploaded_file = st.file_uploader(
    "Upload your electricity bill",
    type=["pdf", "jpg", "jpeg", "png"]
)

# Extract information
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

# Display extracted information
if st.session_state.result is not None:

    extracted_data = st.session_state.result["extracted_data"]
    performance = st.session_state.result["performance"]

    st.success("Information extracted successfully!")

    st.subheader("Review and edit the extracted information")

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

    if submitted:

        final_data = {
            "full_name": full_name,
            "address": address,
            "postal_code": postal_code,
            "city": city,
            "supply_number": supply_number
        }

        # Add submission metadata
        submission = {
            "filename": st.session_state.result["filename"],
            "submitted_at": datetime.now(timezone.utc).isoformat(),
            "data": final_data
        }

        st.session_state.submitted_data = submission

    # Display confirmation and download
    if st.session_state.submitted_data is not None:

        submission = st.session_state.submitted_data

        st.success("Information submitted successfully!")

        st.subheader("Submitted information")
        st.json(submission["data"])

        json_file = json.dumps(
            submission,
            ensure_ascii=False,
            indent=4
        )

        st.download_button(
            label="Download submitted information (JSON)",
            data=json_file,
            file_name="electricity_bill_submission.json",
            mime="application/json"
        )

    # Performance information
    st.subheader("Processing performance")

    st.write(
        "Response time:",
        performance["response_time_seconds"],
        "seconds"
    )
    st.write("Input tokens:", performance["input_tokens"])
    st.write("Output tokens:", performance["output_tokens"])
    st.write("Total tokens:", performance["total_tokens"])
