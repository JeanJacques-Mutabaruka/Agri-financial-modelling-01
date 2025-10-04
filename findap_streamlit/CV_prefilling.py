import pdfplumber
import openai
import streamlit as st
import json
import os
import datetime
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
# Try getting the key from Streamlit Secrets first
api_key = st.secrets.get("OPENAI_API_KEY")

# If not found, try loading from .env
if not api_key:
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")

# Raise an error if still not set
if not api_key:
    raise ValueError("OPENAI_API_KEY not found in Streamlit secrets or .env file")

# Initialize OpenAI client
client = OpenAI(api_key=api_key)

class cls_cv_prefilling:

    @staticmethod
    def fn_extract_text_from_pdf(uploaded_file) -> str:
        """Extract raw text from a PDF file using pdfplumber"""
        try:
            with pdfplumber.open(uploaded_file) as pdf:
                text = "\n".join([page.extract_text() for page in pdf.pages if page.extract_text()])
            return text
        except Exception as e:
            st.error(f"Erreur lors de la lecture du PDF : {e}")
            return ""

    @staticmethod
    def fn_generate_structured_prompt(cv_text: str) -> str:
        """Return the prompt to send to GPT for structured extraction"""
        prompt = f"""
You are a helpful assistant that extracts structured data from French CVs. 
Given the resume text below, output the result as a JSON dictionary with these fields:

A. Informations Générales :
- str_Initials : "Jean DUPONT"
- str_speciality : "DATA ENGINEER"
- int_Years_of_experience : 7
- str_education : "MSc Informatique : Université Paris-Saclay (2018)"
- str_certificates : "Scrum Master : Certification Agile (2022)"
- languages : "Français : C2\nAnglais : B2"

B. Compétences Fonctionnelles :
- str_functional_skills_summary : résumé de 200 caractères maximum
- str_functional_skills : Liste séparée par retour à la ligne de type : "Analyse fonctionnelle: gestion de processus métiers"

C. Compétences Techniques :
- str_technical_skills_summary : résumé de 200 caractères maximum
- str_technical_skills : Liste séparée par retour à la ligne de type : "Python: scripting, data pipelines"

Return a **valid JSON dictionary** with exactly those keys.

Resume text:
---
{cv_text}
---
"""
        return prompt

    @staticmethod
    def fn_send_to_gpt(prompt: str) -> dict:
        """Send the prompt to OpenAI GPT and parse the response with fallback to GPT-3.5"""
        preferred_model = os.getenv("PREFERRED_MODEL", "gpt-4")

        try:
            response = client.chat.completions.create(
                model=preferred_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
            )
            content = response.choices[0].message.content
            return json.loads(content)

        except Exception as e:
            st.warning(f"{preferred_model} failed: {e}")
            st.info("⏳ Retrying with GPT-3.5-turbo...")

            try:
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.2,
                )
                content = response.choices[0].message.content
                return json.loads(content)
            except Exception as e2:
                st.error(f"Échec avec GPT-3.5 également : {e2}")
                return {}

    @staticmethod
    def fn_apply_prefill_to_session(data: dict):
        """Store parsed data into Streamlit session state"""
        expected_keys = [
            "str_Initials", "str_speciality", "int_Years_of_experience",
            "str_education", "str_certificates", "languages",
            "str_functional_skills_summary", "str_functional_skills",
            "str_technical_skills_summary", "str_technical_skills"
        ]

        print('MY DATA at {} are = {}'.format(datetime.datetime.now().strftime("%Y-%m-%d %H%M%S"),data))
        for key in expected_keys:
            if key in data:
                st.session_state[key] = data[key]

        st.success("✅ Le formulaire a été pré-rempli automatiquement.")
