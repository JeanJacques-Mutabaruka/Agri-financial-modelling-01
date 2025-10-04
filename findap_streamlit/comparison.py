import numpy as np
import streamlit as st
import pandas as pd
from st_aggrid import AgGrid, GridOptionsBuilder
from io import BytesIO
# from Findapprocessingcode.Xlsfiles_optimhandler import cls_Customfiles_Filetypehandler as filehandler
from findap_streamlit.Xlsfiles_optimhandler import cls_Customfiles_Filetypehandler as filehandler
from datetime import datetime, timedelta
import findap_streamlit
import findap_streamlit.comparison

class cls_Comparison:
    
    @staticmethod
    def fn_init():
        str_Pagetitle = "📈 DATASETS ANALYSIS BY CATEGORIES GROUPS"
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
    def generate_excel_download(df_summary, file_name="pivot_table.xlsx",str_summary_sheetname="Summary",df_datadetails=None,str_details_sheetname='Data details'):
        """Generate downloadable Excel file from DataFrame."""
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_summary.to_excel(writer, index=True, sheet_name=str_summary_sheetname)
            df_datadetails.to_excel(writer, index=False, sheet_name=str_details_sheetname)
        output.seek(0)
        return output


    @staticmethod
    def fn_compare_groups():
        # Trigger comparison of categories within the same FINANCIAL STATEMENT GROUP.

        cls_Comparison.fn_init()

        if "comparison_triggered" not in st.session_state:
            st.session_state.comparison_triggered = False
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)

        # Add CSS for button and table styling
        st.markdown("""
            <style>
                /* Button Styling */
                div[data-testid="stButton"] > button {
                    background-color: rgb(220,240,210);
                    font-weight: bold;
                    font-style: italic;
                    font-size: 40px;
                    font-size: 2px;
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

        obj_mybutton = st.button("GET DATA SUMMARIES COMPARISONS within GROUPS", key="btn_Compare_within_Groups")
        if obj_mybutton:
            st.session_state.comparison_triggered = True

        if st.session_state.comparison_triggered:
            if "file_metadata" not in st.session_state or not st.session_state.file_metadata:
                st.warning("No data available for comparison.")
                return
            
            data_groups = {}

            # 🟢 Organize Data by Group & Category
            for file_name, metadata in st.session_state.file_metadata.items():
                for sheet_name, values in metadata.items():
                    category = values[0]
                    df_cleaned = values[5]
                    
                    if "FINANCIAL STATEMENT GROUP" in df_cleaned.columns:
                        unique_groups = df_cleaned["FINANCIAL STATEMENT GROUP"].unique()
                        
                        for group in unique_groups:
                            if group not in data_groups:
                                data_groups[group] = {}
                            
                            df_group = df_cleaned[df_cleaned["FINANCIAL STATEMENT GROUP"] == group].copy()
                            df_group["Source File"] = file_name

                            if "TRANSACTION DATE" in df_group.columns:
                                df_group["YEAR"] = df_group["TRANSACTION DATE"].dt.year
                                df_group["YEAR-MONTH"] = df_group["TRANSACTION DATE"].dt.strftime("%Y-%m")
                            
                            if category not in data_groups[group]:
                                data_groups[group][category] = df_group
                            else:
                                data_groups[group][category] = pd.concat([data_groups[group][category], df_group])

            int_countgroups = 1
            for group, categories in data_groups.items():
                st.markdown(f"### 📌 {int_countgroups}- {group} data : {len(categories)} categories")

                # 🟢 Apply "Duplicate Status" Calculation at Group Level BEFORE Filtering
                for category in categories:
                    categories[category] = filehandler.fn_check_duplicatedrecords(categories[category], category)

                with st.expander(f"Group: {group}"):

                    # 🟢 Styled Filter Box
                    st.markdown("""<div style="border-top: 1px solid blue; margin-top: 10px; margin-bottom: 10px;"></div>""", unsafe_allow_html=True,)
                    str_Filters_title=" 🔍 Filters"
                    st.markdown(f"""
                        <h5 style='text-align: center; font-weight: bold; font-family: Cambria; font-size: 25px; padding: 3px; background-color: rgb(220,240,210);color:rgb(0,0,100);
                        border-radius: 5px; position: sticky;'>{str_Filters_title}</h1>
                    """, unsafe_allow_html=True)
                    
                    # 🟢 DATE FILTER
                    if any("TRANSACTION DATE" in df.columns for df in categories.values()):
                        min_date = min(df["TRANSACTION DATE"].min() for df in categories.values() if "TRANSACTION DATE" in df.columns)
                        max_date = max(df["TRANSACTION DATE"].max() for df in categories.values() if "TRANSACTION DATE" in df.columns) + timedelta(days=1)

                        col1, col2, col3 = st.columns([1,1,4])
                        with col1:
                            date_from = st.date_input("📅 From Date:", min_value=min_date, max_value=max_date, value=min_date, key=f"from_date_{group}",format="YYYY-MM-DD")
                        with col2:
                            date_to = st.date_input("📅 To Date:", min_value=min_date, max_value=max_date, value=max_date, key=f"to_date_{group}",format="YYYY-MM-DD")

                    # 🟢 DUPLICATE STATUS FILTER
                    if any("Duplicate Status" in df.columns for df in categories.values()):
                        unique_duplicates = set()
                        for df in categories.values():
                            if "Duplicate Status" in df.columns:
                                unique_duplicates.update(df["Duplicate Status"].dropna().unique())

                        with col3:
                            selected_duplicates = st.multiselect(
                                f"🛑 Filter by Duplicate Status for {group}:",
                                sorted(unique_duplicates),
                                default=sorted(unique_duplicates),
                                key=f"dup_status_{group}"
                            )

                    # st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                    st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)

                    # 🟢 Determine Number of Columns
                    num_categories = len(categories)
                    num_columns = 1 if num_categories > 0 else num_categories
                    cols = st.columns(num_columns)

                    # 🟢 Apply Filters to Each Category
                    int_countcategories = 1
                    for idx, (category, df_combined) in enumerate(categories.items()):
                        if not df_combined.empty:
                            # 🟢 Apply DATE Filter
                            if "TRANSACTION DATE" in df_combined.columns:
                                date_to_with_time = pd.Timestamp(date_to) + pd.Timedelta(hours=23, minutes=59, seconds=59)
                                df_combined = df_combined[
                                    (df_combined["TRANSACTION DATE"] >= pd.Timestamp(date_from)) & 
                                    (df_combined["TRANSACTION DATE"] <= pd.Timestamp(date_to_with_time))
                                ]

                            # 🟢 Apply DUPLICATE STATUS Filter
                            if "Duplicate Status" in df_combined.columns:
                                df_combined = df_combined[df_combined["Duplicate Status"].isin(selected_duplicates)]

                            numeric_columns = df_combined.select_dtypes(include="number").columns.tolist()
                            default_amount_fields = [col for col in numeric_columns if ("AMOUNT" in col.upper() or "VAT" in col.upper())][:2]  

                            with cols[idx % num_columns]:  
                                str_Category_title=f" 🎯 {int_countgroups}-{int_countcategories}. {category} (Records: {len(df_combined)})"
                                st.markdown(f"""
                                    <h5 style='text-align: center; font-weight: bold; font-family: Cambria; font-size: 20px; padding: 3px; background-color: rgb(220,240,210);color:rgb(0,0,100);
                                    border-radius: 5px; position: sticky;'>{str_Category_title}</h1>
                                """, unsafe_allow_html=True)

                                # Continous horizontal blue line to underline the category title
                                st.markdown("""<div style="border-top: 1px solid blue; margin-top: 5px; margin-bottom: 5px;"></div>""", unsafe_allow_html=True,)
                                col_01,col_02 = st.columns([3,2])
                                with col_01:
                                    selected_fields = st.multiselect(
                                        f"Select columns to display:",
                                        numeric_columns,
                                        default=default_amount_fields,
                                        key=f"selected_fields_{group}_{category}"
                                    )

                                with col_02:
                                    available_aggs = ["sum", "min", "mean", "max", "count"]
                                    selected_aggs = st.multiselect(
                                        f"Select Summary functions:",
                                        available_aggs,
                                        default=["sum"],
                                        key=f"agg_funcs_{group}_{category}"
                                    )

                                # Dashed horizontal line to separate multiselect with table
                                st.markdown("""<div style="border-top: 1px dashed #ccc; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                                if selected_fields and selected_aggs:
                                    df_aggregated = df_combined[selected_fields].agg(selected_aggs)

                                    # st.markdown(df_aggregated.style.format(cls_Comparison.format_numbers).to_html(), unsafe_allow_html=True)
                                    obj_table = f"{df_aggregated.style.format(cls_Comparison.format_numbers).to_html()}"
                                    st.markdown(f"""
                                        <div style='text-align: center; padding: 3px; background-color: rgb(242, 242, 242);color:rgb(0,0,250);
                                        border-radius: 5px; display: flex; justify-content: center;'>{obj_table}</div>
                                    """, unsafe_allow_html=True)
                                    

                                # col_01,col_02 = st.columns([2,8])
                                # with col_02:
                                #     st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                                st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                                st.markdown("##### 📊 Pivot Table")

                                col_01,col_02 = st.columns([3,7])
                                with col_01:
                                    pivot_columns = st.multiselect(f"Choose Pivot Columns:", 
                                        options=df_combined.columns.tolist(), default=["YEAR", "YEAR-MONTH"],
                                        key=f"pivot_cols_{group}_{category}"
                                        )

                                with col_02:
                                    pivot_value_options = [(col, agg) for col in selected_fields for agg in selected_aggs]
                                    pivot_value_selections = st.multiselect(f"Choose Values and (summary function):",
                                        options=pivot_value_options,default=pivot_value_options,
                                        format_func=lambda x: f"{x[0]} ({x[1]})", key=f"pivot_vals_{group}_{category}",
                                        )
                                # Dashed horizontal line to separate multiselect with table
                                st.markdown("""<div style="border-top: 1px dashed #ccc; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                                if pivot_columns and pivot_value_selections:
                                    agg_dict = {col: agg for col, agg in pivot_value_selections}
                                    pivot_df = df_combined.pivot_table(index=pivot_columns, values=list(agg_dict.keys()), aggfunc=agg_dict, fill_value=0)
                                else:
                                    pivot_df = df_combined.pivot_table(index=["YEAR", "YEAR-MONTH"], values=default_amount_fields, aggfunc="sum", fill_value=0)
                                pivot_df_display = pivot_df.map(cls_Comparison.format_numbers)
                                gb = GridOptionsBuilder.from_dataframe(pivot_df.reset_index())
                                # Enable pivot mode
                                #gb.configure_grid_options(pivotMode=True)
                                gb.configure_default_column(min_column_width=20,groupable=True, enableRowGroup=True,)# aggFunc='sum')
                                gb.configure_pagination()
                                grid_options = gb.build()

                                height = min(850, 40 + len(pivot_df) * 50)
                                AgGrid(pivot_df_display.reset_index(), gridOptions=grid_options, height=height, fit_columns_on_grid_load=True,key=f"Pivotdisplay_{group}_{category}")
                                excel_data = cls_Comparison.generate_excel_download(pivot_df,str_summary_sheetname='Summary',df_datadetails=df_combined,str_details_sheetname=category)
                                st.download_button("📥 Download Pivot Table", data=excel_data, file_name=f"pivot_table {group}-{category}__V{datetime.now().strftime('%Y-%m-%d %H%M%S')}.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",key=f"Pivottable_{group}_{category}")
                                
                                st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                                st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                                
                            int_countcategories += 1
                    
                    # Part to be properly managed (perhaps better with an ad-hoc function to get the differences)
                    '''
                    df_EbmBo = categories['VAT ANNEXURE SALES V21']
                    df_Etax = categories['Etax_VATSALES']
                    df_missing_in_Etax = df_EbmBo[~df_EbmBo['RECEIPT NUMBER'].isin(df_Etax['Invoice Number'])]
                    df_missing_in_EbmBo = df_Etax[~df_Etax['Invoice Number'].isin(df_EbmBo['RECEIPT NUMBER']) &  # Keep rows not in RECEIPT NUMBER
                                ~df_Etax['Total Amount of Sales'].isin([None, 0, ""]) &  # Exclude rows with invalid sales amounts
                                ~df_Etax['Invoice Number'].isin([None, 0, ""]) &  # Exclude rows with invalid invoice numbers
                                ~df_Etax['TRANSACTION DATE'].isin([None, 0, ""])  # Exclude rows with invalid transaction dates
                            ]


                    chkbx_EbmBo_vs_Etax = st.checkbox("EBM BO  VS ETAX: invoices missing in Etax")
                    if chkbx_EbmBo_vs_Etax:
                        st.dataframe(df_missing_in_Etax,width=1500,height=500,)
                        st.markdown("""<div style="border-top: 1px solid red; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                    chkbx_Etax_vs_EbmBo = st.checkbox("ETAX BO VS EBM")
                    if chkbx_Etax_vs_EbmBo:
                        st.dataframe(df_missing_in_EbmBo,width=1500,height=500,)
                        st.markdown("""<div style="border-top: 1px solid red; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                    '''
                int_countgroups += 1
                st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
                st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
