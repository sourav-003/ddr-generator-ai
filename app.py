import streamlit as st
import core_logic as engine
import google.generativeai as genai
import json

st.set_page_config(page_title="DDR Generator AI", layout="wide")
st.title(" Applied AI Builder: DDR Generator")

# SYSTEM ARCHITECTURE SECTION
with st.expander(" System Architecture & Pipeline", expanded=True):
    st.markdown("""
    **Pipeline:** 1. Input → 2. Extraction (PyMuPDF Filter) → 3. Processing (File API) → 4. Reasoning (Gemini 2.5) → 5. Generation.
    *This system is designed to work on similar inspection reports with varying formats.*
    """)

# API Config
if "GEMINI_API_KEY" in st.secrets:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"], transport="rest")
else:
    st.error("API Key Missing"); st.stop()

# UI Layout
c1, c2 = st.columns(2)
with c1: insp_file = st.file_uploader("Upload Inspection", type="pdf")
with c2: therm_file = st.file_uploader("Upload Thermal", type="pdf")

if st.button("Generate Final DDR", type="primary"):
    if insp_file and therm_file:
        with st.spinner("Processing..."):
            # Call Logic from core_logic.py
            i_txt, i_img = engine.extract_pdf_content(insp_file, "insp")
            t_txt, t_img = engine.extract_pdf_content(therm_file, "therm")
            all_imgs = {**i_img, **t_img}
            
            g_files = engine.upload_to_gemini(all_imgs)
            report = engine.generate_report(i_txt, t_txt, g_files)
            
            # RENDER REPORT
            st.header("Detailed Diagnostic Report")
            st.subheader("1. Summary")
            st.write(report.get("Property_Issue_Summary", "Not Available"))
            
            st.subheader("2. Observations")
            for obs in report.get("Area_wise_Observations", []):
                with st.expander(f" {obs.get('Area')}", expanded=True):
                    st.write(obs.get("Observation"))
                    st.caption(f"Source: {obs.get('Source_Data')}")
                    
                    # Embed Images
                    img_refs = obs.get("Relevant_Image_Filenames", [])
                    if img_refs:
                        cols = st.columns(len(img_refs))
                        for i, name in enumerate(img_refs):
                            if name in all_imgs:
                                cols[i].image(all_imgs[name], caption=f"📷 {name}")
            
            st.subheader("3. Probable Root Cause")
            st.write(report.get("Probable_Root_Cause"))
            
            st.divider()
            st.download_button("Download JSON", data=json.dumps(report), file_name="report.json")
    else:
        st.warning("Please upload both files.")