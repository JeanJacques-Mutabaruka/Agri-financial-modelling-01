import streamlit as st
import pandas as pd
import numpy as np

def fn_generate_financialstatements():
    # Custom HTML for styling the file uploader
    st.markdown("""
        <style>
            .file-uploader-container {
                background-color: rgb(220,240,210);
                text-align: center;
                font-weight: bold;
                color: blue;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }
            .css-1kyxreq {
                background-color: transparent !important;
            }
        </style>
    """, unsafe_allow_html=True)

    # Sidebar for uploading the file with custom styling
    # st.sidebar.markdown('<div class="file-uploader-container">Upload your data file</div>', unsafe_allow_html=True)
    # uploaded_files = st.sidebar.file_uploader("", type=["csv", "xlsx"])
    # Create a top navigation bar using columns
    col1, col2, col3 = st.columns([4,4,4])  # Adjust column widths

    with col1:
        st.markdown("### 📂 Upload Files")
    with col2:
        uploaded_files = st.file_uploader(" ", type=["csv", "xlsx"], accept_multiple_files=False, label_visibility="collapsed")
    with col3:
        if uploaded_files is not None:
            chkbx_usefile = st.checkbox("Use this file")

    """
    # Display uploaded files
    if uploaded_files:
        st.success(f"{len(uploaded_files)} file(s) uploaded successfully!")
        for file in uploaded_files:
            st.write(f"📄 {file.name}")
    """
    data = {}

    # Define the maximum number of levels to handle in the hierarchy
    MAX_LEVELS = 4  # Adjust as needed

    # Function to build the hierarchy
    def build_hierarchy(df):
        for _, row in df.iterrows():
            # Dynamically extract level columns and values
            levels = [row.get(f"Level_{i:02d}") for i in range(1, MAX_LEVELS + 1)]
            levels = [level for level in levels if pd.notna(level)]  # Keep only non-NaN levels
            value = row['VALUE']

            # Navigate through the hierarchy
            current_level = data
            for idx, level in enumerate(levels):
                if idx == len(levels) - 1:  # If it's the last level, add the value
                    if level not in current_level:
                        current_level[level] = value
                    else:
                        current_level[level] += value
                else:  # Intermediate levels
                    if level not in current_level:
                        current_level[level] = {}
                    current_level = current_level[level]

        return data

    # Recursive function to calculate totals
    def calculate_total(hierarchy):
        total = 0
        for value in hierarchy.values():
            if isinstance(value, dict):
                total += calculate_total(value)  # Recursively calculate the total for nested dictionaries
            elif isinstance(value, (int, float)):  # Only add numeric values
                total += value
        return total

    # Function to define styles based on level
    def get_level_style(level):
        styles = {
            0: "background-color: lightblue; font-size: 22px; font-weight: bold; font-family: Cambria;",
            1: "background-color: lightgreen; font-size: 20px; font-weight: bold; font-family: Cambria;",
            2: "background-color: lightgray; font-size: 16px; font-weight: bold;",
            3: "font-size: 12px; color: blue;",
            4: "font-size: 10px; font-style: italic;",
            5: "font-size: 9px; ",
            6: "font-size: 9px; color: gray;",
        }
        return styles.get(level, "font-size: 9px;")  # Default for levels > 5

    # Function to format text and value as table row
    def format_hierarchy_row(text, level, value=None):
        margin_left = f"{(level-1) * 30}px"  # Dynamic indentation
        style = get_level_style(level)
        text_col = f'<div style="{style} margin-left: {margin_left}; text-align: left; word-wrap: break-word;">{text}</div>'
        value_col = (
            f'<div style="{style} margin-left: {margin_left}; text-align: center; word-wrap: break-word;">{value_format(value)}</div>'
            if value is not None
            else ""
        )
        return f'<tr><td style="width: 75%;">{text_col}</td><td style="width: 25%;">{value_col}</td></tr>'

    # Function to format values
    def value_format(value):
        if value == 0:
            return "-"
        elif value > 0:
            return f'{value:,.0f}'
        else:
            return f'<span style="color: red;">({-value:,.0f})</span>'

    # Recursive function to generate rows for the hierarchy
    def generate_hierarchy_rows(hierarchy, level=0):
        rows = []
        for key, value in hierarchy.items():
            if isinstance(value, dict):
                # Calculate the total for the current level
                total = calculate_total(value)
                rows.append(format_hierarchy_row(key, level, total))
                rows.extend(generate_hierarchy_rows(value, level + 1))  # Recurse into sub-hierarchy
            else:
                rows.append(format_hierarchy_row(key, level, value))
        return rows

    # Function to read and process the uploaded file
    def read_data(uploaded_files,bln_Balancesheet, bln_PnL):
        if uploaded_files is not None:
            # Read the data (depending on the file type)
            if uploaded_files.name.endswith('.csv'):
                df = pd.read_csv(uploaded_files)
            elif uploaded_files.name.endswith('.xlsx'):
                df = pd.read_excel(uploaded_files)

            # Build the hierarchy
            df['Level_04'] = df['CIT CODE'].astype(str) + " -- " + df['Level_05'].astype(str)
            df_FinStatementsmap = df[df['CIT CODE'] != 'AGGREG']
            if bln_Balancesheet and (not bln_PnL):
                df_FinStatementsmap = df_FinStatementsmap[df_FinStatementsmap['FIN STATEMENT'] == 'BALANCE SHEET']
            if bln_PnL and (not bln_Balancesheet):
                df_FinStatementsmap = df_FinStatementsmap[df_FinStatementsmap['FIN STATEMENT'] == 'PROFIT & LOSS']
            return build_hierarchy(df_FinStatementsmap)

        return None

    # Sidebar for selecting the statements
    st.sidebar.header("Select the Statements")
    balance_sheet_selected = st.sidebar.checkbox("Balance Sheet")
    profit_loss_selected = st.sidebar.checkbox("Profit & Loss")

    # Display the "GET" button
    if st.sidebar.button("GET"):
        if balance_sheet_selected and profit_loss_selected:
            statement_title ="BALANCE SHEET-PROFIT & LOSS"
        elif balance_sheet_selected:
            statement_title = "BALANCE SHEET"
        elif profit_loss_selected:
            statement_title = "PROFIT & LOSS Statement"
        else:
            statement_title = ""

        st.markdown(f"<h1 style='text-align: center; font-weight: bold; font-family: Cambria;'>{statement_title}</h1>", unsafe_allow_html=True)

    # Sidebar notification about data loading status
    classes = {}
    if uploaded_files is not None:
        classes = read_data(uploaded_files,balance_sheet_selected,profit_loss_selected)
        if classes:
            # Display success message
            st.sidebar.markdown("<div style='background-color: rgb(220,240,210); text-align: center; font-weight: bold; padding: 30px; color: blue;'>Data loaded successfully!</div>", unsafe_allow_html=True)
        else:
            # Display failure message
            st.sidebar.markdown("<div style='background-color: rgb(220,240,210); text-align: center; font-weight: bold; padding: 30px; color: white;'>Failed to process the file. Please check the format.</div>", unsafe_allow_html=True)

    else:
        st.sidebar.write("Please upload a file to begin.")

    # If the classes data is loaded, proceed to display it in the same format as before
    if classes:
        for top_level_key, sub_hierarchy in classes.items():
            # Calculate the total for the top level
            top_level_total = calculate_total(sub_hierarchy)

            # Styled title for the top level
            # top_level_title = f"{top_level_key}: {value_format(top_level_total)}"
            # st.markdown(f"<h6 style='color: blue; font-weight: bold;'>{top_level_title}</h6>", unsafe_allow_html=True)
            top_level_title = f'<tr><td style="width: 75%;color: blue; font-weight: bold;">{top_level_key}</td><td style="width: 25%;color: blue; font-weight: bold;">{value_format(top_level_total)}</td></tr>'
            st.markdown(f'<table style="width: 100%; border: none; border-radius: 10px;">{top_level_title}</h6>', unsafe_allow_html=True)

            # Create the expander for the top level
            with st.expander(f"{top_level_key}", expanded=False):
                # Generate rows dynamically for all levels
                rows = generate_hierarchy_rows(sub_hierarchy, level=1)

                # Build the HTML table and render it
                table_html = f'<table style="width: 100%; border: none; border-collapse: collapse;">{"".join(rows)}</table>'
                st.markdown(table_html, unsafe_allow_html=True)
