import streamlit as st
import json

def render_header():
    """Renders the main title and system architecture expander."""
    st.title("Applied AI Builder: DDR Generator")

    with st.expander("How this AI System Works (System Architecture)", expanded=True):
        st.markdown("""
        **Pipeline Explanation:**
        1. **Input:** System ingests raw PDF files (Inspection and Thermal reports).
        2. **Extraction:** PyMuPDF applies dimensional filters to isolate core photos from background PDF noise.
        3. **Processing:** Images are securely uploaded via Gemini File API; text and cloud references are passed to Gemini 2.5 Flash.
        4. **Reasoning:** A strict prompt enforces logical conflict resolution, source traceability, and summarizes thermal data.
        5. **Output:** The application outputs a strictly formatted JSON DDR, physically embedding images into the report.
        
        *This system is designed to work on similar inspection reports with varying formats.*
        """)

def render_final_report(report_json, all_images):
    """Renders the generated JSON report into a readable UI."""
    st.success("Report Generated!")
    st.header("Detailed Diagnostic Report")
            
    st.subheader("1. Property Issue Summary")
    st.write(report_json.get("Property_Issue_Summary", "Not Available"))
            
    st.subheader("2. Area-wise Observations")
    for obs in report_json.get("Area_wise_Observations", []):
        with st.expander(f"{obs.get('Area', 'Unknown Area')}", expanded=True):
            st.write(f"**Observation:** {obs.get('Observation', 'Not Available')}")
            st.caption(f"**Data Sources:** {obs.get('Source_Data', 'Not Available')}")
                    
            # Embedding Actual Images
            img_refs = obs.get("Relevant_Image_Filenames", [])
            if not img_refs:
                st.info("Image Not Available")
            else:
                cols = st.columns(len(img_refs))
                for i, name in enumerate(img_refs):
                    if name in all_images:
                        cols[i].image(all_images[name], caption=name, use_container_width=True)

    st.subheader("3. Probable Root Cause")
    st.write(report_json.get("Probable_Root_Cause", "Not Available"))
            
    st.subheader("4. Severity Assessment")
    st.write(report_json.get("Severity_Assessment", "Not Available"))
            
    st.subheader("5. Recommended Actions")
    for action in report_json.get("Recommended_Actions", []):
        st.markdown(f"- {action}")
    
    st.subheader("6. Additional Notes")
    st.write(report_json.get("Additional_Notes", "Not Available"))
                
    st.subheader("7. Missing or Unclear Information")
    st.write(report_json.get("Missing_or_Unclear_Information", "Not Available"))
            
    # Download Button
    st.divider()
    st.download_button(
        label="Download Report (JSON)", 
        data=json.dumps(report_json, indent=4), 
        file_name="DDR_Report.json", 
        mime="application/json"
    )