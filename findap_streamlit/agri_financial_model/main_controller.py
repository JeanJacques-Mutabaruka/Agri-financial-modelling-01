"""
Agricultural Financial Model - Main Controller
Entry point for the agricultural financial modeling module
"""

import streamlit as st
from findap_streamlit.agri_financial_model.components import (
    dashboard,
    assumptions,
    crop_selection,
    crop_direct_inputs,
    operating_expenses,
    assets,
    financial_statements,
    introduction
)

    
class cls_AgriFinancialModel:
    """Main controller class for Agricultural Financial Model"""
    
    @staticmethod
    def fn_initialize_session_state():
        """Initialize all session state variables"""
        if 'agri_crops' not in st.session_state:
            st.session_state.agri_crops = []
        if 'agri_directInputs_quantities' not in st.session_state:
            st.session_state.agri_directInputs_quantities = None
        if 'agri_directInputs_prices' not in st.session_state:
            st.session_state.agri_directInputs_prices = None
        if 'agri_assets' not in st.session_state:
            st.session_state.agri_assets = []
        if 'agri_crop_database' not in st.session_state:
            st.session_state.agri_crop_database = None
        if 'agri_opex_data' not in st.session_state:
            st.session_state.agri_opex_data = None
        if 'agri_assumptions' not in st.session_state:
            st.session_state.agri_assumptions = {}
        if 'agri_expenses' not in st.session_state:
            st.session_state.agri_expenses = {}
        if 'agri_results' not in st.session_state:
            st.session_state.agri_results = None
    
    @staticmethod
    def fn_apply_custom_css():
        """Apply custom CSS for colored tabs"""
        st.markdown("""
        <style>
            .stTabs [data-baseweb="tab-list"] button[data-testid="stTab"]:nth-child(1) {
                background-color: #4A90E2; border-radius: 15px; margin: 1px; padding: 20px;
                color: white;
            }
            .stTabs [data-baseweb="tab-list"] button[data-testid="stTab"]:nth-child(2) {
                background-color: #00B050; border-radius: 15px; margin: 1px; padding: 20px;
                color: white;
            }
            .stTabs [data-baseweb="tab-list"] button[data-testid="stTab"]:nth-child(3) {
                background-color: #0000FF; border-radius: 15px; margin: 1px; padding: 20px;
                color: white;
            }
            .stTabs [data-baseweb="tab-list"] button[data-testid="stTab"]:nth-child(4) {
                background-color: #FF9800; border-radius: 15px; margin: 1px; padding: 20px;
                color: white;
            }
            .stTabs [data-baseweb="tab-list"] button[data-testid="stTab"]:nth-child(5) {
                background-color: #BE5014; border-radius: 15px; margin: 1px; padding: 20px;
                color: white;
            }
            .stTabs [data-baseweb="tab-list"] button[data-testid="stTab"]:nth-child(6) {
                background-color: #F44336; border-radius: 15px; margin: 1px; padding: 20px;
                color: white;
            }
            .stTabs [data-baseweb="tab-list"] button[data-testid="stTab"]:nth-child(7) {
                background-color: #607D8B; border-radius: 15px; margin: 1px; padding: 20px;
                color: white;
            }
        </style>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def fn_render_main():
        """Main rendering function - Entry point from main.py"""
        
        # Initialize session state
        cls_AgriFinancialModel.fn_initialize_session_state()
        
        # Apply custom CSS
        cls_AgriFinancialModel.fn_apply_custom_css()

        # Title
        str_Pagetitle = "🌾 MULTI PRODUCTS AGRIBUSINESS FINANCIAL MODEL 🌾"
        str_Pagedescription = "Comprehensive financial planning for farming operations: crops, livestock, etc"
        st.markdown(f"""
                    <div style='text-align: center; font-family: Cambria; padding: 10px; background-color: rgb(220,240,210); 
                    color: rgb(0,0,105); border-radius: 15px; margin: 10px;'>
                        <p style='font-size: 30px; font-weight: bold; margin: 0;'>{str_Pagetitle}</p>
                        <p style='font-size: 15px; font-weight: bold; margin-top: 10px;'>{str_Pagedescription}</p>
                    </div>
        """, unsafe_allow_html=True)
            
        # Create tabs with Welcome tab first
        tab0, tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "🏠 Welcome",
            "📊 Dashboard",
            "🌱⚙️ Products Inputs",
            "⚙️ Assumptions",
            "💰 Operating Expenses",
            "🏭 Assets",
            "📈 Financial Statements",
        ])
        
        # Render each component in its respective tab
        with tab0:
            introduction.cls_Introduction.fn_render()
        
        with tab1:
            dashboard.cls_Dashboard.fn_render()

        with tab2:
            crop_direct_inputs.cls_CropdirectInputs.fn_render()
                
        with tab3:
            assumptions.cls_Assumptions.fn_render()
        
        with tab4:
            operating_expenses.cls_OperatingExpenses.fn_render()
        
        with tab5:
            assets.cls_Assets.fn_render()
        
        # with tab6:
        #     financial_statements.cls_FinancialStatements.fn_render()