# 🤖 MultiDoc AI Insight Chatbot

A smart AI-powered chatbot that can process and analyze multiple data formats such as PDF, Images, Excel files, and URLs to generate meaningful insights.

---

## 🚀 Features

- 📄 Extract text from PDF files
- 🖼 Extract text from images using OCR API
- 📊 Analyze Excel files with insights and charts
- 🌐 Extract content from websites (URLs)
- 🤖 Chatbot for querying data (summary, keywords, length)
- 📥 Download processed data

---

## 🧠 How It Works

1. User uploads a file or enters a URL
2. System detects file type
3. Extracts text/data using appropriate method:
   - PDF → PyPDF
   - Image → OCR API
   - Excel → Pandas
   - URL → BeautifulSoup
4. Converts data into insights
5. Chatbot answers user queries

---

## 🛠 Tech Stack

- Python
- Streamlit (UI)
- Pandas & NumPy (Data Analysis)
- BeautifulSoup (Web Scraping)
- PyPDF (PDF Processing)
- OCR API (Image Text Extraction)

---

## 📂 Project Structure
