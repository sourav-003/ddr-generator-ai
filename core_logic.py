import fitz
import google.generativeai as genai
from PIL import Image
import io
import json
import os
import tempfile
import time

def extract_pdf_content(uploaded_file, prefix="doc", max_images=15):
    text_content = ""
    extracted_images = {}
    
    pdf_bytes = uploaded_file.read()
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    
    # Reads the entire document
    for page_num in range(len(doc)):
        page = doc[page_num]
        text_content += f"\n--- Page {page_num + 1} ---\n"
        text_content += page.get_text("text")
        
        if len(extracted_images) >= max_images:
            continue
            
        image_list = page.get_images(full=True)
        for img_index, img in enumerate(image_list):
            if len(extracted_images) >= max_images:
                break 
                
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            
            try:
                image = Image.open(io.BytesIO(image_bytes))
                
                # Filter out tiny logos 
                if image.width < 400 or image.height < 400:
                    continue 
                if image.width > 2500 or image.height > 2500:
                    continue
                
                image.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
                
                img_name = f"{prefix}_page{page_num+1}_img{img_index}.{base_image['ext']}"
                extracted_images[img_name] = image
            except:
                pass 
                
    return text_content, extracted_images

def upload_images_to_gemini(all_images):
    uploaded_gemini_files = []
    
    # Cap at 12 images to stay under the 15 RPM Free Tier limit
    limited_images = list(all_images.items())[:12]
    
    for img_name, img in limited_images:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_file:
            img.save(temp_file, format="PNG")
            temp_path = temp_file.name
        
        try:
            uploaded_file = genai.upload_file(path=temp_path, display_name=img_name)
            uploaded_gemini_files.append({
                "filename": img_name,
                "gemini_obj": uploaded_file
            })
            
            # Pause for 2.5 seconds to avoid hammering the API
            time.sleep(2.5)
            
        except Exception as e:
            print(f"Skipping {img_name} due to upload error: {e}")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
    return uploaded_gemini_files

def generate_ddr_report(inspection_text, thermal_text, gemini_files):
    model = genai.GenerativeModel('gemini-3-flash-preview')
    
    # Hardware lock the output structure
    response_schema = {
        "type": "object",
        "properties": {
            "Property_Issue_Summary": {"type": "string"},
            "Area_wise_Observations": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "Area": {"type": "string"},
                        "Observation": {"type": "string"},
                        "Source_Data": {"type": "string"},
                        "Relevant_Image_Filenames": {
                            "type": "array",
                            "items": {"type": "string"}
                        }
                    },
                    "required": ["Area", "Observation", "Source_Data", "Relevant_Image_Filenames"]
                }
            },
            "Probable_Root_Cause": {"type": "string"},
            "Severity_Assessment": {"type": "string"},
            "Recommended_Actions": {
                "type": "array",
                "items": {"type": "string"}
            },
            "Additional_Notes": {"type": "string"},
            "Missing_or_Unclear_Information": {"type": "string"}
        },
        "required": [
            "Property_Issue_Summary", "Area_wise_Observations", 
            "Probable_Root_Cause", "Severity_Assessment", 
            "Recommended_Actions", "Additional_Notes", 
            "Missing_or_Unclear_Information"
        ]
    }
    
    prompt = """
    You are an expert structural engineer. I am providing text and images from Inspection and Thermal Reports.
    Output a structured Detailed Diagnostic Report (DDR) in STRICT JSON format.
    
    RULES:
    1. MISSING DATA: Replace all "N/A", "Not sure", or blanks with EXACTLY "Not Available".
    2. CONFLICTING DATA: If information between the Inspection and Thermal reports conflicts, explicitly mention the conflict.
    3. THERMAL SUMMARIZATION: Do not list long tables of temperatures. Summarize the thermal findings.
    4. TRACEABILITY: Distinguish sources (e.g., "Inspection -> visible cracks; Thermal -> moisture detected").
    5. IMAGES: Map ALL available image filenames for a specific area to the 'Relevant_Image_Filenames' key, even if the image shows an undamaged area. Do not leave the array empty if images for that room exist.
    """
    
    payload = [prompt, "=== INSPECTION ===\n" + inspection_text, "=== THERMAL ===\n" + thermal_text, "=== IMAGES ==="]
    for item in gemini_files:
        payload.append(f"Filename: {item['filename']}")
        payload.append(item['gemini_obj'])
        
    try:
        response = model.generate_content(
            payload,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=8192,
                temperature=0.1,
                response_mime_type="application/json",
                response_schema=response_schema
            )
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Failed to parse JSON: {e}")
        return {"Property_Issue_Summary": f"Error: {str(e)}"}
