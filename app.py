# ===============================
# IMPORT LIBRARIES
# ===============================

import streamlit as st              # for web app UI
import pandas as pd                 # for Excel/data handling
import numpy as np                  # for numeric operations
import requests                     # for OCR API and URL reading
from bs4 import BeautifulSoup       # for website scraping
from pypdf import PdfReader         # for reading PDFs


# ===============================
# PAGE SETTINGS
# ===============================

st.set_page_config(
    page_title="MultiDoc AI Chatbot",
    page_icon="🤖",
    layout="wide"
)


# ===============================
# CUSTOM CSS FOR BETTER UI
# ===============================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #eef4ff 0%, #f8fbff 50%, #eefaf6 100%);
}

.main-title {
    font-size: 2.5rem;
    font-weight: 800;
    color: #173b7a;
    margin-bottom: 0.2rem;
}

.sub-title {
    font-size: 1.05rem;
    color: #4b5563;
    margin-bottom: 1.2rem;
}

.card {
    background: white;
    padding: 18px 20px;
    border-radius: 18px;
    box-shadow: 0 8px 24px rgba(31, 59, 122, 0.08);
    border: 1px solid #e5edff;
    margin-bottom: 16px;
}

.metric-card {
    background: linear-gradient(135deg, #ffffff 0%, #f4f8ff 100%);
    padding: 16px;
    border-radius: 16px;
    border: 1px solid #dbeafe;
    box-shadow: 0 6px 18px rgba(59, 130, 246, 0.08);
    text-align: center;
}

.metric-title {
    color: #6b7280;
    font-size: 0.9rem;
    margin-bottom: 6px;
}

.metric-value {
    color: #1d4ed8;
    font-size: 1.35rem;
    font-weight: 700;
}

.stButton > button {
    background: linear-gradient(90deg, #2563eb, #4f46e5);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.65rem 1rem;
    font-weight: 700;
    width: 100%;
}

.stDownloadButton > button {
    background: linear-gradient(90deg, #10b981, #059669);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.65rem 1rem;
    font-weight: 700;
    width: 100%;
}

div[data-testid="stFileUploader"] {
    background: white;
    border-radius: 18px;
    border: 1px solid #dbeafe;
    padding: 14px;
    box-shadow: 0 8px 24px rgba(31, 59, 122, 0.05);
}

div[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #173b7a 0%, #1e40af 100%);
}

div[data-testid="stSidebar"] * {
    color: white !important;
}

.section-title {
    color: #173b7a;
    font-size: 1.2rem;
    font-weight: 700;
    margin-top: 0.5rem;
    margin-bottom: 0.8rem;
}

.small-note {
    color: #6b7280;
    font-size: 0.92rem;
}
</style>
""", unsafe_allow_html=True)


# ===============================
# APP TITLE
# ===============================

st.markdown('<div class="main-title">🤖 MultiDoc AI Insight Chatbot</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Upload PDF, Image, Excel, or enter a URL to extract data, see insights, and chat with your content.</div>', unsafe_allow_html=True)


# ===============================
# PDF FUNCTION
# ===============================

def read_pdf(file):
    """
    Reads PDF and extracts text from all pages
    """
    try:
        reader = PdfReader(file)
        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return text.strip()

    except Exception as e:
        return f"Error reading PDF: {e}"


# ===============================
# IMAGE OCR FUNCTION
# ===============================

def read_image(file):
    """
    Sends image to OCR API and extracts text
    """
    try:
        url = "https://api.ocr.space/parse/image"

        response = requests.post(
            url,
            files={"file": file},
            data={
                "apikey": "helloworld",
                "language": "eng"
            },
            timeout=30
        )

        result = response.json()

        if result.get("IsErroredOnProcessing"):
            return "OCR API could not process the image"

        parsed_results = result.get("ParsedResults")
        if not parsed_results:
            return "No text found in image"

        text = parsed_results[0].get("ParsedText", "").strip()
        return text if text else "No text found in image"

    except Exception as e:
        return f"Image OCR Error: {e}"


# ===============================
# EXCEL FUNCTION WITH INSIGHTS
# ===============================

def analyze_excel(file):
    """
    Reads Excel and creates human-readable insights
    """
    try:
        df = pd.read_excel(file)
        insights = []

        # basic dataset info
        insights.append(f"Dataset contains {df.shape[0]} rows and {df.shape[1]} columns.")
        insights.append(f"Columns available: {', '.join(df.columns.astype(str))}.")

        # missing values
        total_missing = int(df.isnull().sum().sum())
        if total_missing == 0:
            insights.append("No missing values found in the dataset.")
        else:
            insights.append(f"Dataset has {total_missing} missing values in total.")

        # numeric column analysis
        numeric_cols = df.select_dtypes(include=np.number).columns

        if len(numeric_cols) > 0:
            insights.append(f"Found {len(numeric_cols)} numeric column(s): {', '.join(numeric_cols)}.")

            for col in numeric_cols:
                insights.append(
                    f"For {col}, average is {round(df[col].mean(), 2)}, "
                    f"maximum is {df[col].max()}, and minimum is {df[col].min()}."
                )

            # simple trend on first numeric column
            first_col = numeric_cols[0]
            if len(df[first_col]) >= 2:
                if df[first_col].iloc[-1] > df[first_col].iloc[0]:
                    insights.append(f"{first_col} shows an increasing trend from first record to last record.")
                elif df[first_col].iloc[-1] < df[first_col].iloc[0]:
                    insights.append(f"{first_col} shows a decreasing trend from first record to last record.")
                else:
                    insights.append(f"{first_col} remains stable from first record to last record.")
        else:
            insights.append("No numeric columns found, so chart and trend analysis are limited.")

        return df, insights

    except Exception as e:
        return None, [f"Excel Error: {e}"]


# ===============================
# URL FUNCTION
# ===============================

def read_url(url):
    """
    Extracts readable text from a website
    """
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=20)

        soup = BeautifulSoup(response.text, "html.parser")

        paragraphs = soup.find_all("p")
        text = " ".join([p.get_text(" ", strip=True) for p in paragraphs])

        if not text.strip():
            text = soup.get_text(" ", strip=True)

        return text[:5000]

    except Exception as e:
        return f"Error reading URL: {e}"


# ===============================
# JSON PREVIEW FUNCTION
# ===============================

def convert_to_json(text):
    """
    Creates preview and text length JSON
    """
    return {
        "preview": text[:300],
        "length": len(text)
    }


# ===============================
# SIMPLE CHATBOT FUNCTION
# ===============================

def chatbot_logic(text, query):
    """
    Basic text chatbot for summary, keywords, length
    """
    text_lower = text.lower()
    query_lower = query.lower()

    if "summary" in query_lower:
        return text[:500] if text else "No text available"

    elif "keywords" in query_lower:
        words = [w.strip(".,!?()[]{}:;\"'") for w in text_lower.split()]
        words = [w for w in words if len(w) > 3]
        unique_words = list(dict.fromkeys(words))
        return ", ".join(unique_words[:20]) if unique_words else "No keywords found"

    elif "length" in query_lower:
        return f"Total characters: {len(text)}"

    else:
        return "Try these queries: summary / keywords / length"


# ===============================
# SIDEBAR
# ===============================

st.sidebar.title("📌 Input Options")
option = st.sidebar.radio("Choose Input Type", ["Upload File", "Enter URL"])

st.sidebar.markdown("---")
st.sidebar.markdown("### Supported Formats")
st.sidebar.markdown("- PDF")
st.sidebar.markdown("- PNG / JPG / JPEG")
st.sidebar.markdown("- Excel (.xlsx)")
st.sidebar.markdown("- Website URL")

text_data = ""


# ===============================
# FILE UPLOAD SECTION
# ===============================

if option == "Upload File":
    uploaded_file = st.file_uploader(
        "Upload PDF / Image / Excel",
        type=["pdf", "png", "jpg", "jpeg", "xlsx"]
    )

    if uploaded_file:
        file_type = uploaded_file.name.split(".")[-1].lower()

        # ---------------- PDF UI ----------------
        if file_type == "pdf":
            text_data = read_pdf(uploaded_file)
            st.success("PDF Loaded Successfully ✅")

            col1, col2 = st.columns([1.2, 1])

            with col1:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown('<div class="section-title">📄 Extracted JSON</div>', unsafe_allow_html=True)
                st.json(convert_to_json(text_data))
                st.markdown('</div>', unsafe_allow_html=True)

            with col2:
                st.markdown(
                    f'<div class="metric-card"><div class="metric-title">Characters</div><div class="metric-value">{len(text_data)}</div></div>',
                    unsafe_allow_html=True
                )

        # ---------------- IMAGE UI ----------------
        elif file_type in ["png", "jpg", "jpeg"]:
            st.success("Image Loaded Successfully ✅")

            col1, col2 = st.columns([1, 1.15])

            with col1:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown('<div class="section-title">🖼 Uploaded Image</div>', unsafe_allow_html=True)
                st.image(uploaded_file, use_container_width=True)
                st.markdown('<div class="small-note">The system sends this image to OCR API to extract text.</div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            text_data = read_image(uploaded_file)

            with col2:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown('<div class="section-title">🔍 Extracted Text</div>', unsafe_allow_html=True)
                st.text_area("OCR Output", text_data, height=260)
                st.markdown('</div>', unsafe_allow_html=True)

                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown('<div class="section-title">🧾 Extracted JSON</div>', unsafe_allow_html=True)
                st.json(convert_to_json(text_data))
                st.markdown('</div>', unsafe_allow_html=True)

        # ---------------- EXCEL UI ----------------
        elif file_type == "xlsx":
            df, insights = analyze_excel(uploaded_file)

            if df is not None:
                st.success("Excel Loaded Successfully ✅")

                # top metric cards
                m1, m2, m3 = st.columns(3)
                with m1:
                    st.markdown(
                        f'<div class="metric-card"><div class="metric-title">Rows</div><div class="metric-value">{df.shape[0]}</div></div>',
                        unsafe_allow_html=True
                    )
                with m2:
                    st.markdown(
                        f'<div class="metric-card"><div class="metric-title">Columns</div><div class="metric-value">{df.shape[1]}</div></div>',
                        unsafe_allow_html=True
                    )
                with m3:
                    numeric_count = len(df.select_dtypes(include=np.number).columns)
                    st.markdown(
                        f'<div class="metric-card"><div class="metric-title">Numeric Columns</div><div class="metric-value">{numeric_count}</div></div>',
                        unsafe_allow_html=True
                    )

                left, right = st.columns([1.2, 1])

                with left:
                    st.markdown('<div class="card">', unsafe_allow_html=True)
                    st.markdown('<div class="section-title">📊 Data Preview</div>', unsafe_allow_html=True)
                    st.dataframe(df.head(10), use_container_width=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                with right:
                    st.markdown('<div class="card">', unsafe_allow_html=True)
                    st.markdown('<div class="section-title">💡 Excel Insights</div>', unsafe_allow_html=True)

                    # show insights instead of raw summary
                    for insight in insights:
                        st.success(insight)

                    st.markdown('</div>', unsafe_allow_html=True)

                # chart area
                numeric_cols = df.select_dtypes(include=np.number).columns

                if len(numeric_cols) > 0:
                    st.markdown('<div class="card">', unsafe_allow_html=True)
                    st.markdown('<div class="section-title">📉 Interactive Chart Area</div>', unsafe_allow_html=True)

                    selected_cols = st.multiselect(
                        "Select numeric columns for chart",
                        options=list(numeric_cols),
                        default=list(numeric_cols[:1])
                    )

                    chart_type = st.selectbox(
                        "Select chart type",
                        ["Line Chart", "Bar Chart"]
                    )

                    if selected_cols:
                        chart_df = df[selected_cols]

                        if chart_type == "Line Chart":
                            st.line_chart(chart_df, use_container_width=True)
                        else:
                            st.bar_chart(chart_df, use_container_width=True)

                        st.info(
                            f"This chart shows trends for {', '.join(selected_cols)}. "
                            f"It helps compare values and understand data patterns."
                        )
                    else:
                        st.warning("Please select at least one numeric column.")

                    st.markdown('</div>', unsafe_allow_html=True)

                    # one-column detailed insight
                    stats_col = st.selectbox(
                        "Select one numeric column for quick metrics",
                        options=list(numeric_cols)
                    )

                    st.markdown('<div class="card">', unsafe_allow_html=True)
                    st.markdown('<div class="section-title">📈 Column Insights</div>', unsafe_allow_html=True)

                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.markdown(
                            f'<div class="metric-card"><div class="metric-title">Average</div><div class="metric-value">{round(df[stats_col].mean(), 2)}</div></div>',
                            unsafe_allow_html=True
                        )
                    with c2:
                        st.markdown(
                            f'<div class="metric-card"><div class="metric-title">Maximum</div><div class="metric-value">{round(df[stats_col].max(), 2)}</div></div>',
                            unsafe_allow_html=True
                        )
                    with c3:
                        st.markdown(
                            f'<div class="metric-card"><div class="metric-title">Minimum</div><div class="metric-value">{round(df[stats_col].min(), 2)}</div></div>',
                            unsafe_allow_html=True
                        )

                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.warning("No numeric columns available for chart.")

                # convert dataframe to text so chatbot can use it
                text_data = df.to_string()
            else:
                st.error(insights[0])


# ===============================
# URL INPUT SECTION
# ===============================

else:
    url = st.text_input("Enter Website URL")

    if url:
        text_data = read_url(url)
        st.success("URL Loaded Successfully ✅")

        c1, c2 = st.columns([1.2, 1])

        with c1:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">🌐 Extracted JSON</div>', unsafe_allow_html=True)
            st.json(convert_to_json(text_data))
            st.markdown('</div>', unsafe_allow_html=True)

        with c2:
            st.markdown(
                f'<div class="metric-card"><div class="metric-title">Characters</div><div class="metric-value">{len(text_data)}</div></div>',
                unsafe_allow_html=True
            )


# ===============================
# CHAT SECTION
# ===============================

if text_data:
    st.markdown("## 💬 Chat with your Data")

    st.markdown('<div class="card">', unsafe_allow_html=True)
    query = st.text_input("Ask: summary / keywords / length")

    a, b = st.columns([2, 1])

    with a:
        if st.button("🚀 Get Answer"):
            response = chatbot_logic(text_data, query)
            st.markdown("### 🤖 Response")
            st.success(response)

    with b:
        st.download_button(
            "📥 Download Data",
            data=text_data,
            file_name="output.txt",
            mime="text/plain"
        )

    st.markdown('</div>', unsafe_allow_html=True)

else:
    st.info("Upload a file or enter a URL to start.")


# ===============================
# FOOTER
# ===============================

st.markdown("---")
st.caption("✨ Built with Streamlit | MultiDoc AI Chatbot")