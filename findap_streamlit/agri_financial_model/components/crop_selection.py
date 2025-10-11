"""
Crop Selection Component
Handles crop database management and crop selection for the model
"""

import streamlit as st
import pandas as pd
from findap_streamlit.agri_financial_model.utils.data_handler import cls_DataHandler
from findap_streamlit.agri_financial_model.models.constants import DEFAULT_CROP_DATABASE


class cls_CropSelection:
    """Crop Selection Component"""
    
    @staticmethod
    def fn_get_active_crop_database():
        """Get the currently active crop database (custom or default)"""
        if st.session_state.agri_crop_database is not None:
            return st.session_state.agri_crop_database
        return DEFAULT_CROP_DATABASE
    
    @staticmethod
    def fn_render_database_management():
        """Render the database management section"""
        st.subheader("📁 Crop Database Management")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Download default database
            default_df = cls_DataHandler.fn_convert_crop_db_to_df(DEFAULT_CROP_DATABASE)
            excel_data = cls_DataHandler.fn_to_excel(default_df, 'Crop Database')
            cls_DataHandler.fn_create_download_button(
                label="📥 Download Default Database (Excel)",
                data=excel_data,
                filename="crop_database_default.xlsx"
            )
        
        with col2:
            # Download current database
            current_df = cls_DataHandler.fn_convert_crop_db_to_df(cls_CropSelection.fn_get_active_crop_database())
            excel_data = cls_DataHandler.fn_to_excel(current_df, 'Crop Database')
            cls_DataHandler.fn_create_download_button(
                label="📥 Download Current Database (Excel)",
                data=excel_data,
                filename="crop_database_current.xlsx"
            )
        
        with col3:
            # Upload custom database
            uploaded_file = st.file_uploader(
                "📤 Upload Custom Database",
                type=['xlsx', 'xls', 'xlsb', 'xlsm', 'csv'],
                key='crop_db_upload'
            )
            
            if uploaded_file is not None:
                df_uploaded, error = cls_DataHandler.fn_read_uploaded_file(uploaded_file)
                
                if error:
                    st.error(error)
                else:
                    # Validate structure
                    is_valid, message = cls_DataHandler.fn_validate_crop_database_structure(df_uploaded)
                    
                    if is_valid:
                        st.session_state.agri_crop_database = cls_DataHandler.fn_convert_df_to_crop_db(df_uploaded)
                        st.success("✅ Custom database loaded successfully!")
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
    
    @staticmethod
    def fn_render_editable_database():
        """Render the editable database table"""
        st.subheader("📊 Current Crop Database")
        
        current_db_df = cls_DataHandler.fn_convert_crop_db_to_df(cls_CropSelection.fn_get_active_crop_database())
        
        edited_db = st.data_editor(
            current_db_df,
            use_container_width=True,
            num_rows="dynamic",
            key='crop_db_editor'
        )
        
        if st.button("💾 Save Database Changes", key='save_crop_db'):
            st.session_state.agri_crop_database = cls_DataHandler.fn_convert_df_to_crop_db(edited_db)
            st.success("✅ Database updated successfully!")
            st.rerun()
    
    @staticmethod
    def fn_render_crop_selection_form():
        """Render the crop selection form"""
        st.subheader("➕ Add New Crop")
        st.info("Select crops you want to grow, specify production mode, area (hectares), and timing.")
        
        CROP_DATABASE = cls_CropSelection.fn_get_active_crop_database()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            crop_type = st.selectbox("Crop Type", list(CROP_DATABASE.keys()), key='new_crop_type')
        
        with col2:
            production_mode = st.selectbox(
                "Production Mode",
                list(CROP_DATABASE[crop_type].keys()),
                key='new_crop_mode'
            )
        
        with col3:
            crop_area = st.number_input(
                "Area (Hectares)",
                value=5.0,
                step=0.1,
                min_value=0.1,
                key='new_crop_area'
            )
        
        with col4:
            start_month = st.number_input(
                "Start Month",
                value=1,
                step=1,
                min_value=1,
                max_value=120,
                key='new_crop_start'
            )
        
        if st.button("➕ Add Crop", type="primary", key='add_crop_btn'):
            crop_data = CROP_DATABASE[crop_type][production_mode].copy()
            crop = {
                'Crop': crop_type,
                'Mode': production_mode,
                'Area (ha)': crop_area,
                'Start Month': start_month,
                'Cycle (months)': crop_data['cycle'],
                'Yield (kg/ha)': crop_data['yield'],
                'data': crop_data
            }
            st.session_state.agri_crops.append(crop)
            st.success(f"Added {crop_type} - {production_mode}")
            st.rerun()
    
    @staticmethod
    def fn_render_selected_crops():
        """Render the list of selected crops"""
        st.subheader("📋 Selected Crops")
        
        if len(st.session_state.agri_crops) > 0:
            # Create DataFrame with row numbers for selection
            crops_df = pd.DataFrame([
                {k: v for k, v in c.items() if k != 'data'}
                for c in st.session_state.agri_crops
            ])
            crops_df.insert(0, 'Row', range(len(crops_df)))
            
            st.dataframe(crops_df, use_container_width=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                row_to_delete = st.number_input(
                    "Row number to delete",
                    min_value=0,
                    max_value=len(st.session_state.agri_crops)-1,
                    value=0,
                    step=1,
                    key='delete_crop_row'
                )
                if st.button("🗑️ Delete Selected Row", key='delete_crop_btn'):
                    st.session_state.agri_crops.pop(row_to_delete)
                    st.success(f"Deleted row {row_to_delete}")
                    st.rerun()
            
            with col2:
                if st.button("🗑️ Clear All Crops", key='clear_crops_btn'):
                    st.session_state.agri_crops = []
                    st.success("All crops cleared")
                    st.rerun()
        else:
            st.warning("No crops added yet.")
    
    @staticmethod
    def fn_render():
        """Main render function for Crop Selection tab"""
        st.header("Crop Selection & Database")
        
        # Database Management Section
        cls_CropSelection.fn_render_database_management()
        
        # Editable Database
        cls_CropSelection.fn_render_editable_database()
        
        st.markdown("---")
        
        # Crop Selection Form
        cls_CropSelection.fn_render_crop_selection_form()
        
        # Selected Crops List
        cls_CropSelection.fn_render_selected_crops()