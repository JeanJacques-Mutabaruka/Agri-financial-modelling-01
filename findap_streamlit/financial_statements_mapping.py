import streamlit as st
import pandas as pd
import numpy as np
import streamlit as st
import pandas as pd
from rapidfuzz import process
from findap_streamlit.Xlsfiles_optimhandler import cls_Customfiles_Filetypehandler as filehandler

def cls_fs_mapping():
    # Load or create example data
    @st.cache_data
    def fn_get_TB_template():
        df_TB_template = filehandler.load_finstatment_map()
        df_TB_template["CIT ACCOUNT NUM - DESCRIPTION"] = df_TB_template["CIT CODE"].astype(str) + " -- " + df_TB_template["CIT CUSTOM DESCRIPTION"].astype(str)
        lst_mapcolumns = ["FIN STATEMENT", "FS CATEGORY", "FS SUB-CATEGORY", "CIT ACCOUNT NUM - DESCRIPTION"]
                        
        # return  df_TB_template.loc[:, lst_mapcolumns]
        return  df_TB_template


    str_Page_title="Trial Balance Mapping"
    st.markdown(f"""
        <h5 style='text-align: center; font-weight: bold; font-family: Cambria; font-size: 25px; padding: 3px; background-color: rgb(220,240,210);color:rgb(0,0,100);
        border-radius: 5px; position: sticky;'>{str_Page_title}</h1>
    """, unsafe_allow_html=True)
    

    st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
    obj_TB_user = st.file_uploader("Upload your Trial Balance (TB)", type=["xls", "xlsx", "xlsb", "xlsm"], accept_multiple_files=True)
    st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)

    # Initialize DataFrame
    df_TB_user = pd.DataFrame()  

    if obj_TB_user:  # Check if files are uploaded
        df_list = []  # Store multiple DataFrames if multiple files are uploaded

        for file in obj_TB_user:
            try:
                df = pd.read_excel(file, header=0, engine="openpyxl")  # "openpyxl" supports .xlsx, .xlsm; use "pyxlsb" for .xlsb
                df_list.append(df)
            except Exception as e:
                st.error(f"Error reading {file.name}: {e}")  # Display error message if reading fails
        
        # Merge all DataFrames if multiple files are uploaded
        if len(df_list) == 1:
            df_TB_user = df_list[0]  # Single file case
        else:
            df_TB_user = pd.concat(df_list, ignore_index=True)  # Combine all files

        # Optional: Store in session state for later use
        st.session_state.df_TB_user = df_TB_user

    TB_template = fn_get_TB_template()
    TB_user = df_TB_user


    st.write("Association between TB Accounts with RRA CIT ACCOUNTS.")

    # Dataframe to store user mappings
    if "mappings" not in st.session_state:
        st.session_state.mappings = pd.DataFrame(columns=["Account", "Account name", "FIN STATEMENT", "FS CATEGORY", "FS SUB-CATEGORY", "CIT ACCOUNT NUM - DESCRIPTION"])

    # Function to dynamically update the dropdown values
    def filter_options(selected_type, selected_category, selected_subcategory, TB_template):
        filtered_template = TB_template
        if selected_type:
            filtered_template = filtered_template[filtered_template["FIN STATEMENT"] == selected_type]
        if selected_category:
            filtered_template = filtered_template[filtered_template["FS CATEGORY"] == selected_category]
        if selected_subcategory:
            filtered_template = filtered_template[filtered_template["FS SUB-CATEGORY"] == selected_subcategory]
        return filtered_template

    def suggest_fs_account(account_name, fs_accounts):
        result = process.extractOne(account_name, fs_accounts)
        if result:  
            match, score, *_ = result  # Unpack only the first two values safely
            return match if score > 80 else None  
        return None  # Return None if no good match is found

    # Mapping table UI
    mapping_data = []



    # Custom CSS for alternating row colors and adding a separator line
    st.markdown("""
        <style>
            .even-row {
                background-color: #f0f0f0;  /* Light grey for even rows */
            }
            .odd-row {
                background-color: #ffffff;  /* White for odd rows */
            }
            .row-separator {
                border-bottom: 1px solid #ddd;  /* Light grey separator line */
            }
        </style>
    """, unsafe_allow_html=True)

    with st.expander("Mapping Options", expanded=True):
        lst_map_colwidth = [15, 15, 15, 15, 40]  # Adjust the column widths as needed

        cols = st.columns(lst_map_colwidth)  
        cols[0].markdown("**Account - Account name**")
        cols[1].markdown("**FIN STATEMENT**")
        cols[2].markdown("**FS CATEGORY**")
        cols[3].markdown("**FS SUB-CATEGORY**")
        cols[4].markdown("**CIT ACCOUNT NUM - DESCRIPTION**")

        # Loop through rows
        for index, row in TB_user.iterrows():
            # Define row style (even or odd)
            row_style = "even-row" if index % 2 == 0 else "odd-row"
            
            # Create a container (div) to apply the row style
            with st.container():
                # st.markdown(f'<div class="{row_style}">', unsafe_allow_html=True)
                st.markdown(f'<div class="even-row">', unsafe_allow_html=True)

                # Define columns for all selections on one row
                cols = st.columns(lst_map_colwidth)  # Adjust the column widths as needed

                # Account and Account name (First column)
                cols[0].write(f"**{row['Account']} - {row['Account name']}**")
                
                # FIN STATEMENT Selection (Second column)
                selected_type = cols[1].selectbox("", [""] + list(TB_template["FIN STATEMENT"].unique()), key=f"type_{index}")
                
                # FS CATEGORY Selection (Third column, filtered by FIN STATEMENT)
                filtered_template = filter_options(selected_type, None, None, TB_template)
                selected_category = cols[2].selectbox("", [""] + list(filtered_template["FS CATEGORY"].unique()), key=f"category_{index}", disabled=not selected_type)
                
                # FS SUB-CATEGORY Selection (Fourth column, filtered by FS CATEGORY)
                filtered_template = filter_options(selected_type, selected_category, None, TB_template)
                selected_subcategory = cols[3].selectbox("", [""] + list(filtered_template["FS SUB-CATEGORY"].unique()), key=f"subcategory_{index}", disabled=not selected_category)
                
                # CIT ACCOUNT NUM - DESCRIPTION Selection (Fifth column, filtered by FS SUB-CATEGORY)
                filtered_template = filter_options(selected_type, selected_category, selected_subcategory, TB_template)
                # suggested_account = suggest_fs_account(row["Account name"], filtered_template["CIT ACCOUNT NUM - DESCRIPTION"].tolist())
                suggested_account = suggest_fs_account(row["Account"], filtered_template["CIT ACCOUNT NUM - DESCRIPTION"].tolist())
                selected_account = cols[4].selectbox("", [""] + list(filtered_template["CIT ACCOUNT NUM - DESCRIPTION"].unique()), key=f"account_{index}", disabled=not selected_subcategory, index=0 if suggested_account is None else list(filtered_template["CIT ACCOUNT NUM - DESCRIPTION"].tolist()).index(suggested_account) + 1)

                # Append the selected data to the mapping list
                mapping_data.append([row["Account"], row["Account name"], selected_type, selected_category, selected_subcategory, selected_account])
                
                # End of the row container
                st.markdown('</div>', unsafe_allow_html=True)
            
            # Add a separator line between rows
            st.markdown(f'<div class="row-separator"></div>', unsafe_allow_html=True)

        # Store selections in session state
        st.session_state.mappings = pd.DataFrame(mapping_data, columns=["Account", "Account name", "FIN STATEMENT", "FS CATEGORY", "FS SUB-CATEGORY", "CIT ACCOUNT NUM - DESCRIPTION"])

    # Validation: Check if all accounts are mapped
    if st.session_state.mappings.isnull().values.any():
        st.warning("Some accounts are not fully mapped. Please complete all selections before exporting.")

    # Validation: Warn about duplicate CIT ACCOUNT NUM - DESCRIPTION mappings
    if st.session_state.mappings["CIT ACCOUNT NUM - DESCRIPTION"].duplicated().any():
        st.warning("Some CIT Accounts are associated with multiple accounts from your TB. Please review if this is intentional.")

    # Display final mapping
    st.subheader("Final Mapping")
    # st.dataframe(st.session_state.mappings,use_container_width=True,height=500)
    st.dataframe(st.session_state.mappings,width=1500,height=500,)

    # Option to download the mapping
    csv = st.session_state.mappings.to_csv(index=False)
    st.download_button(label="Download Mapping as CSV", data=csv, file_name="fs_mapping.csv", mime="text/csv")
