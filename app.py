import streamlit as st
import groq
import PyPDF2
import hashlib
import json
import re
import time
from datetime import datetime
from io import BytesIO

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResumeIQ · AI Resume Ranker",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS (Dark Theme) ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem; }

/* Charcoal Dark Theme */
.stApp { background: #0f172a; }
.main { background: #0f172a; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: #1e293b;
    border-right: 1px solid #334155;
}
[data-testid="stSidebar"] * { color: #f1f5f9 !important; }

/* Header */
.resume-header {
    padding: 2rem 0 1.5rem 0;
    border-bottom: 2px solid #334155;
    margin-bottom: 2rem;
}
.resume-title {
    font-family: 'DM Serif Display', serif;
    font-size: 3rem;
    color: #f8fafc;
    line-height: 1;
    margin: 0;
}
.resume-title span { color: #f59e0b; font-style: italic; }
.resume-tagline {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    color: #94a3b8;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-top: 0.5rem;
}

/* Score card */
.score-card {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 20px;
    padding: 2rem;
    text-align: center;
    color: white;
    position: relative;
    overflow: hidden;
}
.score-card::before {
    content: '';
    position: absolute;
    top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(circle at 50% 50%, rgba(245,158,11,0.1) 0%, transparent 60%);
}
.score-number {
    font-family: 'DM Serif Display', serif;
    font-size: 5rem;
    line-height: 1;
    color: #f59e0b;
    position: relative;
}
.score-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #94a3b8;
    margin-top: 0.5rem;
}
.score-verdict {
    font-family: 'DM Serif Display', serif;
    font-size: 1.3rem;
    margin-top: 1rem;
    font-style: italic;
    color: #f1f5f9;
}

/* Score color classes */
.score-excellent { color: #4ade80; }
.score-good { color: #a3e635; }
.score-fair { color: #f59e0b; }
.score-poor { color: #f87171; }

/* Skill pills */
.skill-container { display: flex; flex-wrap: wrap; gap: 0.5rem; margin: 0.75rem 0; }
.skill-pill {
    padding: 0.3rem 0.8rem;
    border-radius: 999px;
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    font-weight: 500;
}
.skill-matched { background: #064e3b; color: #6ee7b7; border: 1px solid #047857; }
.skill-missing { background: #7f1d1d; color: #fca5a5; border: 1px solid #b91c1c; }
.skill-bonus { background: #1e3a8a; color: #93c5fd; border: 1px solid #1d4ed8; }

/* Info cards */
.info-card {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}
.info-card h4 {
    font-family: 'DM Serif Display', serif;
    font-size: 1.1rem;
    color: #f8fafc;
    margin: 0 0 0.75rem 0;
}

/* Progress bar */
.match-bar-wrap { margin: 1rem 0; }
.match-bar-label {
    display: flex;
    justify-content: space-between;
    font-size: 0.8rem;
    color: #94a3b8;
    margin-bottom: 0.3rem;
}
.match-bar-track {
    height: 8px;
    background: #334155;
    border-radius: 4px;
    overflow: hidden;
}
.match-bar-fill {
    height: 100%;
    border-radius: 4px;
    background: linear-gradient(90deg, #d97706, #f59e0b);
    transition: width 1s ease;
}

/* Cache badge */
.cache-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.25rem 0.65rem;
    background: #064e3b;
    border: 1px solid #059669;
    border-radius: 999px;
    font-size: 0.7rem;
    color: #a7f3d0;
    font-family: 'DM Mono', monospace;
}

/* Upload zone */
[data-testid="stFileUploader"] {
    border: 2px dashed #f59e0b !important;
    border-radius: 12px !important;
    background: #1e293b !important;
    padding: 1rem !important;
}
[data-testid="stFileUploader"] * {
    color: #cbd5e1 !important;
}

/* Buttons */
.stButton > button {
    background: #f59e0b !important;
    color: #0f172a !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    padding: 0.6rem 1.8rem !important;
    transition: all 0.2s !important;
    letter-spacing: 0.03em !important;
}
.stButton > button:hover {
    background: #d97706 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 15px rgba(245,158,11,0.4) !important;
}

/* Text inputs and areas */
.stTextArea textarea, .stTextInput input {
    background: #1e293b !important;
    border: 1.5px solid #334155 !important;
    border-radius: 10px !important;
    color: #f8fafc !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #f59e0b !important;
    box-shadow: 0 0 0 2px rgba(245,158,11,0.25) !important;
}

label {
    color: #cbd5e1 !important;
    font-weight: 500 !important;
}

hr { border-color: #334155 !important; }
</style>
""", unsafe_allow_html=True)

# ─── Simple In-Memory Cache (SHA-256 fingerprinting) ─────────────────────────
if "analysis_cache" not in st.session_state:
    st.session_state.analysis_cache = {}

def make_fingerprint(resume_text: str, job_desc: str) -> str:
    combined = f"{resume_text.strip()}{job_desc.strip()}"
    return hashlib.sha256(combined.encode()).hexdigest()

# ─── PDF Extraction ───────────────────────────────────────────────────────────
def extract_pdf_text(pdf_file) -> str:
    try:
        reader = PyPDF2.PdfReader(BytesIO(pdf_file.read()))
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text.strip()
    except Exception as e:
        st.error(f"Error reading PDF file: {e}")
        return ""

# ─── Groq Analysis ───────────────────────────────────────────────────────────
ANALYSIS_PROMPT = """You are an expert technical recruiter and talent acquisition specialist.
Analyze the resume against the job description and return ONLY a valid JSON object (no markdown, no explanation).

Resume:
{resume}

Job Description:
{job_desc}

Return this exact JSON structure:
{{
  "match_score": <integer 0-100>,
  "verdict": "<one sentence overall verdict>",
  "matched_skills": ["skill1", "skill2", ...],
  "missing_skills": ["skill1", "skill2", ...],
  "bonus_skills": ["skill1", "skill2", ...],
  "experience_match": <integer 0-100>,
  "education_match": <integer 0-100>,
  "keyword_density": <integer 0-100>,
  "strengths": ["strength1", "strength2", "strength3"],
  "improvements": ["improvement1", "improvement2", "improvement3"],
  "hiring_recommendation": "<Strong Yes | Yes | Maybe | No>",
  "ats_score": <integer 0-100>,
  "summary": "<3-4 sentence detailed analysis>"
}}"""

def analyze_resume(client, resume_text: str, job_desc: str, model_id: str) -> dict:
    prompt = ANALYSIS_PROMPT.format(resume=resume_text[:6000], job_desc=job_desc[:3000])
    response = client.chat.completions.create(
        model=model_id,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=1500,
    )
    raw = response.choices[0].message.content.strip()
    
    json_match = re.search(r"\{.*\}", raw, re.DOTALL)
    if json_match:
        clean_raw = json_match.group(0)
    else:
        clean_raw = re.sub(r"```json|```", "", raw).strip()
        
    return json.loads(clean_raw)

# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Model Config")
    st.divider()

    model_choice = st.selectbox(
        "🤖 Analysis Model",
        [
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "mixtral-8x7b-32768",
        ],
        help="70B recommended for best analysis quality",
    )

    st.divider()
    st.markdown("#### 📊 Cache Stats")
    cache_size = len(st.session_state.analysis_cache)
    st.markdown(f"""
    <div style="font-family: 'DM Mono', monospace; font-size: 0.8rem; color: #cbd5e1;">
        Cached analyses: <strong style="color:#f59e0b">{cache_size}</strong><br>
        Cache saves API calls!
    </div>
    """, unsafe_allow_html=True)

    if st.button("🗑️ Clear Cache", use_container_width=True):
        st.session_state.analysis_cache = {}
        st.success("Cache cleared!")
        st.rerun()

    st.divider()
    st.markdown("""
    <div style="font-family: 'DM Mono', monospace; font-size: 0.7rem; color: #94a3b8; line-height: 1.8;">
        <strong>How it works:</strong><br>
        1. Insert Groq API Key<br>
        2. Upload PDF resume<br>
        3. Paste job description<br>
        4. Get AI analysis
    </div>
    """, unsafe_allow_html=True)

# ─── Main Content ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="resume-header">
    <h1 class="resume-title">Resume<span>IQ</span></h1>
    <p class="resume-tagline">▸ AI-Powered Resume Analysis · Match Scoring · Skill Gap Detection</p>
</div>
""", unsafe_allow_html=True)

# ─── Input Section ────────────────────────────────────────────────────────────
col_left, col_right = st.columns(2, gap="large")

with col_left:
    st.markdown("### 🔑 API Authentication")
    api_key = st.text_input("Groq API Key", type="password", placeholder="gsk_...", label_visibility="collapsed")
    if api_key:
        try:
            client = groq.Groq(api_key=api_key)
        except Exception as e:
            st.error(f"Initialization Error: {e}")
            client = None
    else:
        client = None

    st.markdown("### 📄 Resume Upload")
    uploaded_file = st.file_uploader(
        "Drop your PDF resume here",
        type=["pdf"],
        label_visibility="collapsed",
    )
    if uploaded_file:
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:0.5rem; margin-top:0.5rem;">
            <span style="font-size:1.2rem">✅</span>
            <span style="font-family:'DM Mono',monospace; font-size:0.8rem; color:#6ee7b7;">
                {uploaded_file.name} ({uploaded_file.size // 1024} KB)
            </span>
        </div>
        """, unsafe_allow_html=True)

with col_right:
    st.markdown("### 💼 Job Description")
    job_desc = st.text_area(
        "Paste the job description",
        placeholder="We are looking for a Senior Python Developer with experience in FastAPI, Docker, PostgreSQL...",
        height=272, # Aligned to match the height of API Key + File Uploader
        label_visibility="collapsed",
    )

st.divider()

# ─── Analyze Button ────────────────────────────────────────────────────────────
col_btn, col_info = st.columns([1, 3])
with col_btn:
    analyze_btn = st.button("🔍 Analyze Resume", use_container_width=True)
with col_info:
    if not api_key:
        st.warning("⚠️ Enter your Groq API key above to enable analysis")
    elif not uploaded_file:
        st.info("📤 Upload a PDF resume to get started")
    elif not job_desc.strip():
        st.info("📝 Paste a job description to compare against")

# ─── Analysis ─────────────────────────────────────────────────────────────────
if analyze_btn:
    if not client:
        st.error("Please enter a valid Groq API key first.")
    elif not uploaded_file:
        st.error("Please upload a resume PDF file.")
    elif not job_desc.strip():
        st.error("Please provide a job description.")
    else:
        # Extract PDF text
        with st.spinner("📄 Extracting PDF text..."):
            uploaded_file.seek(0)
            resume_text = extract_pdf_text(uploaded_file)

        if not resume_text:
            st.error("Could not extract any text from the PDF. Ensure it is a text-based, non-scanned PDF.")
        else:
            # Check cache
            fingerprint = make_fingerprint(resume_text, job_desc)
            from_cache = fingerprint in st.session_state.analysis_cache

            if from_cache:
                result = st.session_state.analysis_cache[fingerprint]
            else:
                with st.spinner("🧠 AI analyzing resume..."):
                    start = time.time()
                    try:
                        result = analyze_resume(client, resume_text, job_desc, model_choice)
                        elapsed = time.time() - start
                        result["_elapsed"] = round(elapsed, 2)
                        st.session_state.analysis_cache[fingerprint] = result
                    except json.JSONDecodeError:
                        st.error("Failed to parse AI response. The model generated non-JSON data. Please try again.")
                        st.stop()
                    except Exception as e:
                        st.error(f"API Error occurred: {e}")
                        st.stop()

            # ─── Results Display ─────────────────────────────────────────────
            st.divider()

            # Cache badge
            if from_cache:
                st.markdown('<span class="cache-badge">⚡ CACHED RESULT · No API call made</span>', unsafe_allow_html=True)
            else:
                elapsed = result.get("_elapsed", 0)
                st.markdown(
                    f'<span class="cache-badge" style="background:#1e3a8a; border-color:#1d4ed8; color:#93c5fd;">🔥 Fresh Analysis · {elapsed}s</span>',
                    unsafe_allow_html=True,
                )

            st.markdown("<br>", unsafe_allow_html=True)

            # Score + verdict row
            col_score, col_details = st.columns([1, 2], gap="large")

            with col_score:
                score = result.get("match_score", 0)
                if score >= 80:
                    score_cls = "score-excellent"
                    verdict_emoji = "🌟"
                elif score >= 65:
                    score_cls = "score-good"
                    verdict_emoji = "✅"
                elif score >= 45:
                    score_cls = "score-fair"
                    verdict_emoji = "⚠️"
                else:
                    score_cls = "score-poor"
                    verdict_emoji = "❌"

                recommendation = result.get("hiring_recommendation", "Maybe")
                rec_colors = {
                    "Strong Yes": "#4ade80",
                    "Yes": "#a3e635",
                    "Maybe": "#f59e0b",
                    "No": "#f87171",
                }
                rec_color = rec_colors.get(recommendation, "#94a3b8")

                st.markdown(f"""
                <div class="score-card">
                    <div class="score-number {score_cls}">{score}</div>
                    <div class="score-label">MATCH SCORE / 100</div>
                    <div class="score-verdict">{verdict_emoji} {result.get('verdict', '')}</div>
                    <div style="margin-top:1.5rem; padding-top:1rem; border-top:1px solid #334155;">
                        <div style="font-family:'DM Mono',monospace; font-size:0.65rem; color:#94a3b8; letter-spacing:0.1em; text-transform:uppercase;">Hiring Recommendation</div>
                        <div style="font-family:'DM Serif Display',serif; font-size:1.4rem; color:{rec_color}; margin-top:0.3rem;">{recommendation}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col_details:
                # Sub-scores
                st.markdown('<div class="info-card">', unsafe_allow_html=True)
                st.markdown("#### 📊 Detailed Scores")
                sub_scores = [
                    ("Experience Match", result.get("experience_match", 0)),
                    ("Education Match", result.get("education_match", 0)),
                    ("Keyword Density", result.get("keyword_density", 0)),
                    ("ATS Score", result.get("ats_score", 0)),
                ]
                for label, val in sub_scores:
                    st.markdown(f"""
                    <div class="match-bar-wrap">
                        <div class="match-bar-label">
                            <span>{label}</span><span><strong>{val}</strong>/100</span>
                        </div>
                        <div class="match-bar-track">
                            <div class="match-bar-fill" style="width:{val}%"></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            # Skills row
            st.markdown("<br>", unsafe_allow_html=True)
            col_s1, col_s2, col_s3 = st.columns(3, gap="medium")

            with col_s1:
                matched = result.get("matched_skills", [])
                pills = "".join([f'<span class="skill-pill skill-matched">✓ {s}</span>' for s in matched])
                st.markdown(f"""
                <div class="info-card">
                    <h4>✅ Matched Skills ({len(matched)})</h4>
                    <div class="skill-container">{pills or '<em style="color:#94a3b8; font-size:0.8rem">None found</em>'}</div>
                </div>
                """, unsafe_allow_html=True)

            with col_s2:
                missing = result.get("missing_skills", [])
                pills = "".join([f'<span class="skill-pill skill-missing">✗ {s}</span>' for s in missing])
                st.markdown(f"""
                <div class="info-card">
                    <h4>❌ Missing Skills ({len(missing)})</h4>
                    <div class="skill-container">{pills or '<em style="color:#94a3b8; font-size:0.8rem">None missing!</em>'}</div>
                </div>
                """, unsafe_allow_html=True)

            with col_s3:
                bonus = result.get("bonus_skills", [])
                pills = "".join([f'<span class="skill-pill skill-bonus">+ {s}</span>' for s in bonus])
                st.markdown(f"""
                <div class="info-card">
                    <h4>⭐ Bonus Skills ({len(bonus)})</h4>
                    <div class="skill-container">{pills or '<em style="color:#94a3b8; font-size:0.8rem">None found</em>'}</div>
                </div>
                """, unsafe_allow_html=True)

            # Strengths + Improvements
            col_str, col_imp = st.columns(2, gap="large")

            with col_str:
                strengths = result.get("strengths", [])
                items = "".join([f'<li style="margin-bottom:0.5rem">{s}</li>' for s in strengths])
                st.markdown(f"""
                <div class="info-card">
                    <h4>💪 Key Strengths</h4>
                    <ul style="margin:0; padding-left:1.2rem; color:#cbd5e1; line-height:1.7; font-size:0.9rem">{items}</ul>
                </div>
                """, unsafe_allow_html=True)

            with col_imp:
                improvements = result.get("improvements", [])
                items = "".join([f'<li style="margin-bottom:0.5rem">{s}</li>' for s in improvements])
                st.markdown(f"""
                <div class="info-card">
                    <h4>🔧 Suggested Improvements</h4>
                    <ul style="margin:0; padding-left:1.2rem; color:#cbd5e1; line-height:1.7; font-size:0.9rem">{items}</ul>
                </div>
                """, unsafe_allow_html=True)

            # Summary
            summary = result.get("summary", "")
            if summary:
                st.markdown(f"""
                <div class="info-card" style="border-left: 4px solid #f59e0b;">
                    <h4>🎯 AI Summary</h4>
                    <p style="color:#cbd5e1; line-height:1.75; font-size:0.92rem; margin:0">{summary}</p>
                </div>
                """, unsafe_allow_html=True)

            # Export
            st.divider()
            export = {
                "analyzed_at": datetime.now().isoformat(),
                "model": model_choice,
                "from_cache": from_cache,
                **result,
            }
            export.pop("_elapsed", None)
            
            st.download_button(
                "⬇️ Export Full Report (JSON)",
                json.dumps(export, indent=2),
                file_name=f"resume_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
            )