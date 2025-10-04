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

class cls_cv_helpfunctions:

    @staticmethod
    def fn_chunk_list(input_list, chunk_size):
        return [input_list[i:i + chunk_size] for i in range(0, len(input_list), chunk_size)]

    @staticmethod
    def fn_export_json(data_dict):
        return BytesIO(json.dumps(data_dict, indent=2, ensure_ascii=False).encode("utf-8"))

    @staticmethod
    def fn_import_json(uploaded_file):
        try:
            raw_data = uploaded_file.read()
            return json.loads(raw_data.decode("utf-8"))
        except Exception as e:
            st.error(f"Erreur de lecture JSON: {e}")
            return None

    @staticmethod
    def fn_export_excel(data_dict):
        buffer = BytesIO()

        df_info = pd.DataFrame({k: [v] for k, v in data_dict.items() if k != "experiences"})
        df_experiences = pd.DataFrame(data_dict["experiences"])

        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df_info.to_excel(writer, sheet_name="Info", index=False)
            df_experiences.to_excel(writer, sheet_name="Experiences", index=False)

        buffer.seek(0)
        return buffer

    @staticmethod
    def fn_import_excel(file):
        try:
            xls = pd.ExcelFile(file)
            df_info = pd.read_excel(xls, "Info").iloc[0].to_dict()
            df_exp = pd.read_excel(xls, "Experiences")
            df_exp.fillna("", inplace=True)

            experiences = []
            for _, row in df_exp.iterrows():
                raw_tasks = row.get("tasks", "").split("\n")
                chunk_size = 5  # Optional: infer or store in Excel
                tasks = [item.strip() for item in raw_tasks if item.strip()]
                experiences.append({
                    "title": row.get("title", ""),
                    "company": row.get("company", ""),
                    "period": row.get("period", ""),
                    "summary": row.get("summary", ""),
                    "tasks": cls_cv_helpfunctions.fn_chunk_list(tasks, chunk_size)
                })

            df_info["experiences"] = experiences
            return df_info
        except Exception as e:
            st.error(f"Erreur d'importation Excel : {e}")
            return None

    def fn_apply_prefill_data(restored_data, source: str):
        """Utility function to apply prefill data from JSON or Excel."""
        if not restored_data:
            return

        for key, value in restored_data.items():
            if key != "experiences":
                st.session_state[key] = value
        st.session_state.experiences = restored_data.get("experiences", [])
        st.session_state[f"{source}_loaded"] = True
        st.success(f"Données {source.upper()} chargées avec succès.")
        st.rerun()


    def fn_load_logo_base64(logo_path):
        with open(logo_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")
        
    def fn_clear_cv_form():
        for key in list(st.session_state.keys()):
            if key.startswith("str_") or key.startswith("int_") or key in [
                "str_functional_skills", "str_technical_skills", "str_education", "str_certificates", "languages",
                "experiences", "exp_company", "exp_period", "exp_title", "exp_summary", "exp_tasks_raw", "exp_chunk"
            ] or key.startswith("comp_") or key.startswith("title_") or key.startswith("per_") or key.startswith("sum_") or key.startswith("task_") or key.startswith("chunk_"):
                del st.session_state[key]
        st.rerun()

    def fn_sanitize_filename_component(text):
        # Remove accents/diacritics (é → e, ç → c, etc.)
        text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('ASCII')
        # Replace forbidden or problematic characters with space
        text = re.sub(r'[\/\\\:\*\?"<>\|\.\;\+]', ' ', text)
        # Collapse multiple spaces into one
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

class cls_CV_generator:

    @staticmethod
    def fn_init():
        str_Pagetitle = "📈 CV/RESUME GENERATOR"
        st.markdown(f"""
            <h1 style='text-align: center; font-weight: bold; font-family: Cambria; font-size: 40px; padding: 10px; background-color: rgb(220,240,210);color:rgb(0,0,105);
            border-radius: 15px; position: sticky;'>{str_Pagetitle}</h1>
        """, unsafe_allow_html=True)

    @staticmethod
    def fn_generate_cv_html(data, template_name):
        template_path = os.path.join("findap_streamlit", "cv_templates", template_name)
        with open(template_path, "r", encoding="utf-8") as f:
            template = Template(f.read())
        return template.render(data)

    @staticmethod
    def fn_generate_cv_pdf(data, template_name):
        html_content = cls_CV_generator.fn_generate_cv_html(data, template_name)
        buffer = BytesIO()
        pdf_options = {
            "size": "A4",
            "margin-top": "10mm",
            "margin-bottom": "10mm",
            "margin-left": "15mm",
            "margin-right": "15mm"
        }
        pisa_status = pisa.CreatePDF(html_content, dest=buffer, encoding="UTF-8", context=pdf_options)
        if pisa_status.err:
            raise RuntimeError("Error generating PDF")
        buffer.seek(0)
        return buffer

    @staticmethod
    def fn_generate_cv_word(data):
        doc = Document()
        doc.add_heading(data["name"], level=1)
        doc.add_heading("Poste", level=2)
        doc.add_paragraph(data["job_title"])
        doc.add_heading("Contact", level=2)
        doc.add_paragraph(data["contact"])
        sections = {
            "Compétences Fonctionnelles": data["str_functional_skills"],
            "Compétences Techniques": data["str_technical_skills"],
            "Formation": data["str_education"],
            "Langues": data["languages"]
        }
        for section, content in sections.items():
            doc.add_heading(section, level=2)
            for item in content.replace("\r", "\n").split("\n"):
                doc.add_paragraph(f"• {item.strip()}")

        doc.add_heading("Expériences Professionnelles", level=2)
        for exp in data["experiences"]:
            doc.add_heading(f"{exp['title']} - {exp['company']} ({exp['period']})", level=3)
            doc.add_paragraph(exp["summary"])
            for chunk in exp["tasks"]:
                for task in chunk:
                    doc.add_paragraph(f"• {task}")

        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer

    @staticmethod
    def fn_prefill_with_ai():
        st.markdown("""<div style="border-top: 1px solid blue;"></div>""", unsafe_allow_html=True)

        with st.expander("📄 Importer un CV en PDF pour pré-remplissage"):
            uploaded_cv = st.file_uploader("Charger un CV (PDF)", type=["pdf"])
            if uploaded_cv and st.button("Analyser et pré-remplir le formulaire"):
                with st.spinner("Analyse du CV..."):
                    cv_text = obj_Aihelper.cls_cv_prefilling.fn_extract_text_from_pdf(uploaded_cv)
                    prompt = obj_Aihelper.cls_cv_prefilling.fn_generate_structured_prompt(cv_text)
                    ai_data = obj_Aihelper.cls_cv_prefilling.fn_send_to_gpt(prompt)
                    if ai_data:
                        obj_Aihelper.cls_cv_prefilling.fn_apply_prefill_to_session(ai_data)
                        st.rerun()        
        st.markdown("""<div style="border-top: 1px solid blue;"></div>""", unsafe_allow_html=True)
        
    @staticmethod
    def fn_get_CV_data():
        cls_CV_generator.fn_init()

        # Initialize experiences session if not set
        if "json_loaded" not in st.session_state:
            st.session_state.json_loaded = False
        if "excel_loaded" not in st.session_state:
            st.session_state.excel_loaded = False
        if "experiences" not in st.session_state:
            st.session_state.experiences = []

        col_space1, col_center, col_space2 = st.columns([2, 2, 2])
        with col_center:
            if st.checkbox("Je veux réinitialiser le formulaire", key="confirm_reset"):
                if st.button("🧹 Réinitialiser maintenant"):
                    cls_cv_helpfunctions.fn_clear_cv_form()

        st.markdown("""<div style="border-top: 1px solid blue;"></div>""", unsafe_allow_html=True)
        # cls_CV_generator.fn_prefill_with_ai()
        str_title_info_generales = "1. Informations Générales"
        st.markdown(f"""<h4 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px; border-radius: 5px;
                    font-family: Cambria; text-align: center;'>{str_title_info_generales}</h2>""",
                    unsafe_allow_html=True)
        with st.expander("Informations Générales", expanded=False):
            col_initiales, col_speciality, col_tjm, col_anciennete = st.columns([1, 2, 1, 1])
            with col_initiales:
                str_Initials = st.text_input("INITIALES", value=st.session_state.get("str_Initials", ""))
            with col_speciality:
                str_speciality = st.text_input("SPECIALITE/DOMAINE", value=st.session_state.get("str_speciality", ""))
            with col_tjm:
                str_Tjm = st.text_input("TJM", value=st.session_state.get("str_Tjm", ""))
            with col_anciennete:
                int_Years_of_experience = st.number_input("Années d'expériences", value=st.session_state.get("int_Years_of_experience", 0))

            col_edu, col_certificates, col_lang = st.columns(3)
            with col_edu:
                str_education = st.text_area("Formation", value=st.session_state.get("str_education", ""))
            with col_certificates:
                str_certificates = st.text_area("Certificats", value=st.session_state.get("str_certificates", ""))
            with col_lang:
                languages = st.text_area("Langues", value=st.session_state.get("languages", ""))

            col1, col2 = st.columns(2)
            with col1:
                str_functional_skills_summary = st.text_area("Résumé des Compétences Fonctionnelles", height=75, value=st.session_state.get("str_functional_skills_summary", ""))
                str_functional_skills = st.text_area("Compétences Fonctionnelles", height=200, value=st.session_state.get("str_functional_skills", ""))
            with col2:
                str_technical_skills_summary = st.text_area("Résumé des Compétences Techniques", height=75, value=st.session_state.get("str_technical_skills_summary", ""))
                str_technical_skills = st.text_area("Compétences Techniques", height=200, value=st.session_state.get("str_technical_skills", ""))

        # Experience input and display logic remains unchanged
        st.markdown("""<div style="border-top: 1px solid blue;"></div>""", unsafe_allow_html=True)
        st.markdown("""<div style="border-top: 1px solid blue;"></div>""", unsafe_allow_html=True)

        str_title_experience = "2. Expérience professionnelle"
        st.markdown(f"""<h4 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px; border-radius: 5px;
                    font-family: Cambria; text-align: center;'>{str_title_experience}</h2>""",
                    unsafe_allow_html=True)
            

        # Add experience block
        with st.expander("➕ Ajouter une expérience professionnelle"):
            col_exp_company, col_exp_period, col_exp_missiontitle, col_exp_missionsummary = st.columns([1, 1, 1, 2])
            with col_exp_company:
                exp_company = st.text_input("Entreprise", key="exp_company")
            with col_exp_period:
                exp_period = st.text_input("Période", key="exp_period")
            with col_exp_missiontitle:
                exp_title = st.text_input("Mission/Projet", key="exp_title")
            with col_exp_missionsummary:
                exp_summary = st.text_area("Résumé de la mission", key="exp_summary")

            col_exp_tasks, col_chunk = st.columns([5, 1])
            with col_exp_tasks:
                exp_tasks_raw = st.text_area("Tâches (1 par ligne)", height=200, key="exp_tasks_raw")
            with col_chunk:
                chunk_size = st.number_input("Taille des groupes", min_value=1, value=1, key="exp_chunk")

            if st.button("Ajouter l'expérience"):
                tasks = [t.strip() for t in exp_tasks_raw.split("\n") if t.strip()]
                st.session_state.experiences.append({
                    "company": exp_company,
                    "period": exp_period,
                    "title": exp_title,
                    "summary": exp_summary,
                    "tasks": cls_cv_helpfunctions.fn_chunk_list(tasks, chunk_size)
                })
                st.rerun()

        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)
        st.markdown("""<div style="border-top: 1px solid blue; margin-top: 1px; margin-bottom: 1px;"></div>""", unsafe_allow_html=True,)

        str_title_added_experiences =f"📁 Expériences professionnelles ajoutées"
        st.markdown(
            f"""<h4 style='background-color: rgb(220,240,210); font-weight: bold; color: blue; padding: 5px; border-radius: 5px;
            font-family: Cambria; text-align: center;'>{str_title_added_experiences}</h2>""",
            unsafe_allow_html=True)

        # Display added experiences
        for idx, exp in enumerate(st.session_state.experiences):
            with st.expander(f"{idx+1}- {exp['title']} @ {exp['company']} ({exp['period']})"):
                col_company, col_period, col_projecttitle, col_summary = st.columns([1, 1, 1, 2])
                with col_company:
                    company = st.text_input("Entreprise", exp["company"], key=f"comp_{idx}")
                with col_period:
                    period = st.text_input("Période", exp["period"], key=f"per_{idx}")
                with col_projecttitle:
                    title = st.text_input("Mission", exp["title"], key=f"title_{idx}")
                with col_summary:
                    summary = st.text_area("Résumé", exp["summary"], key=f"sum_{idx}")
                raw_tasks = "\n".join([item for chunk in exp["tasks"] for item in chunk])
                col_tasks, col_grpsize = st.columns([5, 1])
                with col_tasks:
                    tasks_raw = st.text_area("Tâches réalisées", raw_tasks, height=200, key=f"task_{idx}")
                with col_grpsize:
                    chunk_size = st.number_input("Grouper les tâches par groupe de", 1, value=5, key=f"chunk_{idx}")
                col1, col2 = st.columns([1, 1])
                with col1:
                    if st.button("💾 Mettre à jour", key=f"update_{idx}"):
                        tasks = [t.strip() for t in tasks_raw.split("\n") if t.strip()]
                        st.session_state.experiences[idx] = {
                            "title": title, "company": company, "period": period,
                            "summary": summary,
                            "tasks": cls_cv_helpfunctions.fn_chunk_list(tasks, chunk_size)
                        }
                        st.rerun()
                with col2:
                    if st.button("🗑️ Supprimer", key=f"delete_{idx}"):
                        st.session_state.experiences.pop(idx)
                        st.rerun()

        # Import/export block
        with st.expander("📤 Exporter / Importer le formulaire"):
            str_logo_filename = "Company Logo.jpg"
            str_logo_path = os.path.join(settings.MEDIA_ROOT, str_logo_filename)
            company_logo_base64 = cls_cv_helpfunctions.fn_load_logo_base64(str_logo_path)

            data_export = {
                "str_Initials": str_Initials,
                "str_Tjm": str_Tjm,
                "str_speciality": str_speciality,
                "int_Years_of_experience": int_Years_of_experience,
                "str_functional_skills_summary": str_functional_skills_summary,
                "str_functional_skills": str_functional_skills,
                "str_technical_skills_summary": str_technical_skills_summary,
                "str_technical_skills": str_technical_skills,
                "str_education": str_education,
                "str_certificates": str_certificates,
                "languages": languages,
                "experiences": st.session_state.experiences,
                "company_logo_base64": company_logo_base64,
            }

            # Determine "an" vs "ans"
            years_suffix = "an" if int_Years_of_experience == 1 else "ans"

            # Sanitize inputs
            clean_initials = cls_cv_helpfunctions.fn_sanitize_filename_component(str_Initials)
            clean_speciality = cls_cv_helpfunctions.fn_sanitize_filename_component(str_speciality)
            str_timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H%M%S")

            # Construct filenames
            str_json_filename = f"CV_{clean_initials}--{clean_speciality}--{int_Years_of_experience} {years_suffix}__V{str_timestamp}.json"
            str_excel_filename = f"CV_{clean_initials}--{clean_speciality}--{int_Years_of_experience} {years_suffix}__V{str_timestamp}.xlsx"

            col_json1, col_excel1 = st.columns(2)
            with col_json1:
                st.download_button("📥 Exporter JSON", cls_cv_helpfunctions.fn_export_json(data_export), file_name=str_json_filename)
            with col_excel1:
                st.download_button("📊 Exporter Excel", cls_cv_helpfunctions.fn_export_excel(data_export), file_name=str_excel_filename)
            
            col_json2, col_excel2 = st.columns(2)
            with col_json2:
                json_file = st.file_uploader("📤 Importer CV JSON", type=["json"], key="json_upload")
            with col_excel2:
                excel_file = st.file_uploader("📤 Importer CV Excel", type=["xlsx"], key="excel_upload")

            if json_file and not st.session_state.json_loaded:
                restored = cls_cv_helpfunctions.fn_import_json(json_file)
                if restored:
                    for key, value in restored.items():
                        if key != "experiences":
                            st.session_state[key] = value
                    st.session_state.experiences = restored.get("experiences", [])
                    st.session_state.json_loaded = True
                    st.success("Données JSON chargées avec succès.")
                    st.rerun()

            if excel_file and not st.session_state.excel_loaded:
                restored = cls_cv_helpfunctions.fn_import_excel(excel_file)
                if restored:
                    for key, value in restored.items():
                        if key != "experiences":
                            st.session_state[key] = value
                    st.session_state.experiences = restored.get("experiences", [])
                    st.session_state.excel_loaded = True
                    st.success("Données Excel chargées avec succès.")
                    st.rerun()

            if not json_file:
                st.session_state.json_loaded = False
            if not excel_file:
                st.session_state.excel_loaded = False

        # Final data for export/preview
        data_export["experiences"] = st.session_state.experiences
        template_choices = ["cv_template_01.html", "cv_template_02.html", "cv_template_03.html"]
        selected_template = st.selectbox("Modèle de CV", template_choices)

        pdf_to_display = None  # variable to store PDF content for display

        col_btn_display, col_btn_generatepdf = st.columns(2)

        with col_btn_display:
            if st.button("Afficher le CV"):
                pdf = cls_CV_generator.fn_generate_cv_pdf(data_export, selected_template)
                pdf_to_display = pdf.read()  # save pdf bytes for display
                pdf.close()

        with col_btn_generatepdf:
            if st.button("Générer le fichier PDF"):
                pdf = cls_CV_generator.fn_generate_cv_pdf(data_export, selected_template)
                str_initials = data_export.get("str_Initials", "XX")  # Default value in case key is missing
                str_speciality = data_export.get("str_speciality", "General")  
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H%M%S")
                pdf_filename = f"CV_{str_initials}-{str_speciality}__V{timestamp}.pdf"
                st.download_button("Télécharger le CV (PDF)", pdf, file_name=pdf_filename, mime="application/pdf")

        # Display PDF **below** columns if we have PDF content
        if pdf_to_display is not None:
            base64_pdf = base64.b64encode(pdf_to_display).decode('utf-8')
            pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="800px" type="application/pdf"></iframe>'
            st.markdown(pdf_display, unsafe_allow_html=True)

