import streamlit as st
import pandas as pd
import numpy as np
import os


class cls_ebm_etax_data_analysis():
    def fn_get_ebm_etax_dataanalyis():
        # Custom HTML for styling the file uploader
        # Page Title
        st.title("EBM & ETAX DATA ANALYSIS")

        # Description Text Box
        description = st.text_area("", "This page allows you to analyze uploaded financial data...")

        # Expandable File Uploader with Light Green Background
        with st.expander("Upload Your Files", expanded=True):
            st.markdown(
                """
                <div style='background-color: lightgreen; padding: 10px; border-radius: 10px;'>
                <b>Upload multiple files for analysis</b>
                </div>
                """,
                unsafe_allow_html=True
            )
            uploaded_files = st.file_uploader("", type=["csv", "xlsx"], accept_multiple_files=True, label_visibility="collapsed")

        # Table Display for Uploaded Files
        if uploaded_files:
            file_data = []
            for i, file in enumerate(uploaded_files, start=1):
                file_size = round(len(file.getvalue()) / 1024, 2)  # Size in KB
                file_data.append([i, file.name, "Category TBD", f"{file_size} KB", False])
            
            df = pd.DataFrame(file_data, columns=["#", "File Name", "Category", "Size", "Include"])
            df["Delete"] = [st.button("❌", key=f"del_{i}") for i in range(len(df))]
            df["Include"] = [st.checkbox("", key=f"chk_{i}") for i in range(len(df))]
            
            st.dataframe(df, height=300)  # Scrollable if more than 10 files

        # GET ANALYSIS Button
        if st.button("GET ANALYSIS"):
            st.write("Triggering analysis...")  # Replace with fn_get_dataAnalysis()

        # Expandable "CHOOSE ANALYTICS" Section
        with st.expander("CHOOSE ANALYTICS"):
            st.markdown("Select the type of analysis you want to perform:")
            options = ["Profit & Loss", "Balance Sheet", "Tax Summary"]
            selected_options = [st.checkbox(opt) for opt in options]

        st.write("Page ready!")
