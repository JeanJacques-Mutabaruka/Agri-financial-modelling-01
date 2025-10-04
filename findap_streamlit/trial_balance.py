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
import findap_streamlit.data_aggregation as Findap_aggregation
import django
from django.conf import settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Findap.settings')
django.setup()

class cls_TrialBalance:
    
    @staticmethod
    def fn_init():
        str_Pagetitle = "📈 TRIAL BALANCE"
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
    def fn_get_TB():
        cls_TrialBalance.fn_init()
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
        
        obj_mybutton=st.button("AGGREGATE DATA AND GENERATE TB",key='btn_TB_Aggregate_categories',)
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
            cls_TrialBalance.fn_display_aggregated_data()
            cls_TrialBalance.fn_calculate_TB()


    def fn_display_aggregated_data():
        dic_Allsuperaggregation, dic_Allprocesseddatasets = Findap_aggregation.cls_aggregator.fn_Findap_superaggregation(st.session_state.selected_categories, st.session_state.file_metadata)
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
                lst_numeric_columns = df_Categorycombined.select_dtypes(include="number").columns.tolist()

                # 🎯 **STEP 2: Allow Users to Select Relevant Columns**
                if lst_numeric_columns:
                    with col3:
                        selected_columns = st.multiselect(f"Select columns to display for {category}:",
                                            options=lst_numeric_columns, default=lst_numeric_columns, key=f"selected_columns_{category}" )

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
                            st.download_button(label="Download as CSV", data=csv, file_name=f"{category}_details_data.csv", mime="text/csv")
                        with col_02:
                            if st.button("Generate Excel File", key=f"btn_Excel_{category}"):
                                # Triggered only when the button is clicked

                                df_Sheetnames = filehandler.fn_get_categories_sheetnames()
                                dic_data4Excel = {}
                                for str_mycategory, df_data in dic_Allprocesseddatasets.items():
                                    str_Excel_sheetname = df_Sheetnames.loc[df_Sheetnames["CATEGORY"] == str_mycategory, "SHEET NAME"].values[0]
                                    dic_data4Excel[str_Excel_sheetname] = df_data
                                
                                str_file_name = f"{category} detailed data__V{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.xlsm"
                                obj_excel_data = cls_TrialBalance.generate_excel_download(dic_data=dic_data4Excel,file_name=str_file_name, df_datadetails=df_Categorycombined, str_details_sheetname=category)
                                if obj_excel_data:
                                    st.download_button("📥 Download EXCEL", data=obj_excel_data, file_name=str_file_name, key=f"Detaileddata_{category}")
                                else:
                                    st.error("An error occurred while generating the Excel file.")

            int_countcategories += 1
            st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)

    def fn_calculate_TB():
        dic_Allsuperaggregation, dic_Allprocesseddatasets = Findap_aggregation.cls_aggregator.fn_Findap_superaggregation(
            st.session_state.selected_categories, st.session_state.file_metadata)
        
        lst_TB_columns = [
            "CIT CODE", "DESCRIPTION", "OPENING DEBIT AMOUNT", "OPENING CREDIT AMOUNT",
            "MOVEMENT DEBIT AMOUNT", "MOVEMENT CREDIT AMOUNT", "CLOSING DEBIT AMOUNT", "CLOSING CREDIT AMOUNT", 
            "OBSERVATION", "ORIGIN", "ORIGIN FILE",
            ]
        
        df_myTB = pd.DataFrame(columns=lst_TB_columns)
        df_TBparams = filehandler.load_TB_params()

        str_TB_title = "TRIAL BALANCE"
        st.markdown(
            f"""<h3 style='background-color: rgb(200,215,230); font-weight: bold; color: rgb(0,0,0); padding: 5px; border-radius: 5px;
                font-family: Cambria; text-align: center;'>💡 {str_TB_title} 💡</h3>""",
            unsafe_allow_html=True)
        
        with st.expander(f"🎯 Click to see details"):
            global_min_date = pd.Timestamp.max
            global_max_date = pd.Timestamp.min
            
            for str_key, df_myFindapaggregate in dic_Allsuperaggregation.items():
                if "TRANSACTION DATE" in df_myFindapaggregate.columns:
                    df_myFindapaggregate["TRANSACTION DATE"] = pd.to_datetime(df_myFindapaggregate["TRANSACTION DATE"], errors='coerce')
                    
                    current_min_date = df_myFindapaggregate["TRANSACTION DATE"].min()
                    current_max_date = df_myFindapaggregate["TRANSACTION DATE"].max()

                    if pd.notnull(current_min_date):
                        global_min_date = min(global_min_date, current_min_date)
                    if pd.notnull(current_max_date):
                        global_max_date = max(global_max_date, current_max_date)
            
            global_max_date += timedelta(days=1)
            
            col1, col2, col3, = st.columns([1, 1, 6,])
            with col1:
                dte_Datefrom = st.date_input("📅 From Date:", min_value=global_min_date,max_value=global_max_date, value=global_min_date,
                                            key=f"from_date_TB", format="YYYY-MM-DD")
            with col2:
                dte_Dateto = st.date_input("📅 To Date:", min_value=global_min_date,max_value=global_max_date, value=global_max_date,
                                        key=f"to_date_TB", format="YYYY-MM-DD")
            with col3:
                lst_numeric_columns = ["OPENING DEBIT AMOUNT", "OPENING CREDIT AMOUNT","MOVEMENT DEBIT AMOUNT", "MOVEMENT CREDIT AMOUNT", 
                                    "CLOSING DEBIT AMOUNT", "CLOSING CREDIT AMOUNT", ]
                selected_fields = st.multiselect("Select Fields to Display:", options=lst_numeric_columns, default=lst_numeric_columns,
                                                key=f"selected_columns_TB" )
            
            # Filter data as per the selected date range
            date_to_with_time = pd.Timestamp(dte_Dateto) + pd.Timedelta(hours=23, minutes=59, seconds=59)
            df_myFindapaggregate = df_myFindapaggregate[
                (df_myFindapaggregate["TRANSACTION DATE"] >= pd.Timestamp(dte_Datefrom)) & 
                (df_myFindapaggregate["TRANSACTION DATE"] <= pd.Timestamp(date_to_with_time))
            ]
            
            for index, row in df_TBparams.iterrows():
                str_key = row["FINDAP GLOBAL AGGREGATION"]
                if str_key in dic_Allsuperaggregation:
                    df_myFindapaggregate = dic_Allsuperaggregation[str_key]
                    if "FINDAP CATEGORY" in df_myFindapaggregate.columns:
                        str_Category = row["FINDAP CATEGORY"]
                        str_Description = row["DESCRIPTION"]
                        str_Field = row["FIELD"]
                        str_Citcode = row["TB RRA CODE"]
                        str_way = row["WAY"]
                        str_Observation = row["OBSERVATION"]
                        str_Origin = str_Category + " -- " + str_Field
                        
                        mask = (
                            (df_myFindapaggregate["FINDAP CATEGORY"] == str_Category) &
                            (df_myFindapaggregate["Duplicate Status"] != "IS DUPLICATE") &
                            (df_myFindapaggregate["TRANSACTION DATE"].dt.date >= dte_Datefrom) &
                            (df_myFindapaggregate["TRANSACTION DATE"].dt.date < dte_Dateto)
                        )
                        
                        movement_amount = df_myFindapaggregate.loc[mask, str_Field].sum()
                        movement_debit = movement_amount if str_way == "D" else 0
                        movement_credit = movement_amount if str_way == "C" else 0
                        closing_debit = 0 + movement_debit
                        closing_credit = 0 + movement_credit

                        # Concatenate unique ORIGIN_FILE values
                        origin_files = df_myFindapaggregate.loc[mask, "ORIGIN_FILE"].dropna().unique()
                        str_Originfiles = ", ".join(origin_files)

                        df_myTB = pd.concat(
                            [df_myTB, pd.DataFrame([{
                                "CIT CODE": str_Citcode,
                                "DESCRIPTION": str_Description,
                                "OPENING DEBIT AMOUNT": 0,
                                "OPENING CREDIT AMOUNT": 0,
                                "MOVEMENT DEBIT AMOUNT": movement_debit,
                                "MOVEMENT CREDIT AMOUNT": movement_credit,
                                "CLOSING DEBIT AMOUNT": closing_debit,
                                "CLOSING CREDIT AMOUNT": closing_credit,
                                "OBSERVATION": str_Observation,
                                "ORIGIN": str_Origin,
                                "ORIGIN FILE": str_Originfiles,
                            }])],
                            ignore_index=True
                        )
            
            # Sum up the selected fields
            df_myTB_summary = df_myTB[selected_fields].sum().to_frame(name="Total").T
            df_myTB_summary = df_myTB_summary.map(lambda x: f"{x:,.0f}" if isinstance(x, (int, float)) else "")


            # 🎯 **STEP 5: Display Aggregates as a Styled Summary Table**
            st.markdown("<hr>", unsafe_allow_html=True)

            # 🔹 **Custom Styling for Summary Table**
            summary_styles = [
                {'selector': 'thead th', 'props': [('background-color', '#2b6777'), ('color', 'white'), ('text-align', 'center'), ('font-size', '15px')]},  # Header
                {'selector': 'tbody tr:nth-child(even)', 'props': [('background-color', '#f2f2f2')]},  # Zebra effect
                {'selector': 'td', 'props': [('text-align', 'center'), ('font-size', '25px')]},  # Center align all except first column
                {'selector': 'tbody th', 'props': [('text-align', 'left'), ('font-weight', 'bold')]}  # Left-align first column
            ]

            # Wrapping the table inside a div with CSS to center it
            st.markdown(f"""<div style="display: flex; justify-content: center;">
                    {df_myTB_summary.style.set_table_styles(summary_styles).set_table_attributes('style="width: 50%;"').to_html()}""",
                    unsafe_allow_html=True )

            # Convert full data to CSV & download button
            st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
            
            # Remove rows where all numeric values in lst_numeric_columns are 0
            df_myTB = df_myTB.loc[~(df_myTB[lst_numeric_columns] == 0).all(axis=1)]            
            st.dataframe(df_myTB, use_container_width=True, height=600,hide_index=True)
            csv = df_myTB.to_csv(index=False).encode('utf-8')
            st.download_button(label="Download TB as CSV", data=csv, file_name=f"TB_data.csv", mime="text/csv")

