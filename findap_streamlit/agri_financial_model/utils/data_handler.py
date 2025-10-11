"""
Data Handler Module
Handles file uploads, downloads, and data conversions
Similar pattern to ebm_etax_data_analysis.py
"""

import streamlit as st
import pandas as pd
from io import BytesIO
from typing import Dict, Optional, Tuple
import openpyxl


class cls_DataHandler:
    """Data handling utilities for file operations"""
    
    @staticmethod
    def fn_convert_crop_db_to_df(crop_db: Dict) -> pd.DataFrame:
        """
        Convert nested crop database dictionary to flat DataFrame
        
        Args:
            crop_db: Nested dictionary {crop: {mode: {data}}}
            
        Returns:
            Flattened DataFrame
        """
        rows = []
        for crop, modes in crop_db.items():
            for mode, data in modes.items():
                row = {'Crop': crop, 'Production Mode': mode}
                row.update(data)
                rows.append(row)
        return pd.DataFrame(rows)
    
    @staticmethod
    def fn_convert_df_to_crop_db(df: pd.DataFrame) -> Dict:
        """
        Convert flat DataFrame back to nested crop database dictionary
        
        Args:
            df: Flattened DataFrame with 'Crop' and 'Production Mode' columns
            
        Returns:
            Nested dictionary {crop: {mode: {data}}}
        """
        crop_db = {}
        for _, row in df.iterrows():
            crop = row['Crop']
            mode = row['Production Mode']
            if crop not in crop_db:
                crop_db[crop] = {}
            data = {k: v for k, v in row.items() if k not in ['Crop', 'Production Mode']}
            crop_db[crop][mode] = data
        return crop_db
    
    @staticmethod
    def fn_to_excel(df: pd.DataFrame, sheet_name: str = 'Sheet1') -> bytes:
        """
        Convert DataFrame to Excel file in memory
        
        Args:
            df: DataFrame to convert
            sheet_name: Name of the sheet
            
        Returns:
            Excel file as bytes
        """
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name=sheet_name)
        return output.getvalue()
    
    @staticmethod
    def fn_to_excel_multiple_sheets(data_dict: Dict[str, pd.DataFrame]) -> bytes:
        """
        Create Excel file with multiple sheets
        
        Args:
            data_dict: Dictionary of {sheet_name: DataFrame}
            
        Returns:
            Excel file as bytes
        """
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            for sheet_name, df in data_dict.items():
                df.to_excel(writer, index=False, sheet_name=sheet_name)
        return output.getvalue()
    
    @staticmethod
    def fn_read_uploaded_file(uploaded_file) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
        """
        Read uploaded Excel or CSV file
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            
        Returns:
            Tuple of (DataFrame, error_message)
        """
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith(('.xlsx', '.xls', '.xlsm', '.xlsb')):
                df = pd.read_excel(uploaded_file)
            else:
                return None, f"Unsupported file type: {uploaded_file.name}"
            
            return df, None
            
        except Exception as e:
            return None, f"Error reading file: {str(e)}"
    
    @staticmethod
    def fn_read_excel_multiple_sheets(uploaded_file) -> Tuple[Optional[Dict[str, pd.DataFrame]], Optional[str]]:
        """
        Read Excel file with multiple sheets
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            
        Returns:
            Tuple of (Dict of {sheet_name: DataFrame}, error_message)
        """
        try:
            if not uploaded_file.name.endswith(('.xlsx', '.xls', '.xlsm', '.xlsb')):
                return None, "File must be an Excel file"
            
            # Read all sheets
            excel_file = pd.ExcelFile(uploaded_file)
            sheets_dict = {}
            
            for sheet_name in excel_file.sheet_names:
                sheets_dict[sheet_name] = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            return sheets_dict, None
            
        except Exception as e:
            return None, f"Error reading Excel file: {str(e)}"
    
    @staticmethod
    def fn_validate_crop_database_structure(df: pd.DataFrame) -> Tuple[bool, str]:
        """
        Validate that uploaded crop database has required columns
        
        Args:
            df: DataFrame to validate
            
        Returns:
            Tuple of (is_valid, message)
        """
        required_columns = ['Crop', 'Production Mode', 'cycle', 'yield']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            return False, f"Missing required columns: {', '.join(missing_columns)}"
        
        return True, "Valid crop database structure"
    
    @staticmethod
    def fn_validate_opex_structure(df: pd.DataFrame) -> Tuple[bool, str]:
        """
        Validate that uploaded OPEX data has required columns
        
        Args:
            df: DataFrame to validate
            
        Returns:
            Tuple of (is_valid, message)
        """
        required_columns = ['GROUP', 'OPEX CATEGORY', 'EXPENSE DESCRIPTION', 'UNIT', 'UNIT COST']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            return False, f"Missing required columns: {', '.join(missing_columns)}"
        
        return True, "Valid OPEX structure"
    
    @staticmethod
    def fn_create_download_button(label: str, data: bytes, filename: str, mime: str = None):
        """
        Create a download button for data
        
        Args:
            label: Button label
            data: Data to download
            filename: Name of the file
            mime: MIME type
        """
        if mime is None:
            if filename.endswith('.xlsx'):
                mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            elif filename.endswith('.csv'):
                mime = "text/csv"
        
        return st.download_button(
            label=label,
            data=data,
            file_name=filename,
            mime=mime
        )
    
    @staticmethod
    def fn_export_complete_model(
        crops_list: list,
        assets_list: list,
        opex_data: pd.DataFrame,
        assumptions: dict,
        results: dict = None
    ) -> bytes:
        """
        Export complete financial model to Excel with multiple sheets
        
        Args:
            crops_list: List of crop dictionaries
            assets_list: List of asset dictionaries
            opex_data: OPEX DataFrame
            assumptions: Assumptions dictionary
            results: Results dictionary (optional)
            
        Returns:
            Excel file as bytes
        """
        sheets_dict = {}
        
        # Crops
        if crops_list:
            crops_df = pd.DataFrame([{k: v for k, v in c.items() if k != 'data'} for c in crops_list])
            sheets_dict['Crops'] = crops_df
        
        # Assets
        if assets_list:
            assets_df = pd.DataFrame(assets_list)
            sheets_dict['Assets'] = assets_df
        
        # OPEX
        if opex_data is not None and not opex_data.empty:
            sheets_dict['OPEX'] = opex_data
        
        # Assumptions
        if assumptions:
            assumptions_df = pd.DataFrame([assumptions])
            sheets_dict['Assumptions'] = assumptions_df
        
        # Results (if available)
        if results:
            results_df = pd.DataFrame([results])
            sheets_dict['Results'] = results_df
        
        return cls_DataHandler.fn_to_excel_multiple_sheets(sheets_dict)