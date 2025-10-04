import streamlit as st
import findap_streamlit.CV_generator
import findap_streamlit.two_2pager_generator
import findap_streamlit.Loan_schedule
import findap_streamlit.Word_doc_edit
import findap_streamlit.data_aggregation
import findap_streamlit.ebm_etax_data_analysis
import findap_streamlit.financial_statements_mapping
import findap_streamlit.home
import findap_streamlit.financial_statements
import findap_streamlit.comparison
import findap_streamlit.trial_balance

import os
import django

# Set the Django settings module (Update with your actual settings module)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Findap.settings')
django.setup()

# Set the obj_menu_findata title and layout
st.set_page_config(page_title="FINDAP", layout="wide", page_icon=":material/thumb_up:",)

# Initialize session state for obj_menu_findata navigation
if "obj_menu_findata" not in st.session_state:
    st.session_state.obj_menu_findata = "LOAD FINANCIAL DATA"

# Custom CSS for styling the sidebar and radio buttons
st.sidebar.markdown("""
    <style>
        .menu-title {
            font-size: 20px; 
            font-weight: bold; 
            color: rgb(0,0,255); 
            padding: 8px 0px;
            font-family: Cambria;
            display: flex;
            justify-content: flex-end;
        }
        
        .sidebar {
            background-color: #2c3e50; 
            padding: 10px;
            border-radius: 10px;
        }

        /* Style for the radio buttons */
        .stRadio > div {
            //background-color: #34495e;  /* Dark background */
            padding: 1px;
            border-radius: 8px;
            margin-top: 10px;
            margin-bottom: 10px;
        }
        
        /* Style each radio button */
        .stRadio div[role="radiogroup"] label {
            font-size: 20px;  /* Adjust font size */
            font-family: Cambria;
            color: white !important;  /* Change text color */
            padding: 5px 10px;  /* Padding inside each radio */
            margin: 10px 0;  /* Margin between radio buttons */
            border-radius: 5px;
        }

        /* Highlight the selected radio button */
        .stRadio div[role="radiogroup"] label[data-baseweb="radio"] {
            background-color: RGB(190,190,190);  /* Light green for selected */
            padding: 8px;
            border-radius: 5px;
        }
    </style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<div class='menu-title'>FINANCIAL DATA AUTOMATED PROCESSING</div>", unsafe_allow_html=True)
    
    obj_menu_findata = st.radio(
        "",  
        ["LOAD FINANCIAL DATA", "AGGREGATE DATA BY CATEGORY", "COMPARISON & ANALYSIS", "TRIAL BALANCE (TB)",
         "FINANCIAL STATEMENTS", "FINANCIAL STATEMENTS MAPPING", "LOANS MANAGEMENT","GENERATE CV", "2-PAGER GENERATOR"],
        key='obj_menu_findata'
    )

# Render the selected obj_menu_findata
if obj_menu_findata == "LOAD FINANCIAL DATA":
    findap_streamlit.ebm_etax_data_analysis.cls_ebm_etax_data_analysis.fn_get_ebm_etax_dataanalyis()
elif obj_menu_findata == "AGGREGATE DATA BY CATEGORY":
    findap_streamlit.data_aggregation.cls_aggregator.fn_combine()
elif obj_menu_findata == "COMPARISON & ANALYSIS":
    findap_streamlit.comparison.cls_Comparison.fn_compare_groups()
elif obj_menu_findata == "TRIAL BALANCE (TB)":
    findap_streamlit.trial_balance.cls_TrialBalance.fn_get_TB()
elif obj_menu_findata == "FINANCIAL STATEMENTS":
    findap_streamlit.financial_statements_mapping.cls_fs_mapping()
elif obj_menu_findata == "FINANCIAL STATEMENTS MAPPING":
    findap_streamlit.financial_statements_mapping.cls_fs_mapping()
elif obj_menu_findata == "LOANS MANAGEMENT":
    findap_streamlit.Loan_schedule.cls_Loan_schedule_display.fn_display_loanschedules()
elif obj_menu_findata == "Home":
    findap_streamlit.home.app()
elif obj_menu_findata == "EDIT WORD DOC":
    findap_streamlit.Word_doc_edit.fn_process_wordfile()
elif obj_menu_findata == "GENERATE CV":
    findap_streamlit.CV_generator.cls_CV_generator.fn_get_CV_data()

elif obj_menu_findata == "2-PAGER GENERATOR":
    findap_streamlit.two_2pager_generator.cls_2pager_generator.fn_get_2pager_data()

# Reset session state after switching obj_menu_findata
# st.session_state.obj_menu_findata = obj_menu_findata