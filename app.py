import streamlit as st
import config
import ui
import core_logic as engine

# Setup
config.setup_environment()
ui.render_header()

# Test Options(Conflict Resolution Test)
with st.sidebar:
    st.header(" Developer Tools")
    run_stress_test = st.checkbox("Run Conflict Resolution Stress Test", help="Injects fake conflicting data to test the AI's logic rules.")

# Inputs
col1, col2 = st.columns(2)
with col1:
    inspection_file = st.file_uploader("Upload Inspection Report", type=["pdf"])
with col2:
    thermal_file = st.file_uploader("Upload Thermal Report", type=["pdf"])

# Execution
if st.button("Generate Final DDR", type="primary"):
    if not inspection_file or not thermal_file:
        st.error("Please upload both reports.")
    else:
        with st.spinner("Processing Documents..."):
            try:
                # Extract the real text from the PDFs
                insp_text, insp_imgs = engine.extract_pdf_content(inspection_file, "inspection")
                therm_text, therm_imgs = engine.extract_pdf_content(thermal_file, "thermal")
                all_images = {**insp_imgs, **therm_imgs}
                
                # Check for the Stress Test toggle
                if run_stress_test:
                    st.warning("**STRESS TEST MODE ACTIVE:** Overriding real text with conflicting Master Bedroom data.")
                    insp_text = "Master Bedroom: The ceiling appears completely intact. The paint is dry, and there are no visible water stains, cracks, or structural defects."
                    therm_text = "Master Bedroom: The thermal scan of the ceiling reveals a significant, irregular cold spot ranging from 12.5°C to 14.2°C. This strongly indicates severe, active moisture intrusion behind the drywall."
                
                # Upload and Generate
                gemini_files = engine.upload_images_to_gemini(all_images)
                report_json = engine.generate_ddr_report(insp_text, therm_text, gemini_files)
                
                # Render the final interface
                ui.render_final_report(report_json, all_images)
                
            except Exception as e:
                st.error("An error occurred during document processing.")
                st.exception(e)