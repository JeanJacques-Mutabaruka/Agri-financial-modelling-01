"""
Assets Component
Handles fixed assets and capital expenditure management
"""

import streamlit as st
import pandas as pd
from findap_streamlit.agri_financial_model.utils.data_handler import cls_DataHandler


class cls_Assets:
    """Assets Component"""
    
    @staticmethod
    def fn_render_add_asset_form():
        """Render form to add new asset"""
        st.subheader("Add Asset")
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            asset_name = st.text_input(
                "Asset Name",
                placeholder="e.g., Tractor 100HP",
                key='new_asset_name'
            )
        
        with col2:
            asset_qty = st.number_input(
                "Quantity",
                value=1,
                step=1,
                min_value=1,
                key='new_asset_qty'
            )
        
        with col3:
            asset_cost = st.number_input(
                "Unit Cost ($)",
                value=45000,
                step=1000,
                key='new_asset_cost'
            )
        
        with col4:
            asset_month = st.number_input(
                "Purchase Month",
                value=1,
                step=1,
                min_value=1,
                max_value=120,
                key='new_asset_month'
            )
        
        with col5:
            asset_life = st.number_input(
                "Useful Life (Years)",
                value=10,
                step=1,
                min_value=1,
                key='new_asset_life'
            )
        
        if st.button("➕ Add Asset", type="primary", key='add_asset_btn'):
            if asset_name:
                asset = {
                    'Name': asset_name,
                    'Quantity': asset_qty,
                    'Unit Cost': asset_cost,
                    'Total Cost': asset_qty * asset_cost,
                    'Purchase Month': asset_month,
                    'Useful Life': asset_life
                }
                st.session_state.agri_assets.append(asset)
                st.success(f"Added {asset_name}")
                st.rerun()
            else:
                st.error("Please enter asset name")
    
    @staticmethod
    def fn_render_asset_register():
        """Render asset register table"""
        st.subheader("Asset Register")
        
        if len(st.session_state.agri_assets) > 0:
            assets_df = pd.DataFrame(st.session_state.agri_assets)
            assets_df.insert(0, 'Row', range(len(assets_df)))
            st.dataframe(assets_df, use_container_width=True)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                row_to_delete_asset = st.number_input(
                    "Row to delete",
                    min_value=0,
                    max_value=len(st.session_state.agri_assets)-1,
                    value=0,
                    step=1,
                    key="delete_asset_row"
                )
                if st.button("🗑️ Delete Selected Row", key="delete_asset_btn"):
                    st.session_state.agri_assets.pop(row_to_delete_asset)
                    st.success(f"Deleted row {row_to_delete_asset}")
                    st.rerun()
            
            with col2:
                if st.button("🗑️ Clear All Assets", key='clear_assets_btn'):
                    st.session_state.agri_assets = []
                    st.success("All assets cleared")
                    st.rerun()
            
            with col3:
                excel_data = cls_DataHandler.fn_to_excel(assets_df, 'Assets')
                cls_DataHandler.fn_create_download_button(
                    label="📥 Download Assets (Excel)",
                    data=excel_data,
                    filename="assets.xlsx"
                )
        else:
            st.warning("No assets added yet.")
    
    @staticmethod
    def fn_render():
        """Main render function for Assets tab"""
        st.header("Fixed Assets & Capital Expenditure")
        
        # Add asset form
        cls_Assets.fn_render_add_asset_form()
        
        # Asset register
        cls_Assets.fn_render_asset_register()