"""
PDF Labour Data Extractor Agent
--------------------------------

What this script does:
1. Reads PDFs from a folder
2. Extracts text
3. Creates structured JSON output
4. Categorizes labour topics
5. Saves output as JSON

Install:
pip install pymupdf

Run:
python3 pdf_agent.py
"""

import os
import json
import fitz  # PyMuPDF

# ============================================
# CONFIG
# ============================================

PDF_FOLDER = "downloaded_data/pdfs"
OUTPUT_FILE = "labour_data.json"

# ============================================
# CATEGORY KEYWORDS
# ============================================

CATEGORY_MAP = {
    "Minimum Wage": [
        "minimum wage",
        "daily wage",
        "monthly wage",
        "salary"
    ],
    "ESI": [
        "esi",
        "employee state insurance",
        "medical benefit"
    ],
    "PF": [
        "pf",
        "provident fund",
        "epf",
        "employee provident fund"
    ],
    "Working Hours": [
        "working hours",
        "overtime",
        "shift",
        "weekly off"
    ],
    "Safety": [
        "safety",
        "helmet",
        "protective equipment",
        "accident"
    ],
    "Complaint": [
        "complaint",
        "grievance",
        "labour officer",
        "helpline"
    ]
}

# ============================================
# HELPERS
# ============================================

def extract_text_from_pdf(pdf_path):
    text = ""

    try:
        doc = fitz.open(pdf_path)

        for page in doc:
            text += page.get_text()

        doc.close()

    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")

    return text


def detect_category(text):
    text_lower = text.lower()

    for category, keywords in CATEGORY_MAP.items():
        for keyword in keywords:
            if keyword in text_lower:
                return category

    return "General"


def clean_text(text):
    text = text.replace("\n", " ")
    text = " ".join(text.split())
    return text


def create_summary(text, max_length=300):
    return text[:max_length]


# ============================================
# MAIN AGENT
# ============================================

mock_crawler_output = []

for filename in os.listdir(PDF_FOLDER):

    if filename.lower().endswith(".pdf"):

        pdf_path = os.path.join(PDF_FOLDER, filename)

        print(f"Processing: {filename}")

        extracted_text = extract_text_from_pdf(pdf_path)

        cleaned_text = clean_text(extracted_text)

        category = detect_category(cleaned_text)

        data = {
            "url": f"local://{filename}",
            "title": filename.replace(".pdf", ""),
            "content": create_summary(cleaned_text),
            "category": category,
            "language": "English"
        }

        mock_crawler_output.append(data)

# ============================================
# SAVE JSON
# ============================================

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(mock_crawler_output, f, indent=4, ensure_ascii=False)

print("\nJSON output saved to:")
print(OUTPUT_FILE)

print("\nSample Output:")
print(json.dumps(mock_crawler_output[:2], indent=4))