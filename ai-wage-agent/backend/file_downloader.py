"""
Simple Karnataka Labour + EPFO Data Downloader
---------------------------------------------

What this script does:
1. Downloads HTML pages
2. Finds PDF links automatically
3. Downloads PDFs
4. Saves all data locally

Good for:
- Hackathons
- Elasticsearch ingestion
- RAG pipelines
- OpenCrawler alternatives

Install:
pip install requests beautifulsoup4 lxml

Run:
python downloader.py
"""

import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# ============================================
# CONFIG
# ============================================

URLS = [
    "https://karmikaspandana.karnataka.gov.in/62/minimum-wages-rates-for-the-year-2025-26/en",
"https://labour.karnataka.gov.in/en",
"https://labour.karnataka.gov.in/33/labour-social-security-and-welfare-schemes/en",
"https://labour.karnataka.gov.in/47/rules-and-regulations/en",
"https://labour.karnataka.gov.in/notification/en",
"https://klwb.karnataka.gov.in/english",
"https://www.epfindia.gov.in/site_en/",
"https://www.epfindia.gov.in/site_en/faqs.php",
"https://www.epfindia.gov.in/site_en/pension.php",
"https://www.esic.gov.in",
"https://www.esic.gov.in/benefits",
"https://www.esic.gov.in/medical-care",
"https://www.indiacode.nic.in",
"https://labour.gov.in",
"https://labour.gov.in/acts-and-rules",
"https://eshram.gov.in",
"https://eshram.gov.in/faqs",
"https://karbwwb.karnataka.gov.in",
"https://karbwwb.karnataka.gov.in/info-2/Schemes/en",
"https://sevasindhu.karnataka.gov.in",
"https://pgportal.gov.in",
"https://nalsa.gov.in",
"https://kslsa.kar.nic.in",
"https://nfsa.gov.in",
"https://nfsa.gov.in/portal/ONORC",
"https://prsindia.org",
"https://www.ilo.org",
"https://karmikaspandana.karnataka.gov.in/62/minimum-wages-rates-for-the-year-2025-26/en",
"https://labour.karnataka.gov.in/en",
"https://labour.karnataka.gov.in/33/labour-social-security-and-welfare-schemes/en",
"https://labour.karnataka.gov.in/47/rules-and-regulations/en",
"https://klwb.karnataka.gov.in/english",
"https://www.epfindia.gov.in/site_en/",
]

DOWNLOAD_DIR = "downloaded_data"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

# ============================================
# CREATE FOLDERS
# ============================================

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

html_dir = os.path.join(DOWNLOAD_DIR, "html")
pdf_dir = os.path.join(DOWNLOAD_DIR, "pdfs")

os.makedirs(html_dir, exist_ok=True)
os.makedirs(pdf_dir, exist_ok=True)

# ============================================
# FUNCTIONS
# ============================================

def safe_filename(name):
    return "".join(c if c.isalnum() else "_" for c in name)

def download_file(url, output_path):
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)

        if response.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(response.content)

            print(f"[DOWNLOADED] {output_path}")
        else:
            print(f"[FAILED] {url} -> {response.status_code}")

    except Exception as e:
        print(f"[ERROR] {url} -> {e}")

def process_website(url):
    print(f"\nProcessing: {url}")

    try:
        response = requests.get(url, headers=HEADERS, timeout=30)

        if response.status_code != 200:
            print(f"Could not access {url}")
            return

        html_content = response.text

        # Save HTML
        html_file = os.path.join(
            html_dir,
            safe_filename(url) + ".html"
        )

        with open(html_file, "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"Saved HTML -> {html_file}")

        # Parse HTML
        soup = BeautifulSoup(html_content, "lxml")

        # Find all PDF links
        pdf_links = []

        for link in soup.find_all("a", href=True):
            href = link["href"]

            if ".pdf" in href.lower():
                full_url = urljoin(url, href)
                pdf_links.append(full_url)

        # Download PDFs
        for pdf_url in pdf_links:
            pdf_name = pdf_url.split("/")[-1]

            output_path = os.path.join(pdf_dir, pdf_name)

            download_file(pdf_url, output_path)

        print(f"Found {len(pdf_links)} PDF files")

    except Exception as e:
        print(f"Error processing {url}: {e}")

# ============================================
# MAIN
# ============================================

if __name__ == "__main__":

    print("=" * 50)
    print("KARNATAKA LABOUR DATA DOWNLOADER")
    print("=" * 50)

    for site in URLS:
        process_website(site)

    print("\nCompleted.")
