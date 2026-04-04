# AI-Powered Structural Diagnostic Report (DDR) Generator

An automated, multimodal AI pipeline that ingests structural inspection and thermal imaging PDFs to synthesize strict, engineer-grade JSON diagnostic reports. 

Built with **Python**, **Streamlit**, and the **Gemini 3 Multimodal API**, this tool automates the tedious process of cross-referencing visual damage with thermal anomalies, saving structural engineers hours of manual report writing.

---

## Key Features

* **Intelligent PDF Extraction:** Utilizes `PyMuPDF` to parse text and extract embedded images from dense inspection reports.
* **Automated Image Pre-processing:** Implements dimensional gating (filtering out tiny logos/icons) and dynamically resizes high-res photos via `Pillow` to optimize API token limits and upload speeds.
* **Multimodal Conflict Resolution:** Analyzes both text and visual data simultaneously, automatically identifying and flagging discrepancies between visual inspections and thermal heatmaps.
* **Strict JSON Enforcement:** Leverages Gemini's `response_mime_type="application/json"` and strict schema configurations to guarantee 100% machine-readable output, completely eliminating LLM parsing crashes.
* **Dynamic Image Mapping:** Intelligently maps the filenames of extracted images directly to the specific structural defects they represent within the JSON output.

---

## Tech Stack

* **Frontend:** Streamlit
* **Core Logic:** Python 3.x
* **AI/LLM:** Google Generative AI SDK (Gemini 3 Flash / Gemini 3.1 Flash Lite)
* **Document Processing:** PyMuPDF (`fitz`)
* **Image Processing:** Pillow (`PIL`)

---

## System Architecture

1. **Ingestion:** User uploads standard Inspection and Thermal PDF reports via the Streamlit UI.
2. **Parsing:** The extraction engine separates raw text from embedded images, filtering out irrelevant graphical assets.
3. **API Handshake:** Valid images are temporarily stored and uploaded to Google's File API with built-in rate-limit handling.
4. **Synthesis:** The Gemini model acts as a master structural engineer, cross-referencing the data against a strict prompt rulebook.
5. **Output:** The UI renders a clean, structured Detailed Diagnostic Report (DDR), complete with mapped evidence galleries.

---

## Dataset Acknowledgment

Special thanks to **UrbanRoof** for providing the anonymized, real-world structural inspection and thermal imaging datasets used to develop, test, and validate this pipeline. Their data was instrumental in training the prompt engineering to recognize complex real-world structural anomalies.
