import streamlit as st
import google.generativeai as genai

def setup_environment():
    st.set_page_config(page_title="DDR Generator AI", layout="wide")
    
    if "GEMINI_API_KEY" in st.secrets:
        genai.configure(api_key=st.secrets["GEMINI_API_KEY"], transport="rest")
    else:
        st.error(" Please add your GEMINI_API_KEY to the .streamlit/secrets.toml file.")
        st.stop()