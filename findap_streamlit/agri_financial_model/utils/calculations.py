"""
Financial Calculations Module
Handles all financial calculations for the agricultural model
"""

import numpy as np
import streamlit as st


class cls_Calculations:
    """Financial calculations for the agricultural model"""
    
    @staticmethod
    def fn_calculate_financials():
        """
        Calculate complete financial projections
        
        Returns:
            Dictionary with all financial results
        """
        assumptions = st.session_state.get('agri_assumptions', {})
        expenses = st.session_state.get('agri_expenses', {})
        crops = st.session_state.agri_crops
        assets = st.session_state.agri_assets
        
        if not assumptions or not expenses:
            return {}
        
        forecast_months = assumptions.get('forecast_years', 10) * 12
        prices = expenses.get('prices', {})
        indirect_monthly = expenses.get('indirect_monthly', 0)
        
        # Initialize monthly arrays
        monthly_revenue = np.zeros(forecast_months)
        monthly_cogs = np.zeros(forecast_months)
        monthly_depreciation = np.zeros(forecast_months)
        
        # Calculate crop production and revenue
        for crop in crops:
            data = crop['data']
            cycle = data['cycle']
            start = crop['Start Month'] - 1
            area = crop['Area (ha)']
            total_yield = data['yield'] * area
            
            for month in range(start, forecast_months, cycle):
                harvest_month = month + cycle - 1
                
                if harvest_month < forecast_months:
                    sold_qty = total_yield * 0.8
                    crop_price = prices.get(crop['Crop'], 0)
                    monthly_revenue[harvest_month] += sold_qty * crop_price
                    
                    planting_cost = (
                        data['seeds'] * area * prices.get('seeds', 0) +
                        data['fertilizer'] * area * prices.get('fertilizer', 0) +
                        data['labor'] * area * prices.get('labor', 0) +
                        data['fuel'] * area * prices.get('fuel', 0)
                    )
                    monthly_cogs[month] += planting_cost
                    
                    logistics = (total_yield * data['storage']) + (sold_qty * data['transport'])
                    monthly_cogs[harvest_month] += logistics
        
        # Calculate depreciation
        for asset in assets:
            monthly_dep = asset['Total Cost'] / (asset['Useful Life'] * 12)
            start_month = asset['Purchase Month'] - 1
            end_month = min(start_month + asset['Useful Life'] * 12, forecast_months)
            monthly_depreciation[start_month:end_month] += monthly_dep
        
        # Year 1 totals
        year1_revenue = monthly_revenue[:12].sum()
        year1_cogs = monthly_cogs[:12].sum()
        year1_indirect = indirect_monthly * 12
        year1_depreciation = monthly_depreciation[:12].sum()
        
        gross_profit = year1_revenue - year1_cogs
        ebitda = gross_profit - year1_indirect
        ebit = ebitda - year1_depreciation
        
        # Calculate required debt
        total_capex = sum(a['Total Cost'] for a in assets)
        initial_equity = assumptions.get('initial_equity', 0)
        
        cash = initial_equity - total_capex
        for i in range(12):
            cash += monthly_revenue[i] - monthly_cogs[i] - indirect_monthly
        
        required_debt = max(0, -cash * 1.2) if cash < 0 else 0
        
        interest = required_debt * assumptions.get('interest_rate', 0)
        ebt = ebit - interest
        tax = max(0, ebt * assumptions.get('tax_rate', 0))
        net_income = ebt - tax
        
        ending_cash = initial_equity + required_debt - total_capex + year1_revenue - year1_cogs - year1_indirect - interest - tax
        
        # Balance sheet items
        ar = (year1_revenue / 12) * (assumptions.get('wc_receivables', 30) / 30)
        inventory = year1_revenue * 0.05
        fixed_assets = total_capex - year1_depreciation
        total_assets = ending_cash + ar + inventory + fixed_assets
        
        ap = (year1_cogs / 12) * (assumptions.get('wc_payables', 45) / 30)
        equity = initial_equity
        re = net_income
        total_le = ap + required_debt + equity + re
        
        return {
            'revenue': year1_revenue,
            'cogs': year1_cogs,
            'gross_profit': gross_profit,
            'opex': year1_indirect,
            'depreciation': year1_depreciation,
            'ebitda': ebitda,
            'ebit': ebit,
            'interest': interest,
            'tax': tax,
            'net_income': net_income,
            'cash': ending_cash,
            'ar': ar,
            'inventory': inventory,
            'fixed_assets': fixed_assets,
            'total_assets': total_assets,
            'ap': ap,
            'debt': required_debt,
            'equity': equity,
            're': re,
            'total_le': total_le,
            'monthly_revenue': monthly_revenue,
            'monthly_cogs': monthly_cogs,
            'monthly_depreciation': monthly_depreciation
        }
    
    