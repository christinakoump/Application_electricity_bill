%%writefile app.py

import streamlit as st
from extractor import analyze_bill


# Page configuration
st.set_page_config(
    page_title="Electricity Bill Form",
    page_icon="⚡",
    layout="centered"
)


# Application title
st.title("Electricity Bill Information Extraction")

st.write(
    "Upload an electricity bill and the application "
    "will automatically extract the required information."
)


# File uploader
uploaded_file = st.file_uploader(
    "Upload your electricity bill",
    type=["pdf", "jpg", "jpeg", "png"]
)


# Process the uploaded file
if uploaded_file is not None:

    if st.button("Extract information"):

        with st.spinner("Analyzing electricity bill..."):

            result = analyze_bill(
                uploaded_file.name,
                uploaded_file.getvalue()
            )

        st.success("Information extracted successfully!")

        extracted_data = result["extracted_data"]
        performance = result["performance"]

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

        if submitted:

            final_data = {
                "full_name": full_name,
                "address": address,
                "postal_code": postal_code,
                "city": city,
                "supply_number": supply_number
            }

            st.success("Information submitted successfully!")

            st.json(final_data)

        # Performance information
        st.subheader("Processing performance")

        st.write("Response time:", performance["response_time_seconds"], "seconds")
        st.write("Input tokens:", performance["input_tokens"])
        st.write("Output tokens:", performance["output_tokens"])
        st.write("Total tokens:", performance["total_tokens"])
