"""
Dashboard Component
Enhanced dashboard with project identification, product management, and key aggregates
"""

import streamlit as st
import pandas as pd
from datetime import date, datetime
from findap_streamlit.agri_financial_model.utils.calculations import cls_Calculations
from findap_streamlit.agri_financial_model.models.constants import DEFAULT_CROP_DATABASE
import copy

class cls_Dashboard:
    """Dashboard Component"""
    
    @staticmethod
    def fn_format_numbers(value, int_nbdigits=2):
        """Format numbers with commas and parentheses for negatives, and round to specified digits"""
        if isinstance(value, (int, float)):
            value = round(value, int_nbdigits)
            return f"({abs(value):,.{int_nbdigits}f})" if value < 0 else f"{value:,.{int_nbdigits}f}"
        elif isinstance(value, (datetime, date, pd.Timestamp)):
            return value.strftime("%d-%b-%Y")
        return value
    
    @staticmethod
    def fn_render_project_identification():
        """Render Project Identification Section"""
        st.markdown("""
            <h3 style='background-color: #00B050; color: white; padding: 10px; border-radius: 5px; 
            font-family: Cambria; text-align: center;'>1. PROJECT IDENTIFICATION</h3>
        """, unsafe_allow_html=True)
            
        with st.expander(f"🎯 CLICK HERE TO SEE DETAILS.....") :
            col1, col2 = st.columns(2)
            
            with col1:
                farmer_name = st.text_input("Name of the farmer/Amazina", key='farmer_name')
                village = st.text_input("Village/Umudugudu", key='village')
                cell = st.text_input("Cell/Akagali", key='cell')
                sector = st.text_input("Sector/Umurenge", key='sector')
            
            with col2:
                district = st.text_input("District/Akarere", key='district')
                national_id = st.text_input("National ID", key='national_id')
                mfi_account = st.text_input("Customer M/FI Account Number", key='mfi_account')
                phone_number = st.text_input("Phone Number", key='phone_number')
            
            # Store in session state
            st.session_state.agri_project_info = {
                'farmer_name': farmer_name,
                'village': village,
                'cell': cell,
                'sector': sector,
                'district': district,
                'national_id': national_id,
                'mfi_account': mfi_account,
                'phone_number': phone_number
            }
        
    @staticmethod
    def fn_render_product_management():
        """Render Product/Crop Management Section"""
        st.markdown("""
            <h3 style='background-color: #FFA500; color: white; padding: 10px; border-radius: 5px; 
            font-family: Cambria; text-align: center;'>2. PRODUCTION PLANNING</h3>
        """, unsafe_allow_html=True)
        
        with st.expander(f"🎯 CLICK HERE TO SEE DETAILS.....") :
            # Add custom CSS for input fields
            st.markdown("""
                <style>
                    input {
                        text-align: center !important;
                        background-color: #E6F0E6 !important;
                        font-size: 18px !important;
                        color: rgb(0,0,250) !important;
                        border-radius: 5px !important;
                    }
                </style>
            """, unsafe_allow_html=True)
            
            col1, col2, col3, col4, = st.columns(4)
            
            with col1:
                product_name = st.selectbox("PRODUCT", list(DEFAULT_CROP_DATABASE.keys()), key='new_product_name')
            
            with col2:
                flt_farmsize = st.number_input("FARM SIZE (Land/Livestock)", min_value=0.1, step=0.1, key='new_product_farmsize')
            
            with col3:
                dte_Prod_startdate = st.date_input("Production START DATE", format='YYYY-MM-DD', key='new_product_startdate')
            
            with col4:
                int_prodduration = st.number_input("Production DURATION", min_value=0, step=1, key='new_product_prodduration')
            
        # def fn_render_scenarios():
            """Render Production and Pricing Scenarios"""            
            scenario_col1, scenario_col2 = st.columns(2)
            
            with scenario_col1:
                st.markdown("""
                    <h4 style='background-color: #2196F3; color: white; padding: 5px; border-radius: 5px; 
                    text-align: center;'>PRODUCTION SCENARIO</h4>
                """, unsafe_allow_html=True)
                
                col_yield, col_irrigation = st.columns(2)
                with col_yield:
                    yield_scenario = st.selectbox("YIELD SCENARIO",["LOW", "MID", "HIGH"],index=1,key='yield_scenario')
                
                with col_irrigation:
                    irrigation_scenario = st.selectbox("IRRIGATION SCENARIO", ["Not irrigated", "Irrigated"], key='irrigation_scenario')
            
            with scenario_col2:
                st.markdown("""
                    <h4 style='background-color: #9C27B0; color: white; padding: 5px; border-radius: 5px; 
                    text-align: center;'>SELLING PRICE & MECHANISATION</h4>
                """, unsafe_allow_html=True)
                
                col_price, col_mech = st.columns(2)
                with col_price:
                    price_scenario = st.selectbox( "SELLING PRICE SCENARIO", ["LOW Price", "MID Price", "HIGH Price"], index=1, key='price_scenario')
                
                with col_mech:
                    mechanisation_scenario = st.selectbox("MECHANISATION SCENARIO", ["NOT MECHANISED", "IOT MECHANISED", "FULLY MECHANISED"], key='mechanisation_scenario')
            
            # Store scenarios in session state
            st.session_state.agri_scenarios = {
                'yield': yield_scenario,
                'irrigation': irrigation_scenario,
                'price': price_scenario,
                'mechanisation': mechanisation_scenario
            }
        
            # with col4:
            if st.button("➕ ADD PRODUCT", use_container_width=True, type="secondary"):
                if product_name and flt_farmsize > 0:
                    product = {
                        'Product': product_name,
                        'Farm SIZE': flt_farmsize,
                        'YIELD scenario': yield_scenario,
                        'IRRIGATION scenario': irrigation_scenario,
                        'PRICE scenario': price_scenario,
                        'MECHANISATION scenario': mechanisation_scenario,
                        'Production Start Date': dte_Prod_startdate,
                        'Production DURATION': int_prodduration,
                        'Added On': datetime.now()
                    }
                    
                    if 'agri_products' not in st.session_state:
                        st.session_state.agri_products = []
                    
                    st.session_state.agri_products.append(product)
                    st.success(f"Product '{product_name}' added successfully!")
                    st.rerun()
    
        # Display products table
        if 'agri_products' in st.session_state and st.session_state.agri_products:
            st.markdown("#### Production Mix")
            tbl_agri_products = st.data_editor(st.session_state.agri_products, use_container_width=True, num_rows="dynamic", key='agri_products_editor')
            
            col1, col2, col3,  = st.columns([5,2,5,])
            
            with col1:
                if st.button("✅ Update Production Mix", key="update_agri_products_btn", type="secondary"):
                    st.session_state.agri_products = tbl_agri_products
                    cls_Dashboard.fn_render_financing_structure()
                    st.success("List updated from table edits")
                    st.rerun()

            with col2:
                row_to_delete_agri_products = st.number_input("Row to delete", min_value=0, max_value=len(st.session_state.agri_products)-1,
                    value=0, step=1, key="delete_agri_products_row", label_visibility="collapsed")
                with col3:
                    if st.button("🗑️ Delete Row", key='delete_agri_products_btn', type="primary"):
                        del st.session_state.agri_products[row_to_delete_agri_products]
                        st.success(f"Deleted row {row_to_delete_agri_products}")
                        st.rerun()

    @staticmethod
    def fn_render_financing_structure():
        """Render Financing Structure"""
        st.markdown("""
            <h3 style='background-color: #00B050; color: white; padding: 10px; border-radius: 5px; 
            font-family: Cambria; text-align: center;'>3. FINANCING STRUCTURE</h3>
        """, unsafe_allow_html=True)

        with st.expander(f"🎯 CLICK HERE FOR FINANCING DETAILS.....") :
            # Add custom CSS for input fields
            st.markdown("""
                <style>
                    input {
                        text-align: center !important;
                        background-color: #E6F0E6 !important;
                        font-size: 18px !important;
                        color: rgb(0,0,250) !important;
                        border-radius: 5px !important;
                    }
                </style>
            """, unsafe_allow_html=True)

            int_max_year=1
            if 'agri_products' in st.session_state and st.session_state.agri_products:
                int_max_year = max([
                    product['Production Start Date'].year + product['Production DURATION']
                    for product in st.session_state.agri_products
                    if isinstance(product.get('Production Start Date'), (datetime, date)) and isinstance(product.get('Production DURATION'), int)
                ])
            # Parameters
            int_base_year = datetime.today().year
            int_max_period = int_max_year - int_base_year + 1

            if "tbl_financing_inputs" in st.session_state:
                del st.session_state["tbl_financing_inputs"]

            # Initialize editable input table
            if "tbl_financing_inputs" not in st.session_state:
                lst_data_rows = []
                for int_k in range(int_max_period):
                    str_year_label = f"YEAR {int_base_year + int_k}"
                    flt_equity_contribution = 0.0
                    flt_grants = 0.0
                    flt_other_financing = 0.0

                    lst_data_rows.append([
                        str_year_label,
                        flt_equity_contribution,
                        flt_grants,
                        flt_other_financing
                    ])

                st.session_state.tbl_financing_inputs = pd.DataFrame(lst_data_rows, columns=[
                    "PERIOD",
                    "OTHER FINANCING REQUIRED",
                    "EQUITY CONTRIBUTION",
                    "GRANTS",
                ])

            if "tbl_financing_inputs" not in st.session_state:
                lst_data_rows = []
                for int_k in range(int_max_period):
                    str_year_label = f"YEAR {int_base_year + int_k}"
                    flt_equity_contribution = 0.0
                    flt_grants = 0.0
                    flt_other_financing = 0.0

                    lst_data_rows.append([
                        str_year_label,
                        flt_equity_contribution,
                        flt_grants,
                        flt_other_financing
                    ])

                st.session_state.tbl_financing_inputs = pd.DataFrame(lst_data_rows, columns=[
                    "PERIOD",
                    "OTHER FINANCING REQUIRED",
                    "EQUITY CONTRIBUTION",
                    "GRANTS",
                ])

            # Editable input table
            st.markdown("""
                <h5>
                    <span style='background-color: #ECF9E7; color:black ; padding: 10px; border-radius: 5px; 
                        font-family: Cambria; text-align: left;'>✏️ Financing Inputs:
                    </span>
                    <span style='background-color: #ECF9E7; color:blue ; padding: 10px; border-radius: 5px; 
                        font-family: Cambria; text-align: center;'> Update figures for financing where necessary
                    </span>
                </h5>
            """, unsafe_allow_html=True)
            df_edited_inputs = st.data_editor(
                st.session_state.tbl_financing_inputs,
                use_container_width=True,
                num_rows="dynamic",
                key="financing_inputs_editor"
            )

            # Recalculate derived columns
            lst_summary_rows = []
            for int_i, row in df_edited_inputs.iterrows():
                str_period = row["PERIOD"]
                flt_otherfinancing = row["OTHER FINANCING REQUIRED"]
                flt_equity = row["EQUITY CONTRIBUTION"]
                flt_grants = row["GRANTS"]

                flt_base_financing = 100000 + int_i * 20000
                flt_total_required = flt_base_financing
                flt_amount_to_borrow = flt_total_required + flt_otherfinancing - flt_equity - flt_grants

                lst_summary_rows.append([
                    str_period,
                    flt_total_required,
                    flt_otherfinancing,
                    flt_equity,
                    flt_grants,
                    flt_amount_to_borrow,
                ])

            # Final summary table
            df_financing_summary = pd.DataFrame(lst_summary_rows, columns=[
                "PERIOD",
                "TOTAL FINANCING REQUIRED",
                "OTHER FINANCING REQUIRED",
                "EQUITY CONTRIBUTION",
                "GRANTS",
                "AMOUNT TO BORROW",
            ])

        # Calculate totals for numeric columns
        lst_totals = [
            "TOTAL",  # Label for PERIOD column
            df_financing_summary["TOTAL FINANCING REQUIRED"].sum(),
            df_financing_summary["OTHER FINANCING REQUIRED"].sum(),
            df_financing_summary["EQUITY CONTRIBUTION"].sum(),
            df_financing_summary["GRANTS"].sum(),
            df_financing_summary["AMOUNT TO BORROW"].sum(),
        ]

        # Append total row
        df_financing_summary_with_total = pd.concat([
            df_financing_summary, pd.DataFrame([lst_totals], columns=df_financing_summary.columns) ], ignore_index=True)

        # Display summary
        def fn_highlight_total(row):
            if row.name == len(df_financing_summary_with_total) - 1:
                return ['font-weight: bold; color: rgb(0,0,255); font-size: 25px;' for _ in row]
            return ['' for _ in row]

        # Apply formatting and highlighting
        styled_df = (
            df_financing_summary_with_total.style.hide(axis='index')
            .format(lambda x: cls_Dashboard.fn_format_numbers(x, int_nbdigits=0))
            .apply(fn_highlight_total, axis=1)
        )

        # Display with custom container
        st.markdown(f"""
            <div style='display: flex; justify-content: center;'>
                <div style='text-align: center; padding: 15px; background-color: rgb(250, 250, 250); font-size:15px;
                color:rgb(0,0,100); border-radius: 15px;'>{styled_df.to_html()}</div>
            </div>
        """, unsafe_allow_html=True)

        # Save updated inputs and summary
        if st.button("✅ Save Financing Plan", type="secondary",use_container_width=False, ):
            st.session_state.tbl_financing_inputs = df_edited_inputs
            st.session_state.tbl_financing_summary = df_financing_summary
            st.rerun()

    @staticmethod
    def fn_render_key_aggregates():
        """Render Key Financial Aggregates Table"""
        if 'agri_results' not in st.session_state or not st.session_state.agri_results:
            return
        
        st.markdown("""
            <h3 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; 
            padding: 10px; border-radius: 5px; font-family: Cambria; text-align: center;'>
            KEY FINANCIAL AGGREGATES - MONTHLY BREAKDOWN</h3>
        """, unsafe_allow_html=True)
        
        # Year selector
        year_to_display = st.selectbox(
            "Select Year to Display",
            range(1, st.session_state.agri_assumptions.get('forecast_years', 10) + 1),
            key='aggregates_year'
        )
        
        results = st.session_state.agri_results
        
        # Create monthly breakdown
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        
        # Calculate monthly values (simplified - in reality, use monthly arrays from results)
        monthly_revenue = results.get('monthly_revenue', [0]*12)[:12] if 'monthly_revenue' in results else [results['revenue']/12]*12
        monthly_cogs = results.get('monthly_cogs', [0]*12)[:12] if 'monthly_cogs' in results else [results['cogs']/12]*12
        
        aggregates_data = {
            'Item': [
                'Revenue',
                'Cost of Goods Sold',
                'Operating Expenses',
                'Net Income',
                'Cash Balance',
                'Equity',
                'Debt',
                'Current Liabilities'
            ]
        }
        
        # Add monthly columns
        for i, month in enumerate(months):
            aggregates_data[month] = [
                monthly_revenue[i],
                monthly_cogs[i],
                results['opex']/12,
                results['net_income']/12,
                results['cash']/12,
                results['equity'],
                results['debt'],
                results['ap']
            ]
        
        df_aggregates = pd.DataFrame(aggregates_data)
        
        tbl_aggregates = f"{df_aggregates.style.hide(axis='index').format(cls_Dashboard.fn_format_numbers).to_html()}"
        st.markdown(f"""
            <div style='text-align: center; padding: 5px; background-color: rgb(242, 242, 242);
            color:rgb(0,0,250); border-radius: 5px; overflow-x: auto;'>{tbl_aggregates}</div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def fn_render_action_buttons():
        """Render action buttons"""
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button(
                "🔄 CALCULATE MODEL",
                type="primary",
                use_container_width=True,
                key='dashboard_calculate'
            ):
                if len(st.session_state.agri_crops) == 0:
                    st.error("Please add at least one crop in Crop Selection tab!")
                else:
                    st.session_state.agri_results = cls_Calculations.fn_calculate_financials()
                    st.success("Model calculated successfully!")
                    st.rerun()
        
        with col2:
            if st.button(
                "📥 EXPORT DATA",
                use_container_width=True,
                key='dashboard_export'
            ):
                if len(st.session_state.agri_crops) > 0:
                    df = pd.DataFrame(st.session_state.agri_crops)
                    csv = df.to_csv(index=False)
                    st.download_button(
                        "Download CSV",
                        csv,
                        "crops.csv",
                        "text/csv"
                    )
        
        with col3:
            if st.button(
                "🔄 RESET ALL",
                use_container_width=True,
                key='dashboard_reset'
            ):
                st.session_state.agri_crops = []
                st.session_state.agri_assets = []
                if 'agri_products' in st.session_state:
                    st.session_state.agri_products = []
                if 'agri_results' in st.session_state:
                    del st.session_state.agri_results
                st.success("Model reset!")
                st.rerun()
    
    @staticmethod
    def fn_render():
        """Main render function for Dashboard tab"""
        
        # Project Identification
        cls_Dashboard.fn_render_project_identification()
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        # Product Management
        cls_Dashboard.fn_render_product_management()
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        # Financing Structure
        cls_Dashboard.fn_render_financing_structure()
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        # Key Aggregates (only if model is calculated)
        cls_Dashboard.fn_render_key_aggregates()
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        # Action Buttons
        cls_Dashboard.fn_render_action_buttons()