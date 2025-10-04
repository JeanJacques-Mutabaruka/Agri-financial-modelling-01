import numpy as np
import streamlit as st
import pandas as pd
import os
import shutil
import tempfile
from openpyxl import load_workbook
from st_aggrid import AgGrid, GridOptionsBuilder
from io import BytesIO
# from Findapprocessingcode.Xlsfiles_optimhandler import cls_Customfiles_Filetypehandler as filehandler
from findap_streamlit.Xlsfiles_optimhandler import cls_Customfiles_Filetypehandler as filehandler
from findap_streamlit.Xlsfiles_optimhandler import cls_Aws_ParamfileHandler as Awsfilehandler
from datetime import datetime, timedelta
import findap_streamlit.data_aggregation
import django
from django.conf import settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Findap.settings')
django.setup()

class cls_aggregator:
    
    @staticmethod
    def fn_init():
        str_Pagetitle = "📈 DATASETS AGGREGATION BY CATEGORY"
        st.markdown(f"""
            <h1 style='text-align: center; font-weight: bold; font-family: Cambria; font-size: 40px; padding: 10px; background-color: rgb(220,240,210);color:rgb(0,0,105);
            border-radius: 15px; position: sticky;'>{str_Pagetitle}</h1>
        """, unsafe_allow_html=True)

        # if "file_metadata" not in st.session_state and st.session_state.file_metadata:
        if "file_metadata" not in st.session_state:
            str_Warning_message = "No uploaded files found. Please upload data from the main page."
            st.warning(str_Warning_message, icon="⚠️")

    @staticmethod
    def format_numbers(value):
        """Format numbers with commas and red font for negatives."""
        if isinstance(value, (int, float)):
            if value < 0:
                return f'({abs(value):,.0f})'
            return f"{value:,.0f}"
        return value

    @staticmethod
    def generate_excel_download(
            dic_data=None,  # Dictionary {str_category: df_categorydata}
            file_name="data_details.xlsm", 
            str_summary_sheetname="details", 
            df_datadetails=None, 
            str_details_sheetname="Data details",
            template_file='FINDAP_Template_Massiveprocessing.xlsm'
        ):
        try:
            # Define the full path for the template file
            template_path = os.path.normpath(os.path.join(settings.MEDIA_ROOT, template_file))

            # Open the template file as a binary file and write it to a temporary file
            with open(template_path, 'rb') as template_file_obj:
                for str_extension in ['.xls', '.xlsx', '.xlsb', '.xlsm']:
                    if template_file.endswith(str_extension):
                        with tempfile.NamedTemporaryFile(delete=False, suffix=str_extension) as tmp_file:
                            tmp_file.write(template_file_obj.read())
                            destination_path = tmp_file.name

            # Write data to the Excel template
            with pd.ExcelWriter(destination_path, mode="a", engine="openpyxl", engine_kwargs={"keep_vba": True}, if_sheet_exists="overlay") as writer:
                # Write df_datadetails to the specified sheet
                if df_datadetails is not None:
                    df_datadetails.to_excel(writer, index=False, sheet_name=str_details_sheetname)

                # If dic_data is not None, parse it and write each dataframe to a new sheet
                if dic_data is not None:
                    for str_category, df_categorydata in dic_data.items():
                        if isinstance(df_categorydata, pd.DataFrame):
                            # Write each dataframe to its corresponding sheet
                            df_categorydata.to_excel(writer, index=False, sheet_name=str_category)

            # Save the workbook and ensure it is properly closed
            workbook = load_workbook(destination_path, keep_vba=True)
            workbook.save(destination_path)
            workbook.close()

            # Read the final file content as binary for download
            with open(destination_path, "rb") as file:
                file_content = file.read()

            return file_content

        except Exception as e:
            # Log the error properly
            print(f"Error occurred while generating the Excel file: {e}")
            return None

        finally:
            # Ensure cleanup of temporary files if not in use
            try:
                if os.path.exists(destination_path):
                    os.remove(destination_path)
            except PermissionError:
                print(f"Could not delete temporary file: {destination_path}. It may still be in use.")
    @staticmethod
    def fn_combine():
        cls_aggregator.fn_init()
        # Ensure session state for categories is initialized
        if "aggregation_triggered" not in st.session_state:
            st.session_state.aggregation_triggered = False
        if "selected_categories" not in st.session_state:
            st.session_state.selected_categories = []
        # Double continous blue line 
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        # When the button is clicked, trigger aggregation

        st.markdown("""
            <style>
                /* Button Styling */
                div[data-testid="stButton"] > button {
                    background-color: rgb(220,240,210);
                    font-weight: bold;
                    font-style: italic;
                    color: blue;
                    padding: 10px;
                    border-radius: 5px;
                    font-family: Cambria;
                }
                div[data-testid="stButton"] > button:hover {
                    background-color: rgb(200,230,190);
                }

                /* Table Styling */
                .custom-table {
                    background-color: #f0f9f4;
                    border-radius: 8px;
                    padding: 10px;
                    box-shadow: 2px 2px 5px rgba(0, 0, 0, 0.1);
                    border: 1px solid #d0e8d0;
                    width: 100%;
                    text-align: center;
                }

                /* Column Separator */
                .stColumn > div {
                    border-right: 2px dashed #ccc;
                    padding-right: 15px;
                }
                /* Remove right border for last column */
                .stColumn:last-child > div {
                    border-right: none;
                }

                /* Hover Effect */
                .custom-table:hover {
                    background-color: #e8f6e8;
                    transition: 0.3s ease-in-out;
                }
            </style>
        """, unsafe_allow_html=True)
        
        obj_mybutton=st.button("AGGREGATE DATA BY CATEGORY",key='btn_Aggregate_categories',)
        if obj_mybutton:
        # if st.button("AGGREGATE DATA BY CATEGORY"):
            st.session_state.aggregation_triggered = True  # Flag to indicate aggregation is triggered

        if st.session_state.aggregation_triggered:
            if "file_metadata" not in st.session_state or not st.session_state.file_metadata:
                st.warning("No data available for comparison.")
                return

            # Extract unique categories from session state
            lst_Categories = set()
            for dic_myfile_metadata_and_stdzed_dfs in st.session_state.file_metadata.values():
                for lst_values in dic_myfile_metadata_and_stdzed_dfs.values():
                    str_category = lst_values[0]
                    lst_Categories.add(str_category)
            st.session_state.selected_categories = list(lst_Categories)  # Store the categories for selection

        # If button was clicked, show category selection and process aggregation
        if st.session_state.aggregation_triggered:
            cls_aggregator.fn_aggregate_categories(st.session_state.selected_categories, st.session_state.file_metadata)
            cls_aggregator.fn_display_aggregated_data()
            # cls_aggregator.fn_Findap_superaggregation(st.session_state.selected_categories, st.session_state.file_metadata)


    def fn_aggregate_categories(selected_categories, file_metadata):
        """Aggregates data for selected categories, displays details in an expander, and shows a summary table."""
        int_countcategories = 1
        for category in selected_categories:
            if category.upper() not in ["UNKNOWN"]:
                df_Categorycombined = None  

                # Combine relevant data for this category
                for file_name, metadata in file_metadata.items():
                    for sheet_name, values in metadata.items():
                        if values[0] == category:
                            df_cleaned = values[5]  
                            if not df_cleaned.empty:
                                df_cleaned = df_cleaned.copy()
                                df_cleaned["Source File"] = file_name  
                                df_Categorycombined = pd.concat([df_Categorycombined, df_cleaned]) if df_Categorycombined is not None else df_cleaned

                if df_Categorycombined is None or df_Categorycombined.empty:
                    continue
                else:
                    df_Categorycombined = filehandler.fn_check_duplicatedrecords(df_Categorycombined, category)

                # Convert TRANSACTION DATE to datetime if exists
                if "TRANSACTION DATE" in df_Categorycombined.columns:
                    df_Categorycombined["TRANSACTION DATE"] = pd.to_datetime(df_Categorycombined["TRANSACTION DATE"], errors="coerce")
                    df_Categorycombined = df_Categorycombined[df_Categorycombined["TRANSACTION DATE"].notna()]
                

                if df_Categorycombined.empty:
                    continue

                st.markdown(
                    f"""<h5 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px; border-radius: 5px;
                      font-family: Cambria;'>🎯 {int_countcategories}. {category} ({len(df_Categorycombined)} records) </h5>""",
                    unsafe_allow_html=True)
                if df_Categorycombined["TRANSACTION DATE"].min() == datetime(1900, 1, 1):
                    str_date_alert = "⚠️ WARNING: PAY ATTENTION TO TRANSACTIONS WITHOUT DATE !!"
                    st.markdown(f"<div style='background-color: rgb(220,240,210);font-weight: bold; font-size: 20px; font-style: italic; color: rgb(255,0,0); padding: 2px; border-radius: 5px; font-family: Cambria; display: inline-block;'>{str_date_alert}</div>", unsafe_allow_html=True)

                #  **STEP 7: Display Data in an Expander with Styled Table**
                # with st.expander(f"🎯 CLICK HERE TO SEE DETAILS for {category} ({len(df_Categorycombined)} records)") :
                with st.expander(f"🎯 CLICK HERE TO SEE DETAILS.....") :
                    st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                    if ("TRANSACTION DATE" in df_Categorycombined.columns):
                        df_Categorycombined["TRANSACTION DATE"] = pd.to_datetime(df_Categorycombined["TRANSACTION DATE"], errors='coerce')
                        min_date = df_Categorycombined["TRANSACTION DATE"].min()
                        max_date = df_Categorycombined["TRANSACTION DATE"].max() + timedelta(days=1)

                        col1, col2, col3, col4, col5 = st.columns([2,2,8,4,3])
                        with col1:
                            date_from = st.date_input("📅 From Date:", min_value=min_date, max_value=max_date, value=min_date, key=f"from_date_{category}",format="YYYY-MM-DD")
                        with col2:
                            date_to = st.date_input("📅 To Date:", min_value=min_date, max_value=max_date, value=max_date, key=f"to_date_{category}",format="YYYY-MM-DD")

                        date_to_with_time = pd.Timestamp(date_to) + pd.Timedelta(hours=23, minutes=59, seconds=59)
                        df_Categorycombined = df_Categorycombined[
                            (df_Categorycombined["TRANSACTION DATE"] >= pd.Timestamp(date_from)) & 
                            (df_Categorycombined["TRANSACTION DATE"] <= pd.Timestamp(date_to_with_time))
                        ]


                    # 🎯 **STEP 1: Identify Numeric Columns**
                    numeric_columns = df_Categorycombined.select_dtypes(include="number").columns.tolist()

                    # 🎯 **STEP 2: Allow Users to Select Relevant Columns**
                    if numeric_columns:
                        with col3:
                            selected_columns = st.multiselect(f"Select columns to display for {category}:",
                                                options=numeric_columns, default=numeric_columns, key=f"selected_columns_{category}" )

                        # 🎯 **STEP 3: Add Filter for Specific Fields**
                        # Add a multiselect for filtering based on 'Duplicate status' and possibly other fields.
                        filter_fields = ['Duplicate Status']  # Add any other fields here
                        for field in filter_fields:
                            if field in df_Categorycombined.columns:
                                unique_values = df_Categorycombined[field].unique().tolist()
                                with col4:
                                    selected_values = st.multiselect(
                                        f"Filter by {field}:", options=unique_values, default=unique_values, key=f"filter_{field}_{category}" )
                                    # Apply filter if values are selected
                                    if selected_values:
                                        df_Categorycombined = df_Categorycombined[df_Categorycombined[field].isin(selected_values)]

                        if selected_columns:
                            df_filtered = df_Categorycombined[selected_columns]  # Keep only selected columns

                            # 🎯 **STEP 4: Compute All Aggregations**
                            aggregation_functions = ["sum", "min", "mean", "max", "count"]
                            df_aggregated = df_filtered.agg(aggregation_functions)

                            with col5:
                                # 🎯 **Filter Aggregation Rows (Sum, Average, Max, Min)**
                                selected_aggregations = st.multiselect(
                                    "Aggregation function:", 
                                    options=aggregation_functions, default=["sum"],key=f"selected_aggregations_{category}")

                            # Filter the DataFrame based on selected aggregation rows
                            df_aggregated = df_aggregated.loc[selected_aggregations]

                            # 🔹 Fix Index & Round Values
                            df_aggregated.index = selected_aggregations 
                            df_aggregated = df_aggregated.round(0)

                            # 🔹 Convert to Readable Format with Thousand Separators
                            df_aggregated = df_aggregated.map(lambda x: f"{x:,.0f}" if isinstance(x, (int, float)) else "")

                            # 🎯 **STEP 5: Display Aggregates as a Styled Summary Table**
                            st.markdown("<hr>", unsafe_allow_html=True)

                            # 🔹 **Custom Styling for Summary Table**
                            summary_styles = [
                                {'selector': 'thead th', 'props': [('background-color', '#2b6777'), ('color', 'white'), ('text-align', 'center')]},  # Header
                                {'selector': 'tbody tr:nth-child(even)', 'props': [('background-color', '#f2f2f2')]},  # Zebra effect
                                {'selector': 'td', 'props': [('text-align', 'center')]},  # Center align all except first column
                                {'selector': 'tbody th', 'props': [('text-align', 'left'), ('font-weight', 'bold')]}  # Left-align first column
                            ]

                            st.markdown(df_aggregated.style.set_table_styles(summary_styles).to_html(), unsafe_allow_html=True)

                            # Convert aggregated data to CSV & download button
                            csv = df_aggregated.to_csv(index=True).encode('utf-8')
                            st.download_button(label="Download.....CSV", data=csv, file_name=f"{category}_aggregated_data.csv", mime="text/csv")

                            st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                            st.dataframe(df_Categorycombined, use_container_width=True, height=400,hide_index=True)

                            col_01, col_02 = st.columns([1,1])
                            with col_01:
                                csv = df_Categorycombined.to_csv(index=False).encode('utf-8')
                                st.download_button(label=f"Download CSV for {category} ", data=csv, file_name=f"{category}_details_data.csv", mime="text/csv")
                            with col_02:
                                if st.button("Generate Excel File", key=f"btn_Excel_{category}"):
                                    # Triggered only when the button is clicked
                                    str_file_name = f"{category} detailed data__V{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.xlsm"
                                    df_Sheetnames = filehandler.fn_get_categories_sheetnames()
                                    str_Excel_sheetname = df_Sheetnames.loc[df_Sheetnames["CATEGORY"] == category, "SHEET NAME"].values[0]
                                    obj_excel_data = cls_aggregator.generate_excel_download(file_name=str_file_name, df_datadetails=df_Categorycombined, str_details_sheetname=str_Excel_sheetname)
                                    if obj_excel_data:
                                        st.download_button("📥 Download EXCEL", data=obj_excel_data, file_name=str_file_name, key=f"Detaileddata_{category}")
                                    else:
                                        st.error("An error occurred while generating the Excel file.")

                            cls_aggregator.fn_display_Ifrs9_tables(category,df_Categorycombined)
                            cls_aggregator.fn_display_Ifrs9_transition_matrix(category,df_Categorycombined)


                        int_countcategories += 1
                    else:
                        str_nonumeric_alert = "⚠️ WARNING: NO NUMERIC COLUMNS WERE DETECTED !!"
                        st.markdown(f"<div style='background-color: rgb(220,240,210);font-weight: bold; font-size: 20px; font-style: italic; color: rgb(255,0,0); padding: 2px; border-radius: 5px; font-family: Cambria; display: inline-block;'>{str_nonumeric_alert}</div>", unsafe_allow_html=True)

                if category == 'MODEL IFRS9 DATA INPUT':
                    st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                    btn_get_aggregated_transition_matrix = st.button ("GET GLOBAL TRANSITION MATRIX", key="btn_get_aggregated_transition_matrix")
                    if btn_get_aggregated_transition_matrix: 
                        cls_aggregator.fn_choose_aggregated_Ifrs9_criteria(category,df_Categorycombined)

    def fn_Findap_superaggregation(selected_categories, file_metadata):
        """Aggregates data for selected categories, displays details in an expander, and shows a summary table."""
        dic_Allprocesseddatasets={}
        dic_Allsuperaggregation={}
        df_FindapcombinedAnalysis = pd.DataFrame()
        df_FindapcombinedCashflows = pd.DataFrame()
        df_FindapcombinedRRAdsc = pd.DataFrame()
        df_FindapcombinedPayrollWht = pd.DataFrame()

        dic_Findap_Grouping_types = {
            'Findap_GlobalAnalysis': 'FINDAP GLOBAL ANALYSIS HEADERS',
            'Findap_Cashflowdata': 'FINDAP CASHFLOWS GLOBAL ANALYSIS HEADERS',
            'Findap_RRAdsccombined': 'FINDAP RRA DATASCIENCE COMBINED',
            'Findap_Grouping_WHT': 'FINDAP HARMONIZED WHT',
        }

        # Initialize empty lists to hold the DataFrames to concatenate
        lst_dfs_FindapcombinedAnalysis = []
        lst_dfs_FindapcombinedCashflows = []
        lst_dfs_FindapcombinedRRAdsc = []
        lst_dfs_FindapcombinedWht = []

        # Mapping of analysis type to DataFrame list
        dic_combined_lists = {
            'Findap_GlobalAnalysis': lst_dfs_FindapcombinedAnalysis,
            'Findap_Cashflowdata': lst_dfs_FindapcombinedCashflows,
            'Findap_RRAdsccombined': lst_dfs_FindapcombinedRRAdsc,
            'Findap_Grouping_WHT': lst_dfs_FindapcombinedWht,
        }

        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)

        int_countcategories = 1
        for category in selected_categories:
            if category.upper() not in ["UNKNOWN"]:
                df_Categorycombined = None  

                # Combine relevant data for this category
                for file_name, metadata in file_metadata.items():
                    for sheet_name, values in metadata.items():
                        if values[0] == category:
                            df_cleaned = values[5]  
                            if not df_cleaned.empty:
                                df_cleaned = df_cleaned.copy()
                                df_cleaned["Source File"] = file_name  
                                df_Categorycombined = pd.concat([df_Categorycombined, df_cleaned]) if df_Categorycombined is not None else df_cleaned

                if df_Categorycombined is None or df_Categorycombined.empty:
                    continue
                else:
                    df_Categorycombined = filehandler.fn_check_duplicatedrecords(df_Categorycombined, category)

                # Convert TRANSACTION DATE to datetime if exists
                if "TRANSACTION DATE" in df_Categorycombined.columns:
                    df_Categorycombined["TRANSACTION DATE"] = pd.to_datetime(df_Categorycombined["TRANSACTION DATE"], errors="coerce")
                    df_Categorycombined = df_Categorycombined[df_Categorycombined["TRANSACTION DATE"].notna()]
                
                dic_Allprocesseddatasets[category]=df_Categorycombined

        for str_Filecategory, df_mycurrentdataset in dic_Allprocesseddatasets.items():
            for str_analysis_type, str_myheader in dic_Findap_Grouping_types.items():
                df_Normalised = filehandler.fn_add_data2combined(df_mycurrentdataset, str_Filecategory, str_analysis_type, str_myheader)
                dic_combined_lists[str_analysis_type].append(df_Normalised)

        # Concatenate DataFrames once after accumulation
        df_FindapcombinedAnalysis = pd.concat(lst_dfs_FindapcombinedAnalysis, ignore_index=True)
        df_FindapcombinedCashflows = pd.concat(lst_dfs_FindapcombinedCashflows, ignore_index=True)
        df_FindapcombinedRRAdsc = pd.concat(lst_dfs_FindapcombinedRRAdsc, ignore_index=True)
        df_FindapcombinedPayrollWht = pd.concat(lst_dfs_FindapcombinedWht, ignore_index=True)

        if len(df_FindapcombinedAnalysis.index)!=0:
            str_myfilecategory='Findap Combined GlobalAnalysis'
            df_Superaggregated = filehandler.fn_check_duplicatedrecords(df_FindapcombinedAnalysis,str_myfilecategory)
            dic_Allsuperaggregation[str_myfilecategory] = df_Superaggregated

        if len(df_FindapcombinedCashflows.index)!=0:
            str_myfilecategory='Findap Combined Cashflowdata'
            df_Superaggregated = filehandler.fn_check_duplicatedrecords(df_FindapcombinedCashflows,str_myfilecategory)
            dic_Allsuperaggregation[str_myfilecategory] = df_Superaggregated

        if len(df_FindapcombinedRRAdsc.index)!=0:
            str_myfilecategory='Findap Combined RRAdsc'
            df_Superaggregated = filehandler.fn_check_duplicatedrecords(df_FindapcombinedRRAdsc,str_myfilecategory)
            dic_Allsuperaggregation[str_myfilecategory] = df_Superaggregated

        if len(df_FindapcombinedPayrollWht.index)!=0:
            str_myfilecategory='Findap Combined PAYROLL-WHT'
            df_Superaggregated = filehandler.fn_check_duplicatedrecords(df_FindapcombinedPayrollWht,str_myfilecategory)
            dic_Allsuperaggregation[str_myfilecategory] = df_Superaggregated
        
        return dic_Allsuperaggregation, dic_Allprocesseddatasets
    
    def fn_display_aggregated_data():
        dic_Allsuperaggregation, dic_Allprocesseddatasets = cls_aggregator.fn_Findap_superaggregation(st.session_state.selected_categories, st.session_state.file_metadata)
        int_countcategories = 1
        for category, df_Categorycombined in dic_Allsuperaggregation.items():
            st.markdown(
                f"""<h3 style='background-color: rgb(200,215,230); font-weight: bold; color: rgb(0,0,0); padding: 5px; border-radius: 5px;
                    font-family: Cambria; text-align: center;'>💡 {int_countcategories}. {category} ({len(df_Categorycombined)} records) 💡</h3>""",
                unsafe_allow_html=True)
            #  **STEP 7: Display Data in an Expander with Styled Table**
            with st.expander(f"🎯 Category: {category} ({len(df_Categorycombined)} records)") :
                if ("TRANSACTION DATE" in df_Categorycombined.columns):
                    df_Categorycombined["TRANSACTION DATE"] = pd.to_datetime(df_Categorycombined["TRANSACTION DATE"], errors='coerce')
                    min_date = df_Categorycombined["TRANSACTION DATE"].min()
                    max_date = df_Categorycombined["TRANSACTION DATE"].max() + timedelta(days=1)

                    col1, col2, col3, col4, col5 = st.columns([2,2,8,4,3])
                    with col1:
                        date_from = st.date_input("📅 From Date:", min_value=min_date, max_value=max_date, value=min_date, key=f"from_date_{category}",format="YYYY-MM-DD")
                    with col2:
                        date_to = st.date_input("📅 To Date:", min_value=min_date, max_value=max_date, value=max_date, key=f"to_date_{category}",format="YYYY-MM-DD")

                    date_to_with_time = pd.Timestamp(date_to) + pd.Timedelta(hours=23, minutes=59, seconds=59)
                    df_Categorycombined = df_Categorycombined[
                        (df_Categorycombined["TRANSACTION DATE"] >= pd.Timestamp(date_from)) & 
                        (df_Categorycombined["TRANSACTION DATE"] <= pd.Timestamp(date_to_with_time))
                    ]

                # 🎯 **STEP 1: Identify Numeric Columns**
                numeric_columns = df_Categorycombined.select_dtypes(include="number").columns.tolist()

                # 🎯 **STEP 2: Allow Users to Select Relevant Columns**
                if numeric_columns:
                    with col3:
                        selected_columns = st.multiselect(f"Select columns to display for {category}:",
                                            options=numeric_columns, default=numeric_columns, key=f"selected_columns_{category}" )

                    # 🎯 **STEP 3: Add Filter for Specific Fields**
                    # Add a multiselect for filtering based on 'Duplicate status' and possibly other fields.
                    filter_fields = ['Duplicate Status']  # Add any other fields here
                    for field in filter_fields:
                        if field in df_Categorycombined.columns:
                            unique_values = df_Categorycombined[field].unique().tolist()
                            with col4:
                                selected_values = st.multiselect(
                                    f"Filter by {field}:", options=unique_values, default=unique_values, key=f"filter_{field}_{category}" )
                                # Apply filter if values are selected
                                if selected_values:
                                    df_Categorycombined = df_Categorycombined[df_Categorycombined[field].isin(selected_values)]

                    if selected_columns:
                        df_filtered = df_Categorycombined[selected_columns]  # Keep only selected columns

                        # 🎯 **STEP 4: Compute All Aggregations**
                        aggregation_functions = ["sum", "min", "mean", "max", "count"]
                        df_aggregated = df_filtered.agg(aggregation_functions)

                        with col5:
                            # 🎯 **Filter Aggregation Rows (Sum, Average, Max, Min)**
                            selected_aggregations = st.multiselect(
                                "Aggregation function:", 
                                options=aggregation_functions, default=["sum"],key=f"selected_aggregations_{category}")

                        # Filter the DataFrame based on selected aggregation rows
                        df_aggregated = df_aggregated.loc[selected_aggregations]

                        # 🔹 Fix Index & Round Values
                        df_aggregated.index = selected_aggregations 
                        df_aggregated = df_aggregated.round(0)

                        # 🔹 Convert to Readable Format with Thousand Separators
                        df_aggregated = df_aggregated.map(lambda x: f"{x:,.0f}" if isinstance(x, (int, float)) else "")

                        # 🎯 **STEP 5: Display Aggregates as a Styled Summary Table**
                        st.markdown("<hr>", unsafe_allow_html=True)

                        # 🔹 **Custom Styling for Summary Table**
                        summary_styles = [
                            {'selector': 'thead th', 'props': [('background-color', '#2b6777'), ('color', 'white'), ('text-align', 'center')]},  # Header
                            {'selector': 'tbody tr:nth-child(even)', 'props': [('background-color', '#f2f2f2')]},  # Zebra effect
                            {'selector': 'td', 'props': [('text-align', 'center')]},  # Center align all except first column
                            {'selector': 'tbody th', 'props': [('text-align', 'left'), ('font-weight', 'bold')]}  # Left-align first column
                        ]

                        st.markdown(df_aggregated.style.set_table_styles(summary_styles).to_html(), unsafe_allow_html=True)

                        # Convert aggregated data to CSV & download button
                        csv = df_aggregated.to_csv(index=True).encode('utf-8')
                        st.download_button(label="Download as CSV", data=csv, file_name=f"{category}_aggregated_data.csv", mime="text/csv")

                        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                        st.dataframe(df_Categorycombined, use_container_width=True, height=400,hide_index=True)

                        col_01, col_02 = st.columns([1,1])
                        with col_01:
                            csv = df_Categorycombined.to_csv(index=False).encode('utf-8')
                            st.download_button(label=f"Download {category} as CSV", data=csv, file_name=f"{category}_details_data.csv", mime="text/csv")
                        with col_02:
                            if st.button("Generate Excel File", key=f"btn_Excel_{category}"):
                                # Triggered only when the button is clicked

                                df_Sheetnames = filehandler.fn_get_categories_sheetnames()
                                dic_data4Excel = {}
                                for str_mycategory, df_data in dic_Allprocesseddatasets.items():
                                    str_Excel_sheetname = df_Sheetnames.loc[df_Sheetnames["CATEGORY"] == str_mycategory, "SHEET NAME"].values[0]
                                    dic_data4Excel[str_Excel_sheetname] = df_data
                                
                                str_file_name = f"{category} detailed data__V{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.xlsm"
                                obj_excel_data = cls_aggregator.generate_excel_download(dic_data=dic_data4Excel,file_name=str_file_name, df_datadetails=df_Categorycombined, str_details_sheetname=category)
                                if obj_excel_data:
                                    st.download_button("📥 Download EXCEL", data=obj_excel_data, file_name=str_file_name, key=f"Detaileddata_{category}")
                                else:
                                    st.error("An error occurred while generating the Excel file.")

            int_countcategories += 1
            st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)

    def fn_display_Ifrs9_tables(str_category, df_Categorycombined):
        if str_category=='MODEL IFRS9 DATA INPUT':
            st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
            st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)

            df_Categorycombined['FIRST CUTOFF DATE'] = pd.to_datetime(df_Categorycombined['FIRST CUTOFF DATE'], errors='coerce')
            df_Categorycombined['TRANSACTION DATE'] = pd.to_datetime(df_Categorycombined['TRANSACTION DATE'], errors='coerce')
            unique_cutoff_dates = sorted(df_Categorycombined['FIRST CUTOFF DATE'].dropna().unique())
            formatted_cutoff_dates = [date.strftime('%d-%m-%Y') for date in unique_cutoff_dates]

            # Multiselect for user to choose values
            lst_values2summarize = st.radio("Select data to summarize:", options=['MAPPED CLASSIFICATION', 'LOAN BALANCE'], 
                        index=0, horizontal=True,)

            if lst_values2summarize:
                df_Ifrs9_Summary = df_Categorycombined.pivot_table(index=['LOAN ACCOUNT NUMBER', 'CLIENT SECTOR'],  
                    columns='TRANSACTION DATE',  values = lst_values2summarize,
                    aggfunc=lambda x: ' | '.join(map(str, x)) ).reset_index()
                    
                df_Ifrs9_Summary = df_Ifrs9_Summary.fillna("")
                df_Ifrs9_Summary.columns = ['ACCOUNT NUMBER', 'CLIENT SECTOR'] + formatted_cutoff_dates

                st.markdown(
                    f"""<h5 style='background-color: rgb(200,215,230); font-weight: bold; color: rgb(0,0,0); padding: 5px; border-radius: 5px;
                        font-family: Cambria; text-align: center;'>💡 {str_category} SUMMARY ({len(df_Ifrs9_Summary)} records) 💡</h5>""",
                    unsafe_allow_html=True)
                st.dataframe(df_Ifrs9_Summary, use_container_width=True, height=400,hide_index=True)
                obj_Summary_csv=df_Ifrs9_Summary.to_csv(index=False).encode('utf-8')
                st.download_button(label="Download SUMMARY as CSV", data=obj_Summary_csv, file_name=f"{str_category}_Summary_data_{datetime.now().strftime('%d-%m-%Y %H%M%S')}.csv", mime="text/csv")



    def fn_display_Ifrs9_transition_matrix(str_category, df_Categorycombined):
        st.markdown("""<div style="border-top: 1px solid green; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        st.markdown("""<div style="border-top: 1px solid green; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        if str_category == 'MODEL IFRS9 DATA INPUT':
            # Step 1: Store loan data in session state for efficiency
            if 'loan_data_dict' not in st.session_state:
                st.session_state.loan_data_dict = {
                    loan_account: group
                    for loan_account, group in df_Categorycombined.groupby('LOAN ACCOUNT NUMBER')
                }
            loan_data_dict = st.session_state.loan_data_dict

            # Step 2: User Inputs (Date Range & Client Sector)
            st.markdown("### Select Criteria:")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                # st.markdown("**Start Date**")
                unique_dates = sorted(df_Categorycombined['TRANSACTION DATE'].dropna().unique())
                dte_Startdate = st.selectbox("Start date", unique_dates, index=0)

            with col2:
                default_end_index = next((i for i, date in enumerate(unique_dates) if date >= dte_Startdate + timedelta(days=365)), len(unique_dates)-1)
                dte_Enddate = st.selectbox("End Date", unique_dates, index=default_end_index)

            with col3:
                st.markdown("**Number of Months**")
                int_Nbofmonths = (dte_Enddate.year - dte_Startdate.year) * 12 + (dte_Enddate.month - dte_Startdate.month)
                st.write(f"{int_Nbofmonths} months")

            with col4:
                unique_sectors = sorted(df_Categorycombined['CLIENT SECTOR'].dropna().unique())
                lst_Sector = st.selectbox("Client Sector", unique_sectors)

            # Step 3: Filter loan accounts by client sector using cached loan_data_dict
            filtered_loan_data_dict = {
                loan_account: group
                for loan_account, group in loan_data_dict.items() if group['CLIENT SECTOR'].iloc[0] == lst_Sector
            }

            # Step 4: Create df_start and df_end
            df_start = pd.concat(
                [group[group['TRANSACTION DATE'] == dte_Startdate][['LOAN ACCOUNT NUMBER', 'MAPPED CLASSIFICATION', 'LOAN BALANCE']]
                for group in filtered_loan_data_dict.values()],
                ignore_index=True
            )

            df_end = pd.concat(
                [group[group['TRANSACTION DATE'] == dte_Enddate][['LOAN ACCOUNT NUMBER', 'MAPPED CLASSIFICATION']]
                for group in filtered_loan_data_dict.values()],
                ignore_index=True
            )

            df_start = df_start.groupby('LOAN ACCOUNT NUMBER').first().reset_index()
            df_end = df_end.groupby('LOAN ACCOUNT NUMBER').first().reset_index()

            # Step 5: Merge df_start with df_end
            df_transition = df_start.merge(df_end, on='LOAN ACCOUNT NUMBER', how='left', suffixes=('_start', '_end'))
            df_transition['MAPPED CLASSIFICATION_end'].fillna("SETTLED", inplace=True)

            # Step 6: Create Transition Matrix
            classifications = sorted(df_Categorycombined['MAPPED CLASSIFICATION'].dropna().unique().tolist()) + ["SETTLED"]
            df_Transition = pd.DataFrame(0, index=classifications + ["Total"], columns=classifications)

            # Aggregate transitions
            df_matrix = df_transition.groupby(['MAPPED CLASSIFICATION_start', 'MAPPED CLASSIFICATION_end'])['LOAN BALANCE'].sum().reset_index()

            # Populate transition matrix
            for _, row in df_matrix.iterrows():
                start_class, end_class, balance = row
                if start_class in classifications and end_class in classifications:
                    df_Transition.loc[start_class, end_class] += balance

            # Add "Total" row
            df_Transition.loc["Total"] = df_Transition.sum()

            # 🔹 Format Table for Readability
            df_Transition = df_Transition.map(lambda x: f"{x:,.0f}" if isinstance(x, (int, float)) else "")

            # Step 7: Custom Styling for the DataFrame
            # st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown("<h5 style='text-align: center;'>Transition Matrix</h3>", unsafe_allow_html=True)

            summary_styles = [
                {'selector': 'thead th', 'props': [('background-color', '#2b6777'), ('color', 'white'), ('text-align', 'center')]},  # Header
                {'selector': 'tbody tr:nth-child(even)', 'props': [('background-color', '#f2f2f2')]},  # Zebra effect
                {'selector': 'td', 'props': [('text-align', 'center')]},  # Center align all cells
                {'selector': 'tbody th', 'props': [('text-align', 'left'), ('font-weight', 'bold')]},  # Left-align row headers
                {'selector': 'tbody tr:last-child', 'props': [('font-weight', 'bold'), ('color', 'blue'), ('font-size', '16px')]}  # Bold & Blue "Total" row
            ]

            st.markdown(f"""
                <div style="display: flex; justify-content: center;">
                    {df_Transition.style.set_table_styles(summary_styles).to_html()} """, unsafe_allow_html=True)


            # Step 8: Enable CSV Export
            obj_Transition_csv = df_Transition.to_csv(index=True).encode('utf-8')
            st.download_button(
                label="Download Transition Matrix as CSV",
                data=obj_Transition_csv,
                file_name=f"Transition_Matrix_{datetime.now().strftime('%d-%m-%Y_%H%M%S')}.csv",
                mime="text/csv"
            )



    def fn_choose_aggregated_Ifrs9_criteria(str_category, df_Categorycombined):
        st.markdown("<div style='border-top: 1px solid green;'></div>", unsafe_allow_html=True)

        if str_category == 'MODEL IFRS9 DATA INPUT':
            st.markdown("#### Select Date Range & Sector:")

            col1, col2, col3 = st.columns(3)

            with col1:
                unique_dates = sorted(df_Categorycombined['TRANSACTION DATE'].dropna().unique())
                dte_Startdate = st.selectbox("Start Date", unique_dates, index=0, key="start_date")
            
            with col2:
                dte_Enddate = st.selectbox("End Date", unique_dates, index=len(unique_dates) - 1, key="end_date")

            with col3:
                unique_sectors = sorted(df_Categorycombined['CLIENT SECTOR'].dropna().unique())
                lst_Sector = st.selectbox("Client Sector", unique_sectors, key="sector")

            # ✅ Execute transition matrix function only if button is clicked
            if st.button("CALCULATE", key="btn_calculate_Globaltransition_matrix"):
                cls_aggregator.fn_aggregated_Ifrs9_transition_matrix(str_category, df_Categorycombined, unique_dates, dte_Startdate, dte_Enddate, lst_Sector)

    def fn_aggregated_Ifrs9_transition_matrix(str_category, df_Categorycombined, unique_dates, dte_Startdate, dte_Enddate, lst_Sector):
        st.write("✅ Function `fn_aggregated_Ifrs9_transition_matrix` started!")  # Debug log

        if str_category == 'MODEL IFRS9 DATA INPUT':
            st.write("✅ Processing data for:", lst_Sector)

            # **Step 1: Load or Initialize Cached Data**
            if 'loan_data_dict' not in st.session_state:
                st.session_state.loan_data_dict = {
                    loan_account: group
                    for loan_account, group in df_Categorycombined.groupby('LOAN ACCOUNT NUMBER')
                }
            loan_data_dict = st.session_state.loan_data_dict

            date_range = [date for date in unique_dates if dte_Startdate <= date <= dte_Enddate]
            st.write(f"✅ Date range selected: {dte_Startdate} to {dte_Enddate}")  # Debug log

            # **Step 2: Avoid Cache Issues**
            cache_key = f"transition_matrix_{lst_Sector}_{dte_Startdate}_{dte_Enddate}"
            if cache_key in st.session_state:
                df_Aggregated_Transition = st.session_state[cache_key]
                st.write("✅ Loaded from cache!")
            else:
                classifications = sorted(df_Categorycombined['MAPPED CLASSIFICATION'].dropna().unique().tolist()) + ["SETTLED"]
                df_Aggregated_Transition = pd.DataFrame(0, index=classifications + ["Total"], columns=classifications)

                # **Step 3: Process Data**
                for start_date in date_range:
                    end_date = start_date + timedelta(days=365)
                    end_date = min(end_date, dte_Enddate)

                    filtered_loan_data_dict = {
                        loan_account: group
                        for loan_account, group in loan_data_dict.items() if group['CLIENT SECTOR'].iloc[0] == lst_Sector
                    }

                    df_start = pd.concat(
                        [group[group['TRANSACTION DATE'] == start_date][['LOAN ACCOUNT NUMBER', 'MAPPED CLASSIFICATION', 'LOAN BALANCE']]
                        for group in filtered_loan_data_dict.values()],
                        ignore_index=True
                    ).groupby('LOAN ACCOUNT NUMBER').first().reset_index()

                    df_end = pd.concat(
                        [group[group['TRANSACTION DATE'] == end_date][['LOAN ACCOUNT NUMBER', 'MAPPED CLASSIFICATION']]
                        for group in filtered_loan_data_dict.values()],
                        ignore_index=True
                    ).groupby('LOAN ACCOUNT NUMBER').first().reset_index()

                    df_transition = df_start.merge(df_end, on='LOAN ACCOUNT NUMBER', how='left', suffixes=('_start', '_end'))
                    df_transition['MAPPED CLASSIFICATION_end'].fillna("SETTLED", inplace=True)

                    df_matrix = df_transition.groupby(['MAPPED CLASSIFICATION_start', 'MAPPED CLASSIFICATION_end'])['LOAN BALANCE'].sum().reset_index()

                    for _, row in df_matrix.iterrows():
                        start_class, end_class, balance = row
                        if start_class in classifications and end_class in classifications:
                            df_Aggregated_Transition.loc[start_class, end_class] += balance

                df_Aggregated_Transition.loc["Total"] = df_Aggregated_Transition.sum()
                st.session_state[cache_key] = df_Aggregated_Transition

            # **Step 4: Display Results**
            st.write("✅ Final Dataframe:")
            st.write(df_Aggregated_Transition)  # Show raw data for debugging

            df_display = df_Aggregated_Transition.map(lambda x: f"{x:,.0f}" if isinstance(x, (int, float)) else "")
            
            st.markdown("<h5 style='text-align: center;'>Aggregated Transition Matrix</h5>", unsafe_allow_html=True)
            st.dataframe(df_display)

            obj_Aggregated_Transition_csv = df_Aggregated_Transition.to_csv(index=True).encode('utf-8')
            st.download_button(
                label="Download Aggregated Transition Matrix as CSV",
                data=obj_Aggregated_Transition_csv,
                file_name=f"Aggregated_Transition_Matrix_{datetime.now().strftime('%d-%m-%Y_%H%M%S')}.csv",
                mime="text/csv"
            )
