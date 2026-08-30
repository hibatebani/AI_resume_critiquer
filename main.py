import io
import os

import PyPDF2
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
st.set_page_config(page_title="AI Resume critiquer", page_icon="#" , layout="centered")

st.title(" AI resume critiquer ")

st.markdown("upload your upload your resume ")

GROQ_API_KEY =os.getenv("GROQ_API_KEY")

uploaded_file = st.file_uploader("Upload your resume (PDF OR TXT )", type=["pdf","txt"])
job_role = st.text_input("Enter the job role you're taregtting (optional)")
analyze = st.button("Analyse resume ")

def extract_text_from_pdf(pdf_file):
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    text=""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n"
    
    return text 

def extract_text_from_file(uploaded_file):
   if uploaded_file.type == "application/pdf":
    return  extract_text_from_pdf(io.BytesIO(uploaded_file.read()))
   return uploaded_file.read().decode("utf-8")    
   

if analyze and uploaded_file:
    
    try:
     client = Groq(api_key=GROQ_API_KEY)
     models_list = client.models.list()
     available_models = [model.id for model in models_list.data]
     st.write("Modèles disponibles sur votre compte Groq :", available_models)
    except Exception as e:
     st.error(f"Erreur lors de la récupération des modèles : {e}")
    try:
        file_content = extract_text_from_file(uploaded_file)
        if not file_content.strip():
            st.error("file does not have any content ... ")
            st.stop()
        prompt = f"""Please analyze this resume and provide constructive feedback. 
        Focus on the following aspects:
        1. Content clarity and impact
        2. Skills presentation
        3. Experience descriptions
        4. Specific improvements for {job_role if job_role else 'general job applications'}
        
        Resume content:
        {file_content}
        
        Please provide your analysis in a clear, structured format with specific recommendations."""
        
        client = Groq(
            api_key=os.getenv("GROQ_API_KEY")
        ) 
        response = client.chat.completions.create(
            messages=[
                   {
                     "role": "user",
                     "content": prompt,
                    }
            ],
             model="openai/gpt-oss-120b",
        )

       
        st.markdown("### Analysis Results")
        st.markdown(response.choices[0].message.content)
    
    except Exception as e:
        st.error(f"An error occured: {str(e)}")