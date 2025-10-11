"""
Operating Expenses Component
Handles OPEX data management and calculations
"""

import streamlit as st
import pandas as pd
from datetime import date, datetime
from findap_streamlit.agri_financial_model.utils.data_handler import cls_DataHandler
from findap_streamlit.agri_financial_model.models.constants import (
    OPEX_GROUPS, OPEX_CATEGORIES, DEFAULT_OPEX_COLUMNS, MONTHS,
    DEFAULT_INPUT_PRICES, DEFAULT_OUTPUT_PRICES
)


class cls_OperatingExpenses:
    """Operating Expenses Component"""
    
    @staticmethod
    def fn_format_numbers(value):
        """Format numbers with commas and parentheses for negatives"""
        if isinstance(value, (int, float)):
            return f"({abs(value):,.0f})" if value < 0 else f"{value:,.0f}"
        elif isinstance(value, (datetime, date, pd.Timestamp)):
            return value.strftime("%d-%b-%Y")
        return value

    @staticmethod
    def fn_initialize_opex_data():
        """Initialize OPEX data if not exists"""
        if st.session_state.agri_opex_data is None:
            st.session_state.agri_opex_data = pd.DataFrame(columns=DEFAULT_OPEX_COLUMNS)
    
    @staticmethod
    def fn_render_opex_management():
        """Render OPEX data management section"""
        st.subheader("📁 OPEX Data Management")
        col1, col2 = st.columns(2)
        
        is_valid=False
        with col1:
            if not st.session_state.agri_opex_data.empty:
                excel_data = cls_DataHandler.fn_to_excel(st.session_state.agri_opex_data, 'OPEX Data')
                cls_DataHandler.fn_create_download_button(label="📥 Download OPEX Data (Excel)", data=excel_data, filename="opex_data.xlsx" )
        
        with col2:
            uploaded_opex = st.file_uploader("📤 Upload OPEX Data", type=['xlsx', 'xls', 'xlsb', 'xlsm', 'csv'], key='obj_file_opex_upload' )
            
            if uploaded_opex is not None:
                df_uploaded, error = cls_DataHandler.fn_read_uploaded_file(uploaded_opex)
                
                if error:
                    st.error(error)
                else:
                    is_valid, message = cls_DataHandler.fn_validate_opex_structure(df_uploaded)    
                    if is_valid:
                        st.success("✅ OPEX data loaded successfully!")
                    else:
                        st.error(f"❌ {message}")
    
        if is_valid:
            st.session_state.agri_opex_data = df_uploaded

    @staticmethod
    def fn_render_add_opex_entry():
        """Render form to add new OPEX entry"""
            # st.subheader("➕ Add New OPEX Entry")
            
        st.markdown("""
            <h3 style='background-color: #BE5014; color: white; padding: 10px; border-radius: 5px; 
            font-family: Cambria; text-align: left;'>Add New OPEX Entry</h3>
        """, unsafe_allow_html=True)
        
        with st.expander(f"🎯 CLICK HERE TO SEE DETAILS.....") :

            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                opex_group = st.selectbox("GROUP", OPEX_GROUPS, key='new_opex_group')
            
            with col2:
                opex_category = st.selectbox("OPEX CATEGORY", OPEX_CATEGORIES, key='new_opex_category')
            
            with col3:
                expense_desc = st.text_input("EXPENSE DESCRIPTION", key='new_opex_desc')
            
            with col4:
                unit = st.text_input("UNIT", value="unit", key='new_opex_unit')
            
            with col5:
                unit_cost = st.number_input("UNIT COST", value=0.0, step=0.01, key='new_opex_cost')
            
            st.markdown("""
                <h5 style='background-color: #E2E2E2; color: black; padding: 8px; border-radius: 5px; 
                font-family: Cambria; text-align: center;'>Monthly Quantities</h5>
            """, unsafe_allow_html=True)
            
            months_cols = st.columns(12)
            monthly_values = {}
            
            for idx, month in enumerate(MONTHS):
                with months_cols[idx]:
                    monthly_values[month] = st.number_input(month, value=0.0, step=0.1, key=f"opex_month_{month}")
            
            st.markdown("""
                <h5 style='background-color: #E2E2E2; color: black; padding: 8px; border-radius: 5px; 
                font-family: Cambria; text-align: center;'>Quantity Factors by Year</h5>
            """, unsafe_allow_html=True)
            year_cols = st.columns(5)
            year_factors = {}
            
            for idx, year in enumerate(range(1, 6)):
                with year_cols[idx]:
                    year_factors[f'QUANTITY FACTOR YEAR {year}'] = st.number_input(
                        f"Year {year}", value=1.0, step=0.1, key=f"opex_year_{year}" )
            
            if st.button("➕ Add OPEX Entry", type="primary", key='add_opex_btn'):
                new_row = {
                    'GROUP': opex_group,
                    'OPEX CATEGORY': opex_category,
                    'EXPENSE DESCRIPTION': expense_desc,
                    'UNIT': unit,
                    'UNIT COST': unit_cost,
                    **monthly_values,
                    **year_factors
                }
                st.session_state.agri_opex_data = pd.concat(
                    [st.session_state.agri_opex_data, pd.DataFrame([new_row])],
                    ignore_index=True
                )
                st.success("✅ OPEX entry added!")
                st.rerun()
        
    @staticmethod
    def fn_render_opex_table():
        """Render and edit OPEX data table"""
        st.subheader("📊 OPEX details")
        
        if not st.session_state.agri_opex_data.empty:
            edited_opex = st.data_editor(st.session_state.agri_opex_data, use_container_width=True, num_rows="dynamic", key='opex_editor', hide_index=False)
            
            col1, col2, col3,  = st.columns([5,2,3,])
            
            with col1:
                if st.button("💾 Save OPEX Changes", key='save_opex_btn'):
                    st.session_state.agri_opex_data = edited_opex
                    st.success("✅ OPEX data updated!")
                    st.rerun()
            
            with col2:
                if not st.session_state.agri_opex_data.empty:
                    row_to_delete_opex = st.number_input("Row to delete", min_value=0, max_value=len(st.session_state.agri_opex_data)-1,
                        value=0, step=1, key="delete_opex_row", label_visibility="collapsed")
                    with col3:
                        if st.button("🗑️ Delete Row", key='delete_opex_btn', type="primary"):
                            st.session_state.agri_opex_data = st.session_state.agri_opex_data.drop(row_to_delete_opex).reset_index(drop=True)
                            st.success(f"Deleted row {row_to_delete_opex}")
                            st.rerun()
        else:
            st.info("No OPEX data yet. Add entries above or upload a file.")
    
    @staticmethod
    def fn_render_opex_summary():
        """Render OPEX summary calculations"""
        if not st.session_state.agri_opex_data.empty:
            st.subheader("📈 TOTAL OPEX:")
            
            total_monthly = {}
            
            for month in MONTHS:
                if month in st.session_state.agri_opex_data.columns:
                    total_monthly[month] = (
                        st.session_state.agri_opex_data[month] *
                        st.session_state.agri_opex_data['UNIT COST']
                    ).sum()
            
            if total_monthly:
                summary_df = pd.DataFrame([total_monthly])
                summary_df['Total Yearly Opex'] = sum(total_monthly.values())                
                tbl_totalopex = f"{summary_df.style.hide(axis='index').format(cls_OperatingExpenses.fn_format_numbers).to_html()}"
                st.markdown(f"""
                    <div style='display: flex; justify-content: center;'>
                        <div style='text-align: center; padding: 3px; background-color: rgb(250, 250, 250);font-size:20px;
                        color:rgb(0,0,100); border-radius: 5px;'>{tbl_totalopex}</div>
                    </div>
                """, unsafe_allow_html=True)
                
                # Store for calculations
                st.session_state.agri_expenses = {
                    'indirect_monthly': sum(total_monthly.values()) / 12,
                    'prices': {**DEFAULT_INPUT_PRICES, **DEFAULT_OUTPUT_PRICES}
                }
    
    @staticmethod
    def fn_render():
        """Main render function for Operating Expenses tab"""
        st.header("Operating Expenses (OPEX)",divider="green")
        
        # Initialize
        cls_OperatingExpenses.fn_initialize_opex_data()
        
        # OPEX Management
        cls_OperatingExpenses.fn_render_opex_management()
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        
        # Add new entry
        cls_OperatingExpenses.fn_render_add_opex_entry()
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        
        # OPEX table
        cls_OperatingExpenses.fn_render_opex_table()
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)

        # Summary
        cls_OperatingExpenses.fn_render_opex_summary()