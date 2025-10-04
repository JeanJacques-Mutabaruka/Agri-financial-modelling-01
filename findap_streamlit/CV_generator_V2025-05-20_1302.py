import streamlit as st
import pandas as pd
from jinja2 import Template
from xhtml2pdf import pisa
from io import BytesIO
import os
from docx import Document  # Import python-docx

class cls_CV_generator:

    @staticmethod
    def fn_init():
        """Initialize the Streamlit page"""
        str_Pagetitle = "📈 CV/RESUME GENERATOR"
        st.markdown(f"""
            <h1 style='text-align: center; font-weight: bold; font-family: Cambria; font-size: 40px; padding: 10px; background-color: rgb(220,240,210);color:rgb(0,0,105);
            border-radius: 15px; position: sticky;'>{str_Pagetitle}</h1>
        """, unsafe_allow_html=True)

    @staticmethod
    def generate_cv_html(data, template_name):
        """Load and render the selected CV template"""
        template_path = os.path.join("findap_streamlit", "cv_templates", template_name)
        with open(template_path, "r", encoding="utf-8") as f:
            template = Template(f.read())
        return template.render(data)

    @staticmethod
    def generate_cv_pdf(data, template_name):
        """Convert HTML to PDF with improved pagination"""
        html_content = cls_CV_generator.generate_cv_html(data, template_name)
        buffer = BytesIO() 

        # Optimize PDF conversion
        pdf_options = {
            "size": "A4",
            "margin-top": "10mm",
            "margin-bottom": "10mm",
            "margin-left": "15mm",
            "margin-right": "15mm"
        }

        pisa_status = pisa.CreatePDF(html_content, dest=buffer, encoding="UTF-8", context=pdf_options)

        if pisa_status.err:
            raise RuntimeError("Error generating PDF with xhtml2pdf")

        buffer.seek(0)
        return buffer


    @staticmethod
    def generate_cv_word(data):
        """Generate Word document using python-docx"""
        doc = Document()
        doc.add_heading(data["name"], level=1)

        doc.add_heading("Poste", level=2)
        doc.add_paragraph(data["job_title"])

        doc.add_heading("Contact", level=2)
        doc.add_paragraph(data["contact"])

        sections = {
            "Compétences Fonctionnelles": data["functional_skills"],
            "Compétences Techniques": data["technical_skills"],
            "Expérience": data["experience"],
            "Formation": data["education"],
            "Langues": data["languages"]
        }

        # Adding lists properly formatted
        for section, content in sections.items():
            doc.add_heading(section, level=2)
            for item in content.replace("\r", "\n").split("\n"):
                doc.add_paragraph(f"• {item.strip()}")

        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer

    def fn_chunk_list(input_list, chunk_size):
        return [input_list[i:i + chunk_size] for i in range(0, len(input_list), chunk_size)]

    @staticmethod 
    def fn_get_CV_data():
        """Capture user input and display/generate CV"""
        cls_CV_generator.fn_init()

        name = st.text_input("Nom")
        col00,col01,col02=st.columns([1,2,2])
        with col00:
            job_title = st.text_input("Poste")
            contact = st.text_area("Contact")
        with col01:
            functional_skills_summary = st.text_area("Résumé des compétences Fonctionnelles (200 caractères)")
            functional_skills = st.text_area("Compétences Fonctionnelles (Séparées par ';')")
        with col02:
            technical_skills_summary = st.text_area("Résumé des compétences techniques (200 caractères)")
            technical_skills = st.text_area("Compétences Techniques (Séparées par ';')")

        col_exp_company,col_exp_period,col_exp_missiontitle,col_exp_missionsummary,col_exp_tasks,col_exp_tasks_chunk=st.columns([1,1,1,2,2,1])
        with col_exp_company:
            experience_company = st.text_input("Entreprise - Lieu",max_chars=500,placeholder="Nom de l'entrepsie")
        with col_exp_period:
            experience_period = st.text_input("Period: Start - End")
        with col_exp_missiontitle:
            experience_missiontitle = st.text_input("MIssion/Project")
        with col_exp_missionsummary:
            experience_missionsummary = st.text_area("MIssion/Project description")
        with col_exp_tasks:
            # experience_tasks = st.text_area("Tâches accomplies")
            experience_tasks_raw = st.text_area("Tâches accomplies")
            chunk_size = 15  # You can let user choose this too with st.slider
        with col_exp_tasks_chunk:
            chunk_size = st.number_input("Nombre de tâches par groupe",value=5)  # You can let user choose this too with st.slider
        experience_tasks_list = [task.strip() for task in experience_tasks_raw.split("\n") if task.strip()]
        experience_tasks_chunks = cls_CV_generator.fn_chunk_list(experience_tasks_list, chunk_size)

        experience = st.text_area("Expérience ")
        education = st.text_area("Formation")
        languages = st.text_area("Langues")

        data = {
            "name": name,
            "job_title": job_title,
            "contact": contact,
            "functional_skills": functional_skills,
            "technical_skills": technical_skills,
            "experience_company": experience_company,
            "experience_period": experience_period,
            "experience_missiontitle": experience_missiontitle,
            "experience_missionsummary": experience_missionsummary,
            "experience_tasks_chunks": experience_tasks_chunks, 
            "education": education,
            "languages": languages
        }

        # User selects a CV template
        template_choices = ["cv_template_01.html", "cv_template_02.html", "cv_template_03.html"]
        selected_template = st.selectbox("Select a CV Template", template_choices)

        if st.button("Display CV"):
            html_content = cls_CV_generator.generate_cv_html(data, selected_template)
            st.markdown(html_content, unsafe_allow_html=True)

        if st.button("Generate PDF"):
            pdf = cls_CV_generator.generate_cv_pdf(data, selected_template)
            st.download_button("Télécharger le CV (PDF)", pdf, file_name="CV.pdf", mime="application/pdf")

        if st.button("Generate Word"):
            word_doc = cls_CV_generator.generate_cv_word(data)
            st.download_button("Télécharger le CV (Word)", word_doc, file_name="CV.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
