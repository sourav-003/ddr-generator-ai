import fitz 
import google.generativeai as genai
from PIL import Image
import io
import json
import os

# EXTRACTION ENGINE 
def extract_pdf_content(uploaded_file, prefix="doc", max_images=15):
    text_content = ""
    extracted_images = {}
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        text_content += f"\n--- Page {page_num + 1} ---\n{page.get_text('text')}"
        
        if len(extracted_images) >= max_images: continue
            
        for img_index, img in enumerate(page.get_images(full=True)):
            if len(extracted_images) >= max_images: break
            base_image = doc.extract_image(img[0])
            image = Image.open(io.BytesIO(base_image["image"]))
            
            # Dimensional Filter to ignore logos/backgrounds
            if 400 < image.width < 2500 and 400 < image.height < 2500:
                image.thumbnail((800, 800), Image.Resampling.LANCZOS)
                img_name = f"{prefix}_p{page_num+1}_i{img_index}.{base_image['ext']}"
                extracted_images[img_name] = image
                
    return text_content, extracted_images

#  FILE API SERVICE 
def upload_to_gemini(all_images):
    uploaded_files = []
    if not os.path.exists("temp_uploads"): os.makedirs("temp_uploads")
        
    for name, img in all_images.items():
        path = os.path.join("temp_uploads", f"temp_{name}")
        img.save(path, format="PNG")
        uploaded_file = genai.upload_file(path=path, display_name=name)
        uploaded_files.append({"filename": name, "gemini_obj": uploaded_file})
        os.remove(path)
    return uploaded_files

#  AI REASONING SERVICE 
def generate_report(insp_text, therm_text, gemini_files):
    model = genai.GenerativeModel('gemini-2.5-flash')
    prompt = """
    RULES:
    1. MISSING DATA: Use EXACTLY "Not Available".
    2. SOURCE CLARITY: Use format "Inspection -> visual; Thermal -> moisture".
    3. ROOT CAUSE: If complex, use "likely due to multiple contributing factors".
    4. SUMMARIZE: Keep thermal temperature data concise.
    
    RETURN STRICT JSON:
    {
      "Property_Issue_Summary": "...",
      "Area_wise_Observations": [{"Area": "...", "Observation": "...", "Source_Data": "...", "Relevant_Image_Filenames": []}],
      "Probable_Root_Cause": "...",
      "Severity_Assessment": "...",
      "Recommended_Actions": ["..."],
      "Missing_or_Unclear_Information": "..."
    }
    """
    payload = [prompt, f"INSP: {insp_text}", f"THERM: {therm_text}"]
    for f in gemini_files:
        payload.extend([f"Filename: {f['filename']}", f['gemini_obj']])
        
    response = model.generate_content(payload)
    return json.loads(response.text.strip().replace("```json", "").replace("```", ""))