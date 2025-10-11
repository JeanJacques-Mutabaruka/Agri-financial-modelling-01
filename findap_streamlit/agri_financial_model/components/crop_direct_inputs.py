# Crop Direct Inputs Component
# Handles direct inputs quantities and prices data management
# Separate tables for quantities and prices with monthly breakdown
# (Updated: uniqueness, sync between tables, single upload/download, 10 years factors, grouped summaries)
# """

import streamlit as st
import pandas as pd
from datetime import date, datetime
from itertools import product as cart_product

from findap_streamlit.agri_financial_model.utils.data_handler import cls_DataHandler
from findap_streamlit.agri_financial_model.models.constants import (
    DIRECTINPUTS_GROUPS, DIRECTINPUTS_CATEGORIES, MECHANISATION_SCENARIO, 
    IRRIGATION_SCENARIO, MONTHS, DEFAULT_CROP_DATABASE
)


class cls_CropdirectInputs:
    """Crop Direct Inputs Component - Manages quantities and prices separately"""

    # ---------- Format helper ----------
    @staticmethod
    def fn_format_numbers(value, int_nbdigits=2):
        """Format numbers with commas and parentheses for negatives"""
        if isinstance(value, (int, float)):
            value = round(value, int_nbdigits)
            return f"({abs(value):,.{int_nbdigits}f})" if value < 0 else f"{value:,.{int_nbdigits}f}"
        elif isinstance(value, (datetime, date, pd.Timestamp)):
            return value.strftime("%d-%b-%Y")
        return value

    @staticmethod
    def fn_make_clean_key(product, mechanisation, irrigation, input_desc):
        """Normalized Input Key (case-insensitive, whitespace-tolerant)."""
        return f"{str(product).strip().lower()}|{str(mechanisation).strip().lower()}|{str(irrigation).strip().lower()}|{str(input_desc).strip().lower()}"

    # ---------- Utilities ----------
    @staticmethod
    def fn_make_input_key(row):
        """Construct an Input Key to ensure uniqueness:
        Product | Mechanisation | Irrigation | Input Description
        """
        return f"{row['Product']}|{row['Mechanisation']}|{row['Irrigation']}|{row['Input Description']}"

    @staticmethod
    def fn_make_input_key_from_values(product, mechanisation, irrigation, input_desc):
        return f"{product}|{mechanisation}|{irrigation}|{input_desc}"

    # ---------- Initialization ----------
    @staticmethod
    def fn_initialize_directInputs_data():
        """Initialize Direct Inputs data structures if not exists"""
        # Quantities table
        if 'agri_directInputs_quantities' not in st.session_state or st.session_state.agri_directInputs_quantities is None:
            columns_quantities = ['Input Key', 'Product', 'Input Description', 'Group', 'Category', 
                                'Mechanisation', 'Irrigation', 'Unit'] + MONTHS
            st.session_state.agri_directInputs_quantities = pd.DataFrame(columns=columns_quantities)
        
        # Prices table
        if 'agri_directInputs_prices' not in st.session_state or st.session_state.agri_directInputs_prices is None:
            columns_prices = ['Input Key', 'Product', 'Input Description', 'Group', 'Category', 
                            'Mechanisation', 'Irrigation', 'Unit'] + MONTHS
            st.session_state.agri_directInputs_prices = pd.DataFrame(columns=columns_prices)
        
        # Quantity Factors table (NEW)
        if 'agri_directInputs_qty_factors' not in st.session_state or st.session_state.agri_directInputs_qty_factors is None:
            columns_qty_factors = ['Input Key', 'Product', 'Input Description', 'Group', 'Category', 
                                  'Mechanisation', 'Irrigation', 'Unit'] + \
                                  [f'QTY Factor Year {i:02d}' for i in range(1, 11)]
            st.session_state.agri_directInputs_qty_factors = pd.DataFrame(columns=columns_qty_factors)
        
        # Price Factors table (NEW)
        if 'agri_directInputs_price_factors' not in st.session_state or st.session_state.agri_directInputs_price_factors is None:
            columns_price_factors = ['Input Key', 'Product', 'Input Description', 'Group', 'Category', 
                                    'Mechanisation', 'Irrigation', 'Unit'] + \
                                    [f'Price Factor Year {i:02d}' for i in range(1, 11)]
            st.session_state.agri_directInputs_price_factors = pd.DataFrame(columns=columns_price_factors)

    # ---------- Data management UI ----------
    @staticmethod
    def fn_render_data_management():
        """Render data management section for upload/download"""
        st.markdown("""
            <h4 style='background-color: #607D8B; color: white; padding: 8px; border-radius: 5px; 
            text-align: center;'>📁 DIRECT INPUTS DATA MANAGEMENT</h4>
        """, unsafe_allow_html=True)

        col_upload, col_download = st.columns([2, 1])

        # Flag to track if data should be assigned
        should_assign = False
        uploaded_data = {}
        error_message = None

        # ---------- Upload (single combined file) ----------
        with col_upload:
            st.markdown("**Upload Complete File (Quantities + Prices + Factors)**")
            uploaded_file = st.file_uploader(
                "📤 Upload Direct Inputs (Excel with 4 sheets)",
                type=['xlsx', 'xls', 'xlsb', 'xlsm'],
                key='upload_directInputs_complete'
            )

            if uploaded_file is not None:
                try:
                    xls = pd.read_excel(uploaded_file, sheet_name=None)
                    sheets = {k.lower(): k for k in xls.keys()}
                    
                    df_qty = xls.get(sheets.get('quantities')) if 'quantities' in sheets else None
                    df_price = xls.get(sheets.get('prices')) if 'prices' in sheets else None
                    df_qty_factors = xls.get(sheets.get('quantity_factors')) if 'quantity_factors' in sheets else None
                    df_price_factors = xls.get(sheets.get('price_factors')) if 'price_factors' in sheets else None

                    # Process and prepare data without immediate assignment
                    if df_qty is not None:
                        if 'Input Key' not in df_qty.columns:
                            df_qty = df_qty.copy()
                            df_qty['Input Key'] = df_qty.apply(
                                lambda r: cls_CropdirectInputs.fn_make_clean_key(
                                    r['Product'], r['Mechanisation'], r['Irrigation'], r['Input Description']
                                ), axis=1
                            )
                        uploaded_data['quantities'] = df_qty.reset_index(drop=True)

                    if df_price is not None:
                        if 'Input Key' not in df_price.columns:
                            df_price = df_price.copy()
                            df_price['Input Key'] = df_price.apply(
                                lambda r: cls_CropdirectInputs.fn_make_clean_key(
                                    r['Product'], r['Mechanisation'], r['Irrigation'], r['Input Description']
                                ), axis=1
                            )
                        uploaded_data['prices'] = df_price.reset_index(drop=True)
                    
                    if df_qty_factors is not None:
                        if 'Input Key' not in df_qty_factors.columns:
                            df_qty_factors = df_qty_factors.copy()
                            df_qty_factors['Input Key'] = df_qty_factors.apply(
                                lambda r: cls_CropdirectInputs.fn_make_clean_key(
                                    r['Product'], r['Mechanisation'], r['Irrigation'], r['Input Description']
                                ), axis=1
                            )
                        uploaded_data['qty_factors'] = df_qty_factors.reset_index(drop=True)
                    
                    if df_price_factors is not None:
                        if 'Input Key' not in df_price_factors.columns:
                            df_price_factors = df_price_factors.copy()
                            df_price_factors['Input Key'] = df_price_factors.apply(
                                lambda r: cls_CropdirectInputs.fn_make_clean_key(
                                    r['Product'], r['Mechanisation'], r['Irrigation'], r['Input Description']
                                ), axis=1
                            )
                        uploaded_data['price_factors'] = df_price_factors.reset_index(drop=True)

                    # Set flag if at least one table was loaded
                    if uploaded_data:
                        should_assign = True
                        st.success("✅ Direct inputs data loaded successfully!")
                    else:
                        st.warning("⚠️ No valid sheets found. Expected: 'Quantities', 'Prices', 'Quantity_Factors', 'Price_Factors'")

                except Exception as e:
                    error_message = f"Error reading uploaded file: {e}"
                    st.error(error_message)

        # ---------- Download (single combined file) ----------
        with col_download:
            st.markdown("**Download Complete File:**")
            if (not st.session_state.agri_directInputs_quantities.empty and 
                not st.session_state.agri_directInputs_prices.empty):
                data_dict = {
                    'Quantities': st.session_state.agri_directInputs_quantities,
                    'Prices': st.session_state.agri_directInputs_prices,
                    'Quantity_Factors': st.session_state.agri_directInputs_qty_factors,
                    'Price_Factors': st.session_state.agri_directInputs_price_factors
                }
                excel_data_both = cls_DataHandler.fn_to_excel_multiple_sheets(data_dict)
                filename = datetime.now().strftime("direct_inputs_complete_%Y-%m-%d_%H%M.xlsx")
                cls_DataHandler.fn_create_download_button(
                    label=f"📥 {filename}",
                    data=excel_data_both,
                    filename=filename,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

        st.markdown("---")

        # ⭐ CRITICAL: Assign data OUTSIDE the upload block to avoid infinite rerun
        if should_assign and not error_message:
            if 'quantities' in uploaded_data:
                st.session_state.agri_directInputs_quantities = uploaded_data['quantities']
            if 'prices' in uploaded_data:
                st.session_state.agri_directInputs_prices = uploaded_data['prices']
            if 'qty_factors' in uploaded_data:
                st.session_state.agri_directInputs_qty_factors = uploaded_data['qty_factors']
            if 'price_factors' in uploaded_data:
                st.session_state.agri_directInputs_price_factors = uploaded_data['price_factors']

    # ---------- Add input form ----------
    @staticmethod
    def fn_render_add_input_form():
        """Render form to add new direct input (quantities and prices)"""
        st.markdown("""
            <h4 style='background-color: #FFA500; color: white; padding: 8px; border-radius: 5px; 
            text-align: center;'>➕ ADD NEW DIRECT INPUT</h4>
        """, unsafe_allow_html=True)

        with st.expander("🎯 CLICK HERE TO ADD NEW INPUT..."):

            lst_products = list(DEFAULT_CROP_DATABASE.keys())
            str_selected_product = st.selectbox("Choose a Product", lst_products + ["➕ Add new..."], index=None, placeholder="Choose a Product...")

            if str_selected_product == "➕ Add new...":
                str_custom_product = st.text_input("Enter new product name", key="custom_product_input")
                if str_custom_product:
                    product = str_custom_product
                else:
                    product = None
            else:
                product = str_selected_product

            # product = st.selectbox("Product", list(DEFAULT_CROP_DATABASE.keys()), 
            #                      key='new_input_product', index=None, placeholder="Choose a Product...")
            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                input_desc = st.text_input("Input Description", key='new_input_desc')
                unit = st.text_input("Unit (e.g., kg, liters, hours, etc.)", value="-", key='new_input_unit')

            with col2:
                group = st.selectbox("Input Group", DIRECTINPUTS_GROUPS, key='new_input_group')
                category = st.selectbox("Input Category", DIRECTINPUTS_CATEGORIES, key='new_input_category')

            with col3:
                mechanisation = st.selectbox("Mechanisation Scenario", MECHANISATION_SCENARIO, key='new_input_mech')
                irrigation = st.selectbox("Irrigation Scenario", IRRIGATION_SCENARIO, key='new_input_irrig')

            st.markdown("---")

            # Monthly Quantities
            st.markdown("""
                <h5 style='background-color: #E2E2E2; color: black; padding: 8px; border-radius: 5px; 
                text-align: center;'>📊 MONTHLY QUANTITIES</h5>
            """, unsafe_allow_html=True)

            months_cols = st.columns(12)
            monthly_quantities = {}
            for idx, month in enumerate(MONTHS):
                with months_cols[idx]:
                    monthly_quantities[month] = st.number_input(month, value=0.0, step=0.1, 
                                                                key=f"new_qty_{month}", format="%.2f")

            # Quantity Factors (10 years)
            st.markdown("""
                <h5 style='background-color: #B8CCE4; color: black; padding: 8px; border-radius: 5px; 
                text-align: center;'>📈 QUANTITY FACTORS BY YEAR (10 years)</h5>
            """, unsafe_allow_html=True)

            qty_factor_cols = st.columns(5)
            qty_factors = {}
            for idx in range(1, 6):
                with qty_factor_cols[idx-1]:
                    qty_factors[f'QTY Factor Year {idx:02d}'] = st.number_input(
                        f"Year {idx}", value=1.0, step=0.1, key=f"new_qty_factor_{idx}", format="%.2f"
                    )
            qty_factor_cols_2 = st.columns(5)
            for idx in range(6, 11):
                with qty_factor_cols_2[idx-6]:
                    qty_factors[f'QTY Factor Year {idx:02d}'] = st.number_input(
                        f"Year {idx}", value=1.0, step=0.1, key=f"new_qty_factor_{idx}", format="%.2f"
                    )

            #st.markdown("---")

            # Monthly Prices
            st.markdown("""
                <h5 style='background-color: #E2E2E2; color: black; padding: 8px; border-radius: 5px; 
                text-align: center;'>💰 MONTHLY UNIT PRICES</h5>
            """, unsafe_allow_html=True)

            months_cols_price = st.columns(12)
            monthly_prices = {}
            for idx, month in enumerate(MONTHS):
                with months_cols_price[idx]:
                    monthly_prices[month] = st.number_input(month, value=0.0, step=0.01, 
                                                           key=f"new_price_{month}", format="%.2f")

            # Price Factors (10 years)
            st.markdown("""
                <h5 style='background-color: #E2E2E2; color: black; padding: 8px; border-radius: 5px; 
                text-align: center;'>📈 PRICE FACTORS BY YEAR (10 years)</h5>
            """, unsafe_allow_html=True)

            price_factor_cols = st.columns(5)
            price_factors = {}
            for idx in range(1, 6):
                with price_factor_cols[idx-1]:
                    price_factors[f'Price Factor Year {idx:02d}'] = st.number_input(
                        f"Year {idx}", value=1.0, step=0.1, key=f"new_price_factor_{idx}", format="%.2f"
                    )
            price_factor_cols_2 = st.columns(5)
            for idx in range(6, 11):
                with price_factor_cols_2[idx-6]:
                    price_factors[f'Price Factor Year {idx:02d}'] = st.number_input(
                        f"Year {idx}", value=1.0, step=0.1, key=f"new_price_factor_{idx}", format="%.2f"
                    )

            # Add button
            if st.button("➕ Add Direct Input", type="primary", key='add_directinput_btn'):
                if not input_desc:
                    st.error("Please provide an Input Description")
                elif not product:
                    st.error("Please select a Product")
                else:
                    base_qty_row = {
                        'Product': product,
                        'Input Description': input_desc,
                        'Group': group,
                        'Category': category,
                        'Mechanisation': mechanisation,
                        'Irrigation': irrigation,
                        'Unit': unit,
                        **{m: monthly_quantities[m] for m in MONTHS}
                    }

                    base_price_row = {
                        'Product': product,
                        'Input Description': input_desc,
                        'Group': group,
                        'Category': category,
                        'Mechanisation': mechanisation,
                        'Irrigation': irrigation,
                        'Unit': unit,
                        **{m: monthly_prices[m] for m in MONTHS}
                    }
                    
                    base_qty_factor_row = {
                        'Product': product,
                        'Input Description': input_desc,
                        'Group': group,
                        'Category': category,
                        'Mechanisation': mechanisation,
                        'Irrigation': irrigation,
                        'Unit': unit,
                        **qty_factors
                    }
                    
                    base_price_factor_row = {
                        'Product': product,
                        'Input Description': input_desc,
                        'Group': group,
                        'Category': category,
                        'Mechanisation': mechanisation,
                        'Irrigation': irrigation,
                        'Unit': unit,
                        **price_factors
                    }

                    input_key_provided = cls_CropdirectInputs.fn_make_clean_key(
                        product, mechanisation, irrigation, input_desc
                    )

                    qty_df = st.session_state.agri_directInputs_quantities
                    price_df = st.session_state.agri_directInputs_prices

                    exists_in_qty = (not qty_df.empty) and (input_key_provided in list(qty_df.get('Input Key', [])))
                    exists_in_price = (not price_df.empty) and (input_key_provided in list(price_df.get('Input Key', [])))

                    if exists_in_qty or exists_in_price:
                        st.warning("This exact combination already exists. Please update the existing record.")
                    else:
                        to_add_qty = []
                        to_add_price = []
                        to_add_qty_factors = []
                        to_add_price_factors = []

                        for mech, irrig in cart_product(MECHANISATION_SCENARIO, IRRIGATION_SCENARIO):
                            input_key = cls_CropdirectInputs.fn_make_clean_key(product, mech, irrig, input_desc)

                            if mech == mechanisation and irrig == irrigation:
                                row_qty = dict(base_qty_row)
                                row_price = dict(base_price_row)
                                row_qty_factor = dict(base_qty_factor_row)
                                row_price_factor = dict(base_price_factor_row)
                            else:
                                zero_months_qty = {m: 0.0 for m in MONTHS}
                                zero_months_price = {m: 0.0 for m in MONTHS}
                                zero_qty_factors = {f'QTY Factor Year {i:02d}': 1.0 for i in range(1, 11)}
                                zero_price_factors = {f'Price Factor Year {i:02d}': 1.0 for i in range(1, 11)}
                                row_qty = {
                                    'Product': product,
                                    'Input Description': input_desc,
                                    'Group': group,
                                    'Category': category,
                                    'Mechanisation': mech,
                                    'Irrigation': irrig,
                                    'Unit': unit,
                                    **zero_months_qty
                                }
                                row_price = {
                                    'Product': product,
                                    'Input Description': input_desc,
                                    'Group': group,
                                    'Category': category,
                                    'Mechanisation': mech,
                                    'Irrigation': irrig,
                                    'Unit': unit,
                                    **zero_months_price
                                }
                                row_qty_factor = {
                                    'Product': product,
                                    'Input Description': input_desc,
                                    'Group': group,
                                    'Category': category,
                                    'Mechanisation': mech,
                                    'Irrigation': irrig,
                                    'Unit': unit,
                                    **zero_qty_factors
                                }
                                row_price_factor = {
                                    'Product': product,
                                    'Input Description': input_desc,
                                    'Group': group,
                                    'Category': category,
                                    'Mechanisation': mech,
                                    'Irrigation': irrig,
                                    'Unit': unit,
                                    **zero_price_factors
                                }

                            row_qty = {'Input Key': input_key, **row_qty}
                            row_price = {'Input Key': input_key, **row_price}
                            row_qty_factor = {'Input Key': input_key, **row_qty_factor}
                            row_price_factor = {'Input Key': input_key, **row_price_factor}

                            to_add_qty.append(row_qty)
                            to_add_price.append(row_price)
                            to_add_qty_factors.append(row_qty_factor)
                            to_add_price_factors.append(row_price_factor)

                        st.session_state.agri_directInputs_quantities = pd.concat([
                            st.session_state.agri_directInputs_quantities,
                            pd.DataFrame(to_add_qty)
                        ], ignore_index=True)

                        st.session_state.agri_directInputs_prices = pd.concat([
                            st.session_state.agri_directInputs_prices,
                            pd.DataFrame(to_add_price)
                        ], ignore_index=True)
                        
                        st.session_state.agri_directInputs_qty_factors = pd.concat([
                            st.session_state.agri_directInputs_qty_factors,
                            pd.DataFrame(to_add_qty_factors)
                        ], ignore_index=True)
                        
                        st.session_state.agri_directInputs_price_factors = pd.concat([
                            st.session_state.agri_directInputs_price_factors,
                            pd.DataFrame(to_add_price_factors)
                        ], ignore_index=True)

                        st.success(f"✅ Direct input '{input_desc}' for {product} added (all mech/irrig combos).")
                        st.rerun()

    # ---------- Quantities table ----------
    @staticmethod
    def fn_render_quantities_table():
        """Render and edit quantities table."""
        st.markdown("""
            <h4 style='background-color: #2196F3; color: white; padding: 8px; border-radius: 5px; 
            text-align: center;'>📊 DIRECT INPUTS - MONTHLY QUANTITIES</h4>
        """, unsafe_allow_html=True)

        if st.session_state.agri_directInputs_quantities.empty:
            st.info("No quantities data yet. Add entries above or upload a file.")
            return

        with st.expander("🔍 FILTERS & TABLE", expanded=True):
            # Filters
            st.markdown("#### 🔎 Filter Options")
            col_f1, col_f2, col_f3, col_f4 = st.columns(4)
            
            df_qty = st.session_state.agri_directInputs_quantities.copy()
            
            with col_f1:
                product_options = ['All'] + sorted(df_qty['Product'].unique().tolist())
                selected_product = st.selectbox('Product', product_options, key='filter_qty_product')
            
            with col_f2:
                mech_options = ['All'] + sorted(df_qty['Mechanisation'].unique().tolist())
                selected_mech = st.selectbox('Mechanisation', mech_options, key='filter_qty_mech')
            
            with col_f3:
                irrig_options = ['All'] + sorted(df_qty['Irrigation'].unique().tolist())
                selected_irrig = st.selectbox('Irrigation', irrig_options, key='filter_qty_irrig')
            
            with col_f4:
                input_options = ['All'] + sorted(df_qty['Input Description'].unique().tolist())
                selected_input = st.selectbox('Input Description', input_options, key='filter_qty_input')
            
            # Apply filters for DISPLAY only
            df_filtered = df_qty.copy()
            if selected_product != 'All':
                df_filtered = df_filtered[df_filtered['Product'] == selected_product]
            if selected_mech != 'All':
                df_filtered = df_filtered[df_filtered['Mechanisation'] == selected_mech]
            if selected_irrig != 'All':
                df_filtered = df_filtered[df_filtered['Irrigation'] == selected_irrig]
            if selected_input != 'All':
                df_filtered = df_filtered[df_filtered['Input Description'] == selected_input]
            
            st.markdown(f"**Showing {len(df_filtered)} of {len(df_qty)} rows**")
            
            # Columns that should NOT be editable
            disabled_cols = ['Product', 'Mechanisation', 'Irrigation']

            # Hide Input Key
            visible_cols = [c for c in df_filtered.columns if c != 'Input Key']

            # Editable table - display filtered data BUT keep Input Key for tracking
            df_filtered_with_key = df_filtered.copy()
            edited_quantities = st.data_editor(
                df_filtered_with_key[visible_cols],
                use_container_width=True,
                num_rows="dynamic",
                key='quantities_editor',
                hide_index=True,
                disabled=disabled_cols,
            )

            col1, col2 = st.columns([5, 2])

            with col1:
                if st.button("💾 Save Quantities Changes", key='save_quantities_btn', type="secondary"):
                    edited_data = edited_quantities.copy().reset_index(drop=True)
                    
                    # Get the FULL original dataset from session state
                    full_qty_df = st.session_state.agri_directInputs_quantities.copy()
                    price_df = st.session_state.agri_directInputs_prices.copy()

                    # Add Input Key to edited data using the original filtered dataframe's Input Keys
                    # This ensures we match the correct rows
                    edited_data['Input Key'] = df_filtered_with_key.reset_index(drop=True)['Input Key']

                    # Update only the edited rows in the full dataset
                    for _, edited_row in edited_data.iterrows():
                        input_key = edited_row['Input Key']
                        
                        # Find matching row in full dataset by Input Key
                        mask = full_qty_df['Input Key'] == input_key
                        
                        if mask.any():
                            # Update the matching row with edited values
                            idx = full_qty_df[mask].index[0]
                            for col in edited_data.columns:
                                if col in full_qty_df.columns:
                                    full_qty_df.at[idx, col] = edited_row[col]

                    # Ensure Input Key exists in price_df
                    if 'Input Key' not in price_df.columns:
                        price_df['Input Key'] = price_df.apply(
                            lambda r: cls_CropdirectInputs.fn_make_clean_key(
                                r['Product'], r['Mechanisation'], r['Irrigation'], r['Input Description']
                            ), axis=1
                        )

                    # Sync changes to Prices (only for edited rows)
                    for _, qrow in edited_data.iterrows():
                        mask = (
                            (price_df['Product'] == qrow['Product']) &
                            (price_df['Mechanisation'] == qrow['Mechanisation']) &
                            (price_df['Irrigation'] == qrow['Irrigation']) &
                            (price_df['Input Description'] == qrow['Input Description'])
                        )

                        if mask.any():
                            idxs = price_df[mask].index
                            price_df.loc[idxs, 'Group'] = qrow.get('Group', price_df.loc[idxs, 'Group'].iloc[0])
                            price_df.loc[idxs, 'Category'] = qrow.get('Category', price_df.loc[idxs, 'Category'].iloc[0])
                            price_df.loc[idxs, 'Unit'] = qrow.get('Unit', price_df.loc[idxs, 'Unit'].iloc[0])

                    # Save the updated FULL dataset back to session state
                    st.session_state.agri_directInputs_quantities = full_qty_df.reset_index(drop=True)
                    st.session_state.agri_directInputs_prices = price_df.reset_index(drop=True)

                    st.success(f"✅ Updated {len(edited_data)} rows. Total dataset: {len(full_qty_df)} rows preserved.")
                    st.rerun()

            with col2:
                st.markdown("🛑 Row deletion disabled – rows are managed automatically.")

    # ---------- Quantity Factors table ----------
    @staticmethod
    def fn_render_qty_factors_table():
        """Render and edit quantity factors table."""
        st.markdown("""
            <h4 style='background-color: #A5D7FF; color: white; padding: 8px; border-radius: 5px; 
            text-align: center;'>📈 QUANTITY FACTORS BY YEAR (10 years)</h4>
        """, unsafe_allow_html=True)

        if st.session_state.agri_directInputs_qty_factors.empty:
            st.info("No quantity factors data yet. Add entries above or upload a file.")
            return

        with st.expander("🔍 FILTERS & TABLE", expanded=True):
            # Filters
            st.markdown("#### 🔎 Filter Options")
            col_f1, col_f2, col_f3, col_f4 = st.columns(4)
            
            df_qf = st.session_state.agri_directInputs_qty_factors.copy()
            
            with col_f1:
                product_options = ['All'] + sorted(df_qf['Product'].unique().tolist())
                selected_product = st.selectbox('Product', product_options, key='filter_qf_product')
            
            with col_f2:
                mech_options = ['All'] + sorted(df_qf['Mechanisation'].unique().tolist())
                selected_mech = st.selectbox('Mechanisation', mech_options, key='filter_qf_mech')
            
            with col_f3:
                irrig_options = ['All'] + sorted(df_qf['Irrigation'].unique().tolist())
                selected_irrig = st.selectbox('Irrigation', irrig_options, key='filter_qf_irrig')
            
            with col_f4:
                input_options = ['All'] + sorted(df_qf['Input Description'].unique().tolist())
                selected_input = st.selectbox('Input Description', input_options, key='filter_qf_input')
            
            # Apply filters
            df_filtered = df_qf.copy()
            if selected_product != 'All':
                df_filtered = df_filtered[df_filtered['Product'] == selected_product]
            if selected_mech != 'All':
                df_filtered = df_filtered[df_filtered['Mechanisation'] == selected_mech]
            if selected_irrig != 'All':
                df_filtered = df_filtered[df_filtered['Irrigation'] == selected_irrig]
            if selected_input != 'All':
                df_filtered = df_filtered[df_filtered['Input Description'] == selected_input]
            
            st.markdown(f"**Showing {len(df_filtered)} of {len(df_qf)} rows**")

            disabled_cols = ['Product', 'Mechanisation', 'Irrigation', 'Input Description', 'Group', 'Category', 'Unit']
            visible_cols = [c for c in df_filtered.columns if c != 'Input Key']

            # Editable table - display filtered data BUT keep Input Key for tracking
            df_filtered_with_key = df_filtered.copy()
            edited_qty_factors = st.data_editor(
                df_filtered_with_key[visible_cols],
                use_container_width=True,
                num_rows="dynamic",
                key='qty_factors_editor',
                hide_index=True,
                disabled=disabled_cols,
            )

            col1, col2 = st.columns([5, 2])

            with col1:
                if st.button("💾 Save Quantity Factors Changes", key='save_qty_factors_btn', type="secondary"):
                    edited_data = edited_qty_factors.copy().reset_index(drop=True)
                    
                    # Get the FULL original dataset from session state
                    full_qty_factors_df = st.session_state.agri_directInputs_qty_factors.copy()

                    # Add Input Key from the original filtered dataframe
                    edited_data['Input Key'] = df_filtered_with_key.reset_index(drop=True)['Input Key']

                    # Update only the edited rows in the full dataset
                    for _, edited_row in edited_data.iterrows():
                        input_key = edited_row['Input Key']
                        
                        # Find matching row in full dataset by Input Key
                        mask = full_qty_factors_df['Input Key'] == input_key
                        
                        if mask.any():
                            # Update the matching row with edited values
                            idx = full_qty_factors_df[mask].index[0]
                            for col in edited_data.columns:
                                if col in full_qty_factors_df.columns:
                                    full_qty_factors_df.at[idx, col] = edited_row[col]

                    # Save the updated FULL dataset back to session state
                    st.session_state.agri_directInputs_qty_factors = full_qty_factors_df.reset_index(drop=True)
                    st.success(f"✅ Updated {len(edited_data)} rows. Total dataset: {len(full_qty_factors_df)} rows preserved.")
                    st.rerun()

            with col2:
                st.markdown("🛑 Row deletion disabled – rows are managed automatically.")

    # ---------- Price Factors table ----------
    @staticmethod
    def fn_render_price_factors_table():
        """Render and edit price factors table."""
        st.markdown("""
            <h4 style='background-color: #DCE6C8; color: white; padding: 8px; border-radius: 5px; 
            text-align: center;'>📈 PRICE FACTORS BY YEAR (10 years)</h4>
        """, unsafe_allow_html=True)

        if st.session_state.agri_directInputs_price_factors.empty:
            st.info("No price factors data yet. Add entries above or upload a file.")
            return

        with st.expander("🔍 FILTERS & TABLE", expanded=True):
            # Filters
            st.markdown("#### 🔎 Filter Options")
            col_f1, col_f2, col_f3, col_f4 = st.columns(4)
            
            df_pf = st.session_state.agri_directInputs_price_factors.copy()
            
            with col_f1:
                product_options = ['All'] + sorted(df_pf['Product'].unique().tolist())
                selected_product = st.selectbox('Product', product_options, key='filter_pf_product')
            
            with col_f2:
                mech_options = ['All'] + sorted(df_pf['Mechanisation'].unique().tolist())
                selected_mech = st.selectbox('Mechanisation', mech_options, key='filter_pf_mech')
            
            with col_f3:
                irrig_options = ['All'] + sorted(df_pf['Irrigation'].unique().tolist())
                selected_irrig = st.selectbox('Irrigation', irrig_options, key='filter_pf_irrig')
            
            with col_f4:
                input_options = ['All'] + sorted(df_pf['Input Description'].unique().tolist())
                selected_input = st.selectbox('Input Description', input_options, key='filter_pf_input')
            
            # Apply filters
            df_filtered = df_pf.copy()
            if selected_product != 'All':
                df_filtered = df_filtered[df_filtered['Product'] == selected_product]
            if selected_mech != 'All':
                df_filtered = df_filtered[df_filtered['Mechanisation'] == selected_mech]
            if selected_irrig != 'All':
                df_filtered = df_filtered[df_filtered['Irrigation'] == selected_irrig]
            if selected_input != 'All':
                df_filtered = df_filtered[df_filtered['Input Description'] == selected_input]
            
            st.markdown(f"**Showing {len(df_filtered)} of {len(df_pf)} rows**")

            disabled_cols = ['Product', 'Mechanisation', 'Irrigation', 'Input Description', 'Group', 'Category', 'Unit']
            visible_cols = [c for c in df_filtered.columns if c != 'Input Key']

            # Editable table - display filtered data BUT keep Input Key for tracking
            df_filtered_with_key = df_filtered.copy()
            edited_price_factors = st.data_editor(
                df_filtered_with_key[visible_cols],
                use_container_width=True,
                num_rows="dynamic",
                key='price_factors_editor',
                hide_index=True,
                disabled=disabled_cols,
            )

            col1, col2 = st.columns([5, 2])

            with col1:
                if st.button("💾 Save Price Factors Changes", key='save_price_factors_btn', type="secondary"):
                    edited_data = edited_price_factors.copy().reset_index(drop=True)
                    
                    # Get the FULL original dataset from session state
                    full_price_factors_df = st.session_state.agri_directInputs_price_factors.copy()

                    # Add Input Key from the original filtered dataframe
                    edited_data['Input Key'] = df_filtered_with_key.reset_index(drop=True)['Input Key']

                    # Update only the edited rows in the full dataset
                    for _, edited_row in edited_data.iterrows():
                        input_key = edited_row['Input Key']
                        
                        # Find matching row in full dataset by Input Key
                        mask = full_price_factors_df['Input Key'] == input_key
                        
                        if mask.any():
                            # Update the matching row with edited values
                            idx = full_price_factors_df[mask].index[0]
                            for col in edited_data.columns:
                                if col in full_price_factors_df.columns:
                                    full_price_factors_df.at[idx, col] = edited_row[col]

                    # Save the updated FULL dataset back to session state
                    st.session_state.agri_directInputs_price_factors = full_price_factors_df.reset_index(drop=True)
                    st.success(f"✅ Updated {len(edited_data)} rows. Total dataset: {len(full_price_factors_df)} rows preserved.")
                    st.rerun()

            with col2:
                st.markdown("🛑 Row deletion disabled – rows are managed automatically.")

    # ---------- Prices table ----------
    @staticmethod
    def fn_render_prices_table():
        """Render and edit prices table."""
        st.markdown("""
            <h4 style='background-color: #C4D79B; color: white; padding: 8px; border-radius: 5px; 
            text-align: center;'>💰 DIRECT INPUTS - MONTHLY UNIT PRICES</h4>
        """, unsafe_allow_html=True)

        if st.session_state.agri_directInputs_prices.empty:
            st.info("No prices data yet. Add entries above or upload a file.")
            return

        with st.expander("🔍 FILTERS & TABLE", expanded=True):
            # Filters
            st.markdown("#### 🔎 Filter Options")
            col_f1, col_f2, col_f3, col_f4 = st.columns(4)
            
            df_price = st.session_state.agri_directInputs_prices.copy()
            
            with col_f1:
                product_options = ['All'] + sorted(df_price['Product'].unique().tolist())
                selected_product = st.selectbox('Product', product_options, key='filter_price_product')
            
            with col_f2:
                mech_options = ['All'] + sorted(df_price['Mechanisation'].unique().tolist())
                selected_mech = st.selectbox('Mechanisation', mech_options, key='filter_price_mech')
            
            with col_f3:
                irrig_options = ['All'] + sorted(df_price['Irrigation'].unique().tolist())
                selected_irrig = st.selectbox('Irrigation', irrig_options, key='filter_price_irrig')
            
            with col_f4:
                input_options = ['All'] + sorted(df_price['Input Description'].unique().tolist())
                selected_input = st.selectbox('Input Description', input_options, key='filter_price_input')
            
            # Apply filters
            df_filtered = df_price.copy()
            if selected_product != 'All':
                df_filtered = df_filtered[df_filtered['Product'] == selected_product]
            if selected_mech != 'All':
                df_filtered = df_filtered[df_filtered['Mechanisation'] == selected_mech]
            if selected_irrig != 'All':
                df_filtered = df_filtered[df_filtered['Irrigation'] == selected_irrig]
            if selected_input != 'All':
                df_filtered = df_filtered[df_filtered['Input Description'] == selected_input]
            
            st.markdown(f"**Showing {len(df_filtered)} of {len(df_price)} rows**")

            disabled_cols = ['Product', 'Mechanisation', 'Irrigation', 'Input Description', 'Group', 'Category', 'Unit']
            visible_cols = [c for c in df_filtered.columns if c != 'Input Key']

            # Editable table - display filtered data BUT keep Input Key for tracking
            df_filtered_with_key = df_filtered.copy()
            edited_prices = st.data_editor(
                df_filtered_with_key[visible_cols],
                use_container_width=True,
                num_rows="dynamic",
                key='prices_editor',
                hide_index=True,
                disabled=disabled_cols,
            )

            col1, col2 = st.columns([5, 2])

            with col1:
                if st.button("💾 Save Prices Changes", key='save_prices_btn', type="secondary"):
                    edited_data = edited_prices.copy().reset_index(drop=True)
                    
                    # Get the FULL original dataset from session state
                    full_price_df = st.session_state.agri_directInputs_prices.copy()

                    # Add Input Key from the original filtered dataframe
                    edited_data['Input Key'] = df_filtered_with_key.reset_index(drop=True)['Input Key']

                    # Update only the edited rows in the full dataset
                    for _, edited_row in edited_data.iterrows():
                        input_key = edited_row['Input Key']
                        
                        # Find matching row in full dataset by Input Key
                        mask = full_price_df['Input Key'] == input_key
                        
                        if mask.any():
                            # Update the matching row with edited values
                            idx = full_price_df[mask].index[0]
                            for col in edited_data.columns:
                                if col in full_price_df.columns:
                                    full_price_df.at[idx, col] = edited_row[col]

                    # Save the updated FULL dataset back to session state
                    st.session_state.agri_directInputs_prices = full_price_df.reset_index(drop=True)
                    st.success(f"✅ Updated {len(edited_data)} rows. Total dataset: {len(full_price_df)} rows preserved.")
                    st.rerun()

            with col2:
                st.markdown("🛑 Row deletion disabled – rows are managed automatically.")

    # ---------- Summary render ----------
    @staticmethod
    def fn_render_summary():
        """Render summary of monthly costs with filters"""

        if (st.session_state.agri_directInputs_quantities.empty or 
            st.session_state.agri_directInputs_prices.empty or
            st.session_state.agri_directInputs_qty_factors.empty or
            st.session_state.agri_directInputs_price_factors.empty):
            st.info("Quantities, Prices, or Factors data missing to compute summary.")
            return

        st.markdown("""
            <h4 style='background-color: #00B050; color: white; padding: 8px; border-radius: 5px; 
            text-align: center;'>📈 COST SUMMARY</h4>
        """, unsafe_allow_html=True)

        qty_df = st.session_state.agri_directInputs_quantities.copy().reset_index(drop=True)
        price_df = st.session_state.agri_directInputs_prices.copy().reset_index(drop=True)
        qty_factors_df = st.session_state.agri_directInputs_qty_factors.copy().reset_index(drop=True)
        price_factors_df = st.session_state.agri_directInputs_price_factors.copy().reset_index(drop=True)

        # Ensure Input Key exists for all
        for df in [qty_df, price_df, qty_factors_df, price_factors_df]:
            if 'Input Key' not in df.columns:
                df['Input Key'] = df.apply(
                    lambda r: cls_CropdirectInputs.fn_make_clean_key(
                        r['Product'], r['Mechanisation'], r['Irrigation'], r['Input Description']
                    ), axis=1
                )

        # ---------- GROUPED SUMMARY (Year 1 only, all inputs aggregated) ----------
        st.markdown("### 📊 Total DIRECT COST per month (All Inputs Combined)")
        with st.expander("See total Direct costs"):
            # Create price lookup
            price_lookup = price_df.set_index('Input Key', drop=False)

            # Build summary rows for Year 1
            rows_year1 = []
            for _, qrow in qty_df.iterrows():
                ik = qrow['Input Key']
                prow = price_lookup.loc[ik] if ik in price_lookup.index else None
                row = {
                    'Product': qrow['Product'],
                    'Mechanisation': qrow['Mechanisation'],
                    'Irrigation': qrow['Irrigation'],
                    'Input Description': qrow['Input Description']
                }
                total_year_1 = 0.0
                for m in MONTHS:
                    qty = qrow.get(m, 0.0) if pd.notna(qrow.get(m, 0.0)) else 0.0
                    price = prow.get(m, 0.0) if (prow is not None and pd.notna(prow.get(m, 0.0))) else 0.0
                    cost = qty * price
                    row[m] = cost
                    total_year_1 += cost
                row['Total Year 1'] = total_year_1
                rows_year1.append(row)

            df_summary_year1 = pd.DataFrame(rows_year1)

            # Grouped summary by Product, Mechanisation, Irrigation
            df_grouped = df_summary_year1.groupby(['Product', 'Mechanisation', 'Irrigation'], as_index=False)[
                MONTHS + ['Total Year 1']
            ].sum()

            tbl_grouped = (
                df_grouped.style
                .hide(axis='index')
                .format(lambda x: cls_CropdirectInputs.fn_format_numbers(x, int_nbdigits=0))
                .to_html()
            )
            st.markdown(f"""
                <div style='display: flex; justify-content: center;'>
                    <div style='text-align: center; padding: 10px; background-color: rgb(250, 250, 250);
                    font-size:14px; color:rgb(0,0,100); border-radius: 10px; overflow-x: auto;'>{tbl_grouped}</div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown("""<div style="border-top: 1px dotted blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)

        # ---------- YEARLY SUMMARY WITH FACTORS (All 10 years) ----------
        st.markdown("### 💵 Yearly Summary with Factors (Years 1-10)")

        with st.expander("🔍 FILTERS & TABLE", expanded=False):
            # Merge all dataframes
            merged = pd.merge(qty_df, price_df, 
                            on=['Input Key', 'Product', 'Mechanisation', 'Irrigation', 'Input Description', 'Group', 'Category', 'Unit'],
                            suffixes=('_qty', '_price'), how='left')
            
            merged = pd.merge(merged, qty_factors_df,
                            on=['Input Key', 'Product', 'Mechanisation', 'Irrigation', 'Input Description', 'Group', 'Category', 'Unit'],
                            how='left')
            
            merged = pd.merge(merged, price_factors_df,
                            on=['Input Key', 'Product', 'Mechanisation', 'Irrigation', 'Input Description', 'Group', 'Category', 'Unit'],
                            suffixes=('_qf', '_pf'), how='left')
            
            merged.fillna(0, inplace=True)

            # Get all unique Input Descriptions for the filter
            all_input_descriptions = sorted(merged['Input Description'].unique().tolist())

            # ---------- FILTERS (BEFORE CALCULATION) ----------
            st.markdown("#### 🔍 Filters")
            col_f1, col_f2, col_f3, col_f4, col_f5 = st.columns(5)

            with col_f5:
                # Input Description filter FIRST - to filter the merged data before calculation
                input_desc_options = ['All'] + all_input_descriptions
                selected_input_desc = st.selectbox('Input Description', input_desc_options, key='filter_input_desc')

            # Apply Input Description filter to merged data BEFORE calculation
            if selected_input_desc != 'All':
                merged = merged[merged['Input Description'] == selected_input_desc]

            # Build summary rows: one row per (Year, Product, Mechanisation, Irrigation)
            # Now this will only include the selected Input Description(s)
            all_rows = []

            # Group by Product, Mechanisation, Irrigation
            for (product, mech, irrig), group_df in merged.groupby(['Product', 'Mechanisation', 'Irrigation']):
                
                # Calculate for each year (1 to 10)
                for year_idx in range(1, 11):
                    year_label = f'Year_{year_idx:02d}'
                    q_factor_col = f'QTY Factor Year {year_idx:02d}'
                    p_factor_col = f'Price Factor Year {year_idx:02d}'

                    row = {
                        'Year': year_label,
                        'Product': product,
                        'Mechanisation': mech,
                        'Irrigation': irrig
                    }

                    # Calculate monthly costs
                    year_total = 0.0
                    for month in MONTHS:
                        month_cost = 0.0
                        
                        # Sum across all inputs for this combination
                        for _, r in group_df.iterrows():
                            # Get factors (they don't have suffixes in final merge)
                            qty_factor = float(r.get(q_factor_col, 1.0))
                            price_factor = float(r.get(p_factor_col, 1.0))
                            
                            # Get monthly quantity and price (they have suffixes)
                            monthly_qty = float(r.get(f'{month}_qty', 0.0))
                            monthly_price = float(r.get(f'{month}_price', 0.0))
                            
                            # Formula: Qty Factor × Monthly Qty × Monthly Price × Price Factor
                            cost = qty_factor * monthly_qty * monthly_price * price_factor
                            month_cost += cost
                        
                        row[month] = month_cost
                        year_total += month_cost
                    
                    row['Total Year'] = year_total
                    all_rows.append(row)

            # Create summary dataframe
            df_summary = pd.DataFrame(all_rows)

            if df_summary.empty:
                st.warning("No data to display")

            # Build summary rows: one row per (Year, Product, Mechanisation, Irrigation)
            # Keep track of Input Descriptions for filtering
            all_rows = []
            row_input_descriptions = []  # Store Input Description per row for filtering

            # Group by Product, Mechanisation, Irrigation
            for (product, mech, irrig), group_df in merged.groupby(['Product', 'Mechanisation', 'Irrigation']):
                
                # Get all unique Input Descriptions for this group
                input_descs = sorted(group_df['Input Description'].unique().tolist())
                input_desc_str = ', '.join(input_descs)  # For reference
                
                # Calculate for each year (1 to 10)
                for year_idx in range(1, 11):
                    year_label = f'Year_{year_idx:02d}'
                    q_factor_col = f'QTY Factor Year {year_idx:02d}'
                    p_factor_col = f'Price Factor Year {year_idx:02d}'

                    row = {
                        'Year': year_label,
                        'Product': product,
                        'Mechanisation': mech,
                        'Irrigation': irrig
                    }

                    # Calculate monthly costs
                    year_total = 0.0
                    for month in MONTHS:
                        month_cost = 0.0
                        
                        # Sum across all inputs for this combination
                        for _, r in group_df.iterrows():
                            # Get factors (they don't have suffixes in final merge)
                            qty_factor = float(r.get(q_factor_col, 1.0))
                            price_factor = float(r.get(p_factor_col, 1.0))
                            
                            # Get monthly quantity and price (they have suffixes)
                            monthly_qty = float(r.get(f'{month}_qty', 0.0))
                            monthly_price = float(r.get(f'{month}_price', 0.0))
                            
                            # Formula: Qty Factor × Monthly Qty × Monthly Price × Price Factor
                            cost = qty_factor * monthly_qty * monthly_price * price_factor
                            month_cost += cost
                        
                        row[month] = month_cost
                        year_total += month_cost
                    
                    row['Total Year'] = year_total
                    all_rows.append(row)
                    row_input_descriptions.append(input_descs)  # Store list of inputs for this row

            # Create summary dataframe
            df_summary = pd.DataFrame(all_rows)

            if df_summary.empty:
                st.warning("No data to display in summary.")
                return

            # Continue with other filters
            with col_f1:
                year_options = ['All'] + sorted(df_summary['Year'].unique().tolist())
                selected_year = st.multiselect('Year', year_options, default=['All'], key='filter_year',)

            with col_f2:
                product_options = ['All'] + sorted(df_summary['Product'].unique().tolist())
                selected_product = st.selectbox('Product', product_options, key='filter_product')

            with col_f3:
                mech_options = ['All'] + sorted(df_summary['Mechanisation'].unique().tolist())
                selected_mech = st.selectbox('Mechanisation', mech_options, key='filter_mech')

            with col_f4:
                irrig_options = ['All'] + sorted(df_summary['Irrigation'].unique().tolist())
                selected_irrig = st.selectbox('Irrigation', irrig_options, key='filter_irrig')

            # Apply remaining filters to summary
            df_filtered = df_summary.copy()
            
            # if selected_year != 'All':
            #     df_filtered = df_filtered[df_filtered['Year'] == selected_year]
            if 'All' not in selected_year and selected_year:
                df_filtered = df_filtered[df_filtered['Year'] .isin(selected_year)]
            
            if selected_product != 'All':
                df_filtered = df_filtered[df_filtered['Product'] == selected_product]
            
            if selected_mech != 'All':
                df_filtered = df_filtered[df_filtered['Mechanisation'] == selected_mech]
            
            if selected_irrig != 'All':
                df_filtered = df_filtered[df_filtered['Irrigation'] == selected_irrig]

            # Display filtered results
            filter_info = f"**Showing {len(df_filtered)} rows**"
            if selected_input_desc != 'All':
                filter_info += f" | Filtered by Input: '{selected_input_desc}'"
            st.markdown(filter_info)

            # Column order
            column_order = ['Year', 'Product', 'Mechanisation', 'Irrigation'] + MONTHS + ['Total Year']
            df_filtered = df_filtered[column_order]

            # Display as styled table
            tbl_summary = (
                df_filtered.style
                .hide(axis='index')
                .format({
                    **{month: lambda x: cls_CropdirectInputs.fn_format_numbers(x, int_nbdigits=0) for month in MONTHS},
                    'Total Year': lambda x: cls_CropdirectInputs.fn_format_numbers(x, int_nbdigits=0)
                })
                .to_html()
            )
            
            st.markdown(f"""
                <div style='overflow-x: auto; padding: 10px; background-color: rgb(250, 250, 250);
                    border-radius: 10px; font-size:13px; text-align: center;'>
                    <div style='display: inline-block; margin: auto;'>
                        {tbl_summary}
            """, unsafe_allow_html=True)

            # Download option
            st.markdown("---")
            col_dl1, col_dl2 = st.columns([3, 1])
            with col_dl2:
                excel_data = cls_DataHandler.fn_to_excel_multiple_sheets({
                    'Grouped_Year1': df_grouped,
                    'Yearly_Summary': df_filtered
                })
                filename = datetime.now().strftime("direct_inputs_summary_%Y-%m-%d_%H%M.xlsx")
                cls_DataHandler.fn_create_download_button(
                    label=f"📥 Download Summary",
                    data=excel_data,
                    filename=filename,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

    # ---------- Main render ----------
    @staticmethod
    def fn_render():
        """Main render function for Crop Direct Inputs tab"""
        st.header("🌱 Crop Direct Inputs - Quantities & Prices")
        
        # Initialize data
        cls_CropdirectInputs.fn_initialize_directInputs_data()
        
        # Data Management
        cls_CropdirectInputs.fn_render_data_management()
        st.markdown("""<div style="border-top: 2px solid blue; margin: 10px 0;"></div>""", unsafe_allow_html=True)
        
        # Add new input form
        cls_CropdirectInputs.fn_render_add_input_form()
        st.markdown("""<div style="border-top: 2px solid blue; margin: 10px 0;"></div>""", unsafe_allow_html=True)
        
        # Quantities table
        cls_CropdirectInputs.fn_render_quantities_table()
        st.markdown("""<div style="border-top: 1px dotted blue; margin: 10px 0;"></div>""", unsafe_allow_html=True)
        
        # Quantity Factors table
        cls_CropdirectInputs.fn_render_qty_factors_table()
        st.markdown("""<div style="border-top: 2px solid blue; margin: 10px 0;"></div>""", unsafe_allow_html=True)
        
        # Prices table
        cls_CropdirectInputs.fn_render_prices_table()
        st.markdown("""<div style="border-top: 1px dotted blue; margin: 10px 0;"></div>""", unsafe_allow_html=True)
        
        # Price Factors table
        cls_CropdirectInputs.fn_render_price_factors_table()
        st.markdown("""<div style="border-top: 2px solid blue; margin: 10px 0;"></div>""", unsafe_allow_html=True)
        
        # Summary
        cls_CropdirectInputs.fn_render_summary()