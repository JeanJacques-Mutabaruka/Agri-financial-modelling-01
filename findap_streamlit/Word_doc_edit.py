import streamlit as st
import pandas as pd
from docx import Document

# Function to replace a single placeholder and preserve formatting
# def replace_placeholder_with_list_preserving_formatting(doc, placeholder, texts):
#     for paragraph in doc.paragraphs:
#         if placeholder in paragraph.text:
#             for run in paragraph.runs:  # Loop through runs to find the placeholder
#                 if placeholder in run.text:
#                     # Get the formatting of the placeholder
#                     font = run.font
#                     style = paragraph.style
                    
#                     # Replace the placeholder text while keeping the formatting
#                     run.text = ""  # Clear the placeholder text
#                     for text in texts:
#                         new_run = paragraph.add_run(text)  # Add each text
#                         # new_run.add_break()  # Add a line break
#                         paragraph.add_run("\n")
                        
#                         # Apply the same font and style to the new text
#                         new_run.font.name = font.name
#                         new_run.font.size = font.size
#                         new_run.font.bold = font.bold
#                         new_run.font.italic = font.italic
#                     return True
#     return False  # Return False if the placeholder is not found

def replace_placeholder_with_list_preserving_formatting(doc, placeholder, texts):
    for paragraph in doc.paragraphs:
        if placeholder in paragraph.text:
            for run in paragraph.runs:
                if placeholder in run.text:
                    # Clear the placeholder text
                    run.text = ""

                    # Combine texts with a line-break character
                    combined_text = "\u000A".join(texts)
                    new_run = paragraph.add_run(combined_text)

                    # Apply formatting to the new run
                    new_run.font.name = run.font.name
                    new_run.font.size = run.font.size
                    new_run.font.bold = run.font.bold
                    new_run.font.italic = run.font.italic
                    return True
    return False

# Function to process Excel data
def extract_texts_from_excel(file):
    # Load the Excel file using pandas
    df = pd.read_excel(file)
    return df["Texts"].tolist()  # Convert the "Texts" column to a list

def fn_edit_word_file(word_file, excel_file):
    # Load the Word document
    doc = Document(word_file)
    
    # Extract data from the Excel file
    texts = extract_texts_from_excel(excel_file)
    
    # Define the placeholder in the Word document
    placeholder = "{{Placeholder_001}}"  # Replace with the actual placeholder in your template
    
    # Replace the placeholder with the list of texts while preserving formatting
    success = replace_placeholder_with_list_preserving_formatting(doc, placeholder, texts)
    
    # Provide feedback if the placeholder was not found
    if not success:
        st.warning(f"Placeholder '{placeholder}' not found in the document.")
    
    # Save the edited document
    edited_file = "edited_document_with_excel_data.docx"
    doc.save(edited_file)
    
    return edited_file

def fn_process_wordfile():
    st.title("Word Document Editor - Use Excel Data")
    st.write("Upload a Word file with a single placeholder and an Excel file with texts to insert!")

    word_file = st.file_uploader("Upload a Word file", type=["docx"])
    excel_file = st.file_uploader("Upload an Excel file", type=["xlsx"])

    if word_file and excel_file:
        st.write("Files uploaded successfully.")
        
        # Edit the Word file using data from the Excel file
        edited_file = fn_edit_word_file(word_file, excel_file)
        
        # Provide a download link
        with open(edited_file, "rb") as file:
            st.download_button(
                label="Download Edited Document",
                data=file,
                file_name=edited_file,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

