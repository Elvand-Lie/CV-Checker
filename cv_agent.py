import streamlit as st
import os
from openai import OpenAI
from pypdf import PdfReader
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Configuration ---
st.set_page_config(page_title="DeepSeek CV Strategist", layout="wide")

# --- Sidebar ---
st.sidebar.title("Configuration")

# API Key handling
env_api_key = os.getenv("OPENROUTER_API_KEY")
api_key = st.sidebar.text_input(
    "OpenRouter API Key",
    value=env_api_key if env_api_key else "",
    type="password",
    help="Enter your OpenRouter API Key. It will be loaded from .env if available."
)

# Phase Selection
phase = st.sidebar.selectbox(
    "Select Operation Phase",
    ["Phase 1: ATS Gap Analysis", "Phase 2: Generate Strategic Cover Letter"]
)

st.sidebar.markdown("---")
st.sidebar.info("Powered by DeepSeek-R1 (Free) via OpenRouter")

# --- Main Area ---
st.title("The DeepSeek CV Strategist")

# Step 1: CV Upload
st.header("Step 1: The CV")
uploaded_file = st.file_uploader("Upload your CV (PDF)", type="pdf")

cv_text = ""
if uploaded_file is not None:
    try:
        reader = PdfReader(uploaded_file)
        for page in reader.pages:
            cv_text += page.extract_text() + "\n"
        st.success("CV uploaded and text extracted successfully!")
        with st.expander("View Extracted CV Text"):
            st.text(cv_text)
    except Exception as e:
        st.error(f"Error extracting text from PDF: {e}")

# Step 2: Job Description
st.header("Step 2: The Job")
job_description = st.text_area("Paste the Job Description here", height=200)

# --- Logic ---
if st.button("Run Analysis"):
    if not api_key:
        st.error("Please provide an OpenRouter API Key.")
    elif not cv_text:
        st.error("Please upload a CV.")
    elif not job_description:
        st.error("Please provide a Job Description.")
    else:
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )

        model = "tngtech/deepseek-r1t2-chimera:free"
        
        with st.spinner(f"Running {phase}..."):
            try:
                if "Phase 1" in phase:
                    prompt = f"""
                    Analyze the CV against the Job Description. Be a ruthless ATS (Applicant Tracking System). 
                    Output a 'Match Score %'. List exactly which keywords are missing. 
                    Explain why the candidate might get rejected.

                    CV TEXT:
                    {cv_text}

                    JOB DESCRIPTION:
                    {job_description}
                    """
                    
                    response = client.chat.completions.create(
                        model=model,
                        messages=[
                            {"role": "user", "content": prompt}
                        ],
                        max_tokens=3000
                    )
                    
                    result = response.choices[0].message.content
                    st.markdown("### ATS Gap Analysis Results")
                    st.markdown(result)

                elif "Phase 2" in phase:
                    prompt = f"""
                    You are a professional Ghostwriter. Write a cover letter that bridges the gaps found in the CV for this Job Description. 
                    Use a confident, senior tone. Use only facts from the CV text provided. Format as a clean letter.

                    CV TEXT:
                    {cv_text}

                    JOB DESCRIPTION:
                    {job_description}
                    """
                    
                    response = client.chat.completions.create(
                        model=model,
                        messages=[
                            {"role": "user", "content": prompt}
                        ],
                        max_tokens=3000
                    )
                    
                    cover_letter = response.choices[0].message.content
                    st.markdown("### Strategic Cover Letter")
                    st.markdown(cover_letter)
                    
                    st.download_button(
                        label="Download Cover Letter",
                        data=cover_letter,
                        file_name="Cover_Letter.txt",
                        mime="text/plain"
                    )

            except Exception as e:
                st.error(f"An error occurred: {e}")
