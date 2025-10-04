import streamlit as st
import pandas as pd
import os
import json
import datetime
import unicodedata
import re
import base64
from jinja2 import Template
from xhtml2pdf import pisa
from io import BytesIO
from docx import Document
from django.conf import settings
import findap_streamlit.CV_prefilling as obj_Aihelper

# 2PAGER PROJECT GENERATOR STREAMLIT APP


# --- HELPERS ---
class cls_2pager_helpers:

    @staticmethod
    def fn_chunk_list(input_list, chunk_size):
        return [input_list[i:i + chunk_size] for i in range(0, len(input_list), chunk_size)]

    @staticmethod
    def fn_export_json(data_dict):
        return BytesIO(json.dumps(data_dict, indent=2, ensure_ascii=False).encode("utf-8"))

    @staticmethod
    def fn_export_excel(data_dict):
        buffer = BytesIO()
        df = pd.DataFrame({k: [v] for k, v in data_dict.items() if not isinstance(v, list) and not isinstance(v, dict)})
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="2Pager", index=False)
        buffer.seek(0)
        return buffer

    @staticmethod
    def fn_import_json(uploaded_file):
        try:
            raw_data = uploaded_file.read()
            return json.loads(raw_data.decode("utf-8"))
        except Exception as e:
            st.error(f"Erreur de lecture JSON: {e}")
            return None

    @staticmethod
    def fn_sanitize_filename_component(text):
        text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('ASCII')
        text = re.sub(r'[\\/:*?\"<>|.;+]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    @staticmethod
    def fn_load_logo_base64(uploaded_image):
        if uploaded_image:
            mime = uploaded_image.type or "image/png"  # e.g., 'image/png' or 'image/jpeg'
            base64_img = base64.b64encode(uploaded_image.read()).decode("utf-8")
            return f"data:{mime};base64,{base64_img}"
        return ""

    @staticmethod
    def fn_parse_nested_bullets(raw_text):
        import re

        def clean_line(line):
            # Remove leading/trailing whitespace and replace multiple spaces/tabs with a single space
            return re.sub(r'\s+', ' ', line.strip())

        def detect_bullets(text):
            # Return bullets in order of appearance
            bullet_regex = r"^[\s]*([•➢o✓▪*-])[\s]+"
            bullets = []
            for line in text.splitlines():
                match = re.match(bullet_regex, line)
                if match:
                    bullet = match.group(1)
                    if bullet not in bullets:
                        bullets.append(bullet)
            return bullets

        def get_level(line, bullet_map):
            stripped = line.lstrip()
            for bullet, level in bullet_map.items():
                if stripped.startswith(bullet):
                    return level, stripped[len(bullet):].strip()
            # No bullet → level 0
            return 0, stripped

        lines = raw_text.splitlines()
        lines = [clean_line(line) for line in lines if clean_line(line)]

        bullet_list = detect_bullets(raw_text)
        bullet_map = {bullet: idx + 1 for idx, bullet in enumerate(bullet_list)}  # Level 1 starts with first bullet

        result = []
        stack = []

        for line in lines:
            level, text = get_level(line, bullet_map)

            node = {"text": text, "children": []}

            if level == 0:
                result.append(node)
                stack = [node]
            else:
                # Ensure stack is at right level
                while len(stack) > level:
                    stack.pop()
                if len(stack) == level:
                    parent = stack[-1]
                    parent["children"].append(node)
                    stack.append(node)
                else:
                    # If level is deeper than current stack, create implied levels
                    while len(stack) < level:
                        dummy = {"text": "", "children": []}
                        stack[-1]["children"].append(dummy)
                        stack.append(dummy)
                    stack[-1]["children"].append(node)
                    stack.append(node)

        return result

# --- HTML GENERATOR ---
class cls_2pager_generator:
    @staticmethod
    def fn_init():
        str_Pagetitle = "📈 2-PAGER GENERATOR"
        st.markdown(f"""
            <h1 style='text-align: center; font-weight: bold; font-family: Cambria; font-size: 40px; padding: 10px; background-color: rgb(220,240,210);color:rgb(0,0,105);
            border-radius: 15px; position: sticky;'>{str_Pagetitle}</h1>
        """, unsafe_allow_html=True)
        if "current_page" not in st.session_state:
            st.session_state["current_page"] = "2-PAGER GENERATOR"  # Set default page at startup


    @staticmethod
    def fn_generate_2pager_html(data, template_path):
        
        with open(template_path, "r", encoding="utf-8") as f:
            template = Template(f.read())
        return template.render(data)

    @staticmethod
    def fn_generate_2pager_pdf(data, template_path):
        html_content = cls_2pager_generator.fn_generate_2pager_html(data, template_path)
        buffer = BytesIO()
        pisa_status = pisa.CreatePDF(html_content, dest=buffer, encoding='UTF-8')
        if pisa_status.err:
            raise RuntimeError("PDF generation failed")
        buffer.seek(0)
        return buffer, html_content

    @staticmethod
    def fn_get_2pager_data():
        cls_2pager_generator.fn_init()

        # Initialize experiences session if not set
        if "json_loaded" not in st.session_state:
            st.session_state.json_loaded = False
        if "excel_loaded" not in st.session_state:
            st.session_state.excel_loaded = False

        # --- MAIN APP ---
        # Reset form
        top_cols = st.columns([1, 1, 1])
        with top_cols[1]:
            if st.checkbox("Reset 2-Pager form"):
                st.session_state.clear()
                st.rerun()

        st.markdown("<hr style='border:1px solid blue'>", unsafe_allow_html=True)
        st.markdown("""
            <h6 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px;
            border-radius: 5px; font-family: Cambria; text-align: center;'>Upload from file (json)</h6>""",
            unsafe_allow_html=True)

        col_json2, col_excel2 = st.columns([4,1])
        with col_json2:
            json_file = st.file_uploader("📤 Import 2-Pager data from JSON", type=["json"], key="json_upload")

        if json_file and not st.session_state.json_loaded:
            st.session_state.clear()
            restored = cls_2pager_helpers.fn_import_json(json_file)
            if restored:
                for key, value in restored.items():
                    st.session_state[key] = value
                st.session_state.json_loaded = True
                st.success("Données JSON chargées avec succès.")
                st.rerun()


        if not json_file:
            st.session_state.json_loaded = False

        st.markdown("<hr style='border:1px solid blue'>", unsafe_allow_html=True)

        # --- 1. GENERAL INFO ---
        st.markdown("""
            <h4 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px;
            border-radius: 5px; font-family: Cambria; text-align: center;'>1. Fundraising summary</h4>""",
            unsafe_allow_html=True)

        with st.expander("Click here for Fundraising summary information"):
            cols = st.columns([1, 1, 1])
            lst_fundraising_type = ["DEBT","EQUITY", "MIX (DEBT & EQUITY)"]
            lst_fundraising_currency = ["USD", "EUR", "GBP"]
            bkm_fundraising_type = cols[0].selectbox("FUNDRAISING Type", lst_fundraising_type, index=lst_fundraising_type.index(st.session_state.get("bkm_fundraising_type")) if st.session_state.get("bkm_fundraising_type") else None )
            bkm_fundraising_currency = cols[1].selectbox("CURRENCY", lst_fundraising_currency, index=lst_fundraising_currency.index(st.session_state.get("bkm_fundraising_currency")) if st.session_state.get("bkm_fundraising_currency") else None )
            bkm_fundraising_amount = cols[2].text_input("FUNDRAISING AMOUNT", value=st.session_state.get("bkm_fundraising_amount", ""))

            cols_summary = st.columns([2, 3])
            with cols_summary[0]:
                bkm_fundraising_summary_title = st.text_input("Summary Title", value=st.session_state.get("bkm_fundraising_summary_title", ""))

                bkm_convergencium_logo = st.file_uploader("Convergencium Logo", type=["png", "jpg", "jpeg"], help="Upload company Logo")
                
                if bkm_convergencium_logo:
                    st.session_state["bkm_convergencium_logo"] = cls_2pager_helpers.fn_load_logo_base64(bkm_convergencium_logo)
                if "bkm_convergencium_logo" in st.session_state and st.session_state["bkm_convergencium_logo"]:
                    st.image(st.session_state["bkm_convergencium_logo"], caption="Previously uploaded logo", width=200)
                    st.warning("There is a stored logo for Convergencium ! Upload a new one if you want to replace the existing")
                    bkm_convergencium_logo = st.session_state["bkm_convergencium_logo"]

            with cols_summary[1]:
                bkm_fundraising_summary_text = st.text_area("FUNDRAISING SUMMARY", height=250, value=st.session_state.get("bkm_fundraising_summary_text", ""))

        st.markdown("<hr style='border:1px solid blue'>", unsafe_allow_html=True)

        # --- 2. COMPANY & PROJECT ---
        st.markdown("""
            <h4 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px;
            border-radius: 5px; font-family: Cambria; text-align: center;'>2. Company & Project description</h4>""",
            unsafe_allow_html=True)

        with st.expander("click to fill in details & description about the company & Project "):
            cols_company_data = st.columns([1,1,1,1])
            bkm_company_sector = cols_company_data[0].text_input("Sector",value=st.session_state.get("bkm_company_sector", ""))
            bkm_company_situation = cols_company_data[1].text_input("Profitability Situation",max_chars=500, value=st.session_state.get("bkm_company_situation", ""), help="Describe the current profitability of the company")
            bkm_company_age = cols_company_data[2].text_input("Company age:",max_chars=100,value=st.session_state.get("bkm_company_age", ""), placeholder="--- Years", help="How old is the company and since when has it been operating ?")
            bkm_investment_type = cols_company_data[3].text_input("Type of investissement", max_chars=300, value=st.session_state.get("bkm_investment_type", ""), placeholder="EQUITY / DEBT / MIX of both", help="Describbe in summary the type of investment you are looking for")

            cols_company_project = st.columns([5,4,1])
            bkm_company_project_description = cols_company_project[0].text_area("Summary Description of the company & projet", height=400, value=st.session_state.get("bkm_company_project_description", ""))
            str_keyfigures = cols_company_project[1].text_area("Key figures:",height=400, value=st.session_state.get("str_keyfigures", ""))
            bkm_keyfigures = cls_2pager_helpers.fn_parse_nested_bullets(str_keyfigures)
            with cols_company_project[2]:
                st.markdown("Width of columns in Document (%):", unsafe_allow_html=True)
                flt_col01_width= st.number_input("Column 1:",min_value=30, max_value=80, value=st.session_state.get("flt_company_project_cols_width", 70))
                flt_col02_width= st.number_input("Column 2:",min_value=20, max_value=70, value=100-flt_col01_width, disabled=True)
                flt_company_project_cols_width= flt_col01_width
            # --- IMAGES ---
            cols_images = st.columns([2,2,1,])
            with cols_images[0]:
                bkm_Company_logo = st.file_uploader("Company Logo", type=["png", "jpg", "jpeg"], help="Upload company Logo",)
                if bkm_Company_logo:
                    st.session_state["bkm_Company_logo"] = cls_2pager_helpers.fn_load_logo_base64(bkm_Company_logo)
                if "bkm_Company_logo" in st.session_state and st.session_state["bkm_Company_logo"]:
                    st.image(st.session_state["bkm_Company_logo"], caption="Previously uploaded logo", width=200)
                    st.warning("Upload a new image if you want to replace the existing")
                    bkm_Company_logo = st.session_state["bkm_Company_logo"]
            with cols_images[1]:
                bkm_country_logo = st.file_uploader("Country Logo", type=["png", "jpg", "jpeg"], help="Upload country Logo")
                if bkm_country_logo:
                    st.session_state["bkm_country_logo"] = cls_2pager_helpers.fn_load_logo_base64(bkm_country_logo)
                if "bkm_country_logo" in st.session_state and st.session_state["bkm_country_logo"]:
                    st.image(st.session_state["bkm_country_logo"], caption="Previously uploaded logo", width=100)
                    st.warning("Upload a new image if you want to replace the existing")
                    bkm_country_logo = st.session_state["bkm_country_logo"]
            bkm_country_name = cols_images[2].text_input("Country name:",max_chars=100, value=st.session_state.get("bkm_country_name", ""), placeholder="Country name", help="In which country the company that is raising is based/registered ?")

        st.markdown("<hr style='border:1px solid blue'>", unsafe_allow_html=True)

        # --- 3. PROBLEMS & SOLUTIONS ---
        st.markdown("""
            <h4 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px;
            border-radius: 5px; font-family: Cambria; text-align: center;'>3. Problems - Solutions & Products/services</h4>""",
            unsafe_allow_html=True)

        with st.expander("Click here to describe Problems & solutions - Products and/or services"):
            col_problem_solutions = st.columns([3,2])
            str_problems_solutions_text = col_problem_solutions[0].text_area("Problems to solve & Solutions",height=500, value=st.session_state.get("str_problems_solutions_text", ""))
            bkm_problems_solutions_text =  cls_2pager_helpers.fn_parse_nested_bullets(str_problems_solutions_text)
            bkm_problems_solutions_matrix = col_problem_solutions[1].file_uploader("Problems/solutions matrix", type=["png", "jpg", "jpeg"])
            if bkm_problems_solutions_matrix:
                st.session_state["bkm_problems_solutions_matrix"] = cls_2pager_helpers.fn_load_logo_base64(bkm_problems_solutions_matrix)
            if "bkm_problems_solutions_matrix" in st.session_state and st.session_state["bkm_problems_solutions_matrix"]:
                st.image(st.session_state["bkm_problems_solutions_matrix"], caption="Previously uploaded logo", use_container_width=True)
                st.warning("Upload a new image if you want to replace the existing")
                bkm_problems_solutions_matrix = st.session_state["bkm_problems_solutions_matrix"]


        # --- 3. PRODUCTS & SERVICES ---
            col_products_services = st.columns([3,2])
            with col_products_services[0]:
                str_products_services = st.text_area("Description of producst/services", height=400, value=st.session_state.get("str_products_services", ""))
                bkm_products_services =  cls_2pager_helpers.fn_parse_nested_bullets(str_products_services)
            with col_products_services[1]:
                bkm_products_services_img = (st.file_uploader("Image of products/services", type=["png", "jpg", "jpeg"]))
                if bkm_products_services_img:
                    st.session_state["bkm_products_services_img"] = cls_2pager_helpers.fn_load_logo_base64(bkm_products_services_img)
                if "bkm_products_services_img" in st.session_state and st.session_state["bkm_products_services_img"]:
                    st.image(st.session_state["bkm_products_services_img"], caption="Previously uploaded image", width=200)
                    st.warning("Upload a new image if you want to replace the existing")
                    bkm_products_services_img = st.session_state["bkm_products_services_img"]

        # --- 4. BUSINESS MODEL - MARKET & COMPETITION ---
        st.markdown("""
            <h4 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px;
            border-radius: 5px; font-family: Cambria; text-align: center;'>4. Business model - Market & competition</h4>""",
            unsafe_allow_html=True)

        with st.expander("Click here for details about Business model"):
            cols_business_model=st.columns([3,2])
            with cols_business_model[0]:
                str_business_model = st.text_area("Business model descrption", height=250, value=st.session_state.get("str_business_model", ""))
                bkm_business_model = str_business_model

            with cols_business_model[1]:
                bkm_business_model_img = st.file_uploader("Business model image", type=["png", "jpg", "jpeg"])
                if bkm_business_model_img:
                    st.session_state["bkm_business_model_img"] = cls_2pager_helpers.fn_load_logo_base64(bkm_business_model_img)
                if "bkm_business_model_img" in st.session_state and st.session_state["bkm_business_model_img"]:
                    st.image(st.session_state["bkm_business_model_img"], caption="Previously uploaded image", width=200)
                    st.warning("Upload a new image if you want to replace the existing")
                    bkm_business_model_img = st.session_state["bkm_business_model_img"]
            
            cols_market_competition=st.columns([3,2])
            with cols_market_competition[0]:
                str_market_competition = st.text_area("Market & competition description", height=250, value=st.session_state.get("str_market_competition", ""))
                bkm_market_competition = str_market_competition

            with cols_market_competition[1]:
                bkm_market_competition_img = st.file_uploader("Market & competition image", type=["png", "jpg", "jpeg"])
                if bkm_market_competition_img:
                    st.session_state["bkm_market_competition_img"] = cls_2pager_helpers.fn_load_logo_base64(bkm_market_competition_img)
                if "bkm_market_competition_img" in st.session_state and st.session_state["bkm_market_competition_img"]:
                    st.image(st.session_state["bkm_market_competition_img"], caption="Previously uploaded image", width=200)
                    st.warning("Upload a new image if you want to replace the existing")
                    bkm_market_competition_img = st.session_state["bkm_market_competition_img"]

        # --- 5. FINANCIAL PROJECTIONS ---
        st.markdown("""
            <h4 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px;
            border-radius: 5px; font-family: Cambria; text-align: center;'>5. Financials</h4>""",
            unsafe_allow_html=True)

        with st.expander("Click here for details about Financial projections"):
            cols_financials=st.columns([3,2])
            with cols_financials[0]:
                str_bp_key_hypotheses = st.text_area("Key Business Plan Hypothesis", height=400, value=st.session_state.get("str_bp_key_hypotheses", ""))
                bkm_bp_key_hypotheses = cls_2pager_helpers.fn_parse_nested_bullets(str_bp_key_hypotheses)
            with cols_financials[1]:
                bkm_financials_img = st.file_uploader("Financials image", type=["png", "jpg", "jpeg"])
                if bkm_financials_img:
                    st.session_state["bkm_financials_img"] = cls_2pager_helpers.fn_load_logo_base64(bkm_financials_img)
                if "bkm_financials_img" in st.session_state and st.session_state["bkm_financials_img"]:
                    st.image(st.session_state["bkm_financials_img"], caption="Previously uploaded image", width=200)
                    st.warning("Upload a new image if you want to replace the existing")
                    bkm_financials_img = st.session_state["bkm_financials_img"]

        # --- 6. DEAL & FINANCING STRUCTURE ---
        st.markdown("""
            <h4 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px;
            border-radius: 5px; font-family: Cambria; text-align: center;'>6. Use of funds</h4>""",
            unsafe_allow_html=True)

        with st.expander("Click here for details about the funds utilisation & financaing structure"):
            cols_funds_usage=st.columns([3,2])
            with cols_funds_usage[0]:
                str_use_of_funds = st.text_area("How would funds be used", height=400, value=st.session_state.get("str_use_of_funds", ""))
                bkm_use_of_funds = (str_use_of_funds)
                # bkm_use_of_funds = cls_2pager_helpers.fn_parse_nested_bullets(str_use_of_funds)

            with cols_funds_usage[1]:
                bkm_use_of_funds_img = st.file_uploader("Use of funds image", type=["png", "jpg", "jpeg"])
                if bkm_use_of_funds_img:
                    st.session_state["bkm_use_of_funds_img"] = cls_2pager_helpers.fn_load_logo_base64(bkm_use_of_funds_img)
                if "bkm_use_of_funds_img" in st.session_state and st.session_state["bkm_use_of_funds_img"]:
                    st.image(st.session_state["bkm_use_of_funds_img"], caption="Previously uploaded image", width=200)
                    st.warning("Upload a new image if you want to replace the existing")
                    bkm_use_of_funds_img = st.session_state["bkm_use_of_funds_img"]

        # --- 7. FINANCING COLLATERALIZATION ---
        st.markdown("""
            <h4 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px;
            border-radius: 5px; font-family: Cambria; text-align: center;'>7. Investment deal criteria</h4>""",
            unsafe_allow_html=True)

        with st.expander("Click here to provide the key characteristics of the investment deal"):
            cols_invest_deal = st.columns([2,2,2,2,2,2,])
            bkm_investment_sector = cols_invest_deal[0].text_input("Investment Sector",value=bkm_company_sector)
            bkm_equity_investment_amount = cols_invest_deal[1].text_input("Investment EQUITY Amount",value=st.session_state.get("bkm_equity_investment_amount", ""))
            bkm_debt_investment_amount = cols_invest_deal[2].text_input("Investment DEBT Amount",value=st.session_state.get("bkm_debt_investment_amount", ""))
            bkm_offered_shares = cols_invest_deal[3].text_input("Investment offered shares",value=st.session_state.get("bkm_offered_shares", ""))
            bkm_IRR = cols_invest_deal[4].text_input("Investment IRR",value=st.session_state.get("bkm_IRR", ""))
            bkm_NPV = cols_invest_deal[5].text_input("Investment NPV",value=st.session_state.get("bkm_NPV", ""))
            cols_deal_info = st.columns([2,2])
            bkm_investment_deal = cols_deal_info[0].text_area("Investment motivation", height=200, value=st.session_state.get("bkm_investment_deal", ""))
            bkm_investment_other_info = cols_deal_info[1].text_area("Other info for investors", height=200, value=st.session_state.get("bkm_investment_other_info", ""))

        # Export JSON/Excel
        st.markdown("<hr style='border:1px solid blue'>", unsafe_allow_html=True)

        data_dict = {
            "bkm_fundraising_type": bkm_fundraising_type,
            "bkm_fundraising_currency": bkm_fundraising_currency,
            "bkm_fundraising_amount": bkm_fundraising_amount,
            "bkm_fundraising_summary_title": bkm_fundraising_summary_title,
            "bkm_fundraising_summary_text": bkm_fundraising_summary_text,
            "bkm_company_project_description": bkm_company_project_description,
            "flt_company_project_cols_width": flt_company_project_cols_width,
            "str_keyfigures": str_keyfigures, 
            "bkm_keyfigures": bkm_keyfigures, 
            "bkm_company_age": bkm_company_age,
            "bkm_investment_type": bkm_investment_type,
            "bkm_company_situation": bkm_company_situation,
            "bkm_company_sector": bkm_company_sector,
            "bkm_problems_solutions_matrix": bkm_problems_solutions_matrix,
            "str_problems_solutions_text": str_problems_solutions_text,
            "bkm_problems_solutions_text": bkm_problems_solutions_text,
            "str_products_services": str_products_services,
            "bkm_products_services": bkm_products_services,
            "bkm_products_services_img": bkm_products_services_img,
            "str_business_model": str_business_model,
            "bkm_business_model": bkm_business_model,
            "bkm_business_model_img": bkm_business_model_img ,
            "str_market_competition": str_market_competition,
            "bkm_market_competition": bkm_market_competition,
            "bkm_market_competition_img": bkm_market_competition_img ,
            "bkm_financials_img": bkm_financials_img,
            "str_bp_key_hypotheses": str_bp_key_hypotheses,
            "bkm_bp_key_hypotheses": bkm_bp_key_hypotheses,
            "str_use_of_funds": str_use_of_funds,
            "bkm_use_of_funds": bkm_use_of_funds,
            "bkm_use_of_funds_img": bkm_use_of_funds_img,
            "bkm_investment_other_info": bkm_investment_other_info,
            "bkm_country_name": bkm_country_name, 
            "bkm_country_logo": (bkm_country_logo),
            "bkm_Company_logo": (bkm_Company_logo),
            "bkm_convergencium_logo": bkm_convergencium_logo,
            "bkm_investment_sector": bkm_investment_sector,
            "bkm_equity_investment_amount": bkm_equity_investment_amount,
            "bkm_debt_investment_amount": bkm_debt_investment_amount,
            "bkm_offered_shares": bkm_offered_shares,
            "bkm_IRR": bkm_IRR, 
            "bkm_NPV": bkm_NPV,
            "bkm_investment_deal": bkm_investment_deal,
        }

        st.session_state["data_dict"] = data_dict

        if st.button("Générer fichiers exportables"):
            now = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
            filename_sanitized = cls_2pager_helpers.fn_sanitize_filename_component(bkm_fundraising_type)

            st.download_button("Télécharger JSON", cls_2pager_helpers.fn_export_json(data_dict),
                            file_name=f"2Pager_{filename_sanitized}_{now}.json")

            st.download_button("Télécharger Excel", cls_2pager_helpers.fn_export_excel(data_dict),
                            file_name=f"2Pager_{filename_sanitized}_{now}.xlsx")


        # --- PREVIEW & PDF GENERATION ---
        st.markdown("<hr style='border:1px solid blue'>", unsafe_allow_html=True)

        # template_file = st.text_input("Enter template path (HTML file)", "two_2pager_template.html")
        template_file = os.path.join("findap_streamlit", "cv_templates", "two_2pager_template.html")

        if "data_dict" in st.session_state:
            col1, col2 = st.columns(2)

            with col1:
                if st.button("Preview HTML"):
                    try:
                        _, rendered_html = cls_2pager_generator.fn_generate_2pager_pdf(
                            st.session_state["data_dict"], template_file
                        )
                        st.session_state["rendered_html"] = rendered_html  # Save for display
                        st.success("HTML rendered successfully.")
                    except Exception as e:
                        st.error(f"Error rendering HTML: {e}")

            with col2:
                if st.button("Generate PDF"):
                    try:
                        pdf_buffer, _ = cls_2pager_generator.fn_generate_2pager_pdf(
                            st.session_state["data_dict"], template_file)
                        # filename = f"2Pager_{filename_sanitized}_{now}.pdf"
                        filename_sanitized="COMPANY LTD"
                        now = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
                        filename = f"2Pager_{filename_sanitized}_{now}.pdf"
                        st.download_button("Download PDF", pdf_buffer, file_name=filename, mime="application/pdf")
                    except Exception as e:
                        st.error(f"Error generating PDF: {e}")
        else:
            st.warning("Please click 'Générer fichiers exportables' first to load the data.")

        # ✅ Display HTML Preview if available
        if "rendered_html" in st.session_state:
            st.markdown("<h5>HTML Preview:</h5>", unsafe_allow_html=True)
            st.components.v1.html(st.session_state["rendered_html"], height=800, scrolling=True)
