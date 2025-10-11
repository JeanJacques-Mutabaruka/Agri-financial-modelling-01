"""
Assumptions Component
Handles financial assumptions and parameters
"""

import streamlit as st
from datetime import date


class cls_Assumptions:
    """Assumptions Component"""
    
    @staticmethod
    def fn_render_general_assumptions():
        """Render general project assumptions"""
        st.subheader("General Assumptions")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            project_name = st.text_input(
                "Project Name",
                value="Vegetable Farm Project",
                key='project_name'
            )
        
        with col2:
            start_date = st.date_input(
                "Start Date",
                value=date.today(),
                key='start_date'
            )
        
        with col3:
            forecast_years = st.selectbox(
                "Forecast Period (Years)",
                [7, 8, 9, 10],
                index=3,
                key='forecast_years'
            )
        
        return project_name, start_date, forecast_years
    
    @staticmethod
    def fn_render_financial_parameters():
        """Render financial parameters"""
        st.subheader("Financial Parameters")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            tax_rate = st.number_input(
                "Tax Rate (%)",
                value=30.0,
                step=0.1,
                key='tax_rate'
            )
        
        with col2:
            wc_receivables = st.number_input(
                "Receivables (days)",
                value=30,
                step=1,
                key='wc_receivables'
            )
        
        with col3:
            wc_payables = st.number_input(
                "Payables (days)",
                value=45,
                step=1,
                key='wc_payables'
            )
        
        return tax_rate, wc_receivables, wc_payables
    
    @staticmethod
    def fn_render_debt_parameters():
        """Render debt parameters"""
        st.subheader("Debt Parameters")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            interest_rate = st.number_input(
                "Interest Rate (%)",
                value=8.0,
                step=0.1,
                key='interest_rate'
            )
        
        with col2:
            loan_term = st.number_input(
                "Loan Term (Years)",
                value=5,
                step=1,
                key='loan_term'
            )
        
        with col3:
            grace_period = st.number_input(
                "Grace Period (Years)",
                value=1,
                step=1,
                key='grace_period'
            )
        
        return interest_rate, loan_term, grace_period
    
    @staticmethod
    def fn_render_equity_investment():
        """Render equity investment section"""
        st.subheader("Equity Investment")
        
        initial_equity = st.number_input(
            "Initial Equity Investment ($)",
            value=100000,
            step=1000,
            key='initial_equity'
        )
        
        return initial_equity
    
    @staticmethod
    def fn_save_assumptions(
        project_name, forecast_years, tax_rate,
        wc_receivables, wc_payables, interest_rate,
        loan_term, grace_period, initial_equity
    ):
        """Save all assumptions to session state"""
        st.session_state.agri_assumptions = {
            'project_name': project_name,
            'forecast_years': forecast_years,
            'tax_rate': tax_rate / 100,
            'wc_receivables': wc_receivables,
            'wc_payables': wc_payables,
            'interest_rate': interest_rate / 100,
            'loan_term': loan_term,
            'grace_period': grace_period,
            'initial_equity': initial_equity
        }
    
    @staticmethod
    def fn_render():
        """Main render function for Assumptions tab"""
        st.header("General Assumptions")
        
        # Render all sections
        project_name, start_date, forecast_years = cls_Assumptions.fn_render_general_assumptions()
        tax_rate, wc_receivables, wc_payables = cls_Assumptions.fn_render_financial_parameters()
        interest_rate, loan_term, grace_period = cls_Assumptions.fn_render_debt_parameters()
        initial_equity = cls_Assumptions.fn_render_equity_investment()
        
        # Auto-save to session state
        cls_Assumptions.fn_save_assumptions(
            project_name, forecast_years, tax_rate,
            wc_receivables, wc_payables, interest_rate,
            loan_term, grace_period, initial_equity
        )