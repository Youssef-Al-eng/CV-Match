# 📄 ResumeIQ — AI-Powered Resume Ranker

> Upload a PDF resume, paste a job description, and get a comprehensive AI-powered match analysis with skill gap detection, ATS scoring, and actionable feedback — all powered by **Groq's ultra-fast inference**.

---

## ✨ Features

| Feature | Details |
|---|---|
| 📄 **PDF Parsing** | Extracts text from any text-based PDF resume |
| 🧠 **AI Analysis** | Deep semantic matching beyond keyword search |
| 📊 **Match Score** | Overall score (0–100) with sub-scores |
| 🎯 **Skill Gap Detection** | Matched, missing, and bonus skills |
| ⚡ **SHA-256 Caching** | Identical inputs reuse cached results — zero extra API calls |
| 🤖 **ATS Simulation** | Applicant Tracking System compatibility score |
| 💾 **JSON Export** | Full report download |
| 🎨 **Warm Editorial UI** | Clean, professional cream/dark design |

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Get a free Groq API key
Visit → https://console.groq.com

### 3. Run the app
```bash
streamlit run app.py
```

### 4. Open in browser
```
http://localhost:8501
```

---

## 🧩 Project Structure

```
project2_resume_ranker/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 📊 Analysis Output

The AI returns a structured report including:

- **Match Score** (0–100): Overall fit percentage
- **Hiring Recommendation**: Strong Yes / Yes / Maybe / No
- **Matched Skills**: Skills present in both resume and JD
- **Missing Skills**: Required skills absent from resume
- **Bonus Skills**: Extra skills not required but impressive
- **Sub-scores**: Experience, Education, Keyword Density, ATS
- **Strengths**: Top 3 resume strengths
- **Improvements**: Top 3 actionable suggestions
- **AI Summary**: 3–4 sentence detailed written analysis

---

## ⚡ Caching System

ResumeIQ uses **SHA-256 fingerprinting** to cache results:

```python
fingerprint = SHA256(resume_text + job_description)
```

- Same resume + same JD = instant cached result
- Different JD = new analysis
- Saves API costs on repeated analyses
- Cache persists for the browser session

---

## 🔑 Supported Models

| Model | Quality | Speed |
|---|---|---|
| Llama 3.3 70B | ⭐⭐⭐⭐⭐ | ⚡⚡⚡ |
| Llama 3.1 8B | ⭐⭐⭐ | ⚡⚡⚡⚡⚡ |
| Mixtral 8×7B | ⭐⭐⭐⭐ | ⚡⚡⚡⚡ |

*Llama 3.3 70B recommended for highest accuracy*

---

## ⚠️ PDF Requirements

- The PDF must be **text-based** (not scanned/image-only)
- Multi-page PDFs are fully supported
- Maximum recommended size: 5MB

---

*Built with Streamlit + Groq + PyPDF2 · Phase 6 Projects*
