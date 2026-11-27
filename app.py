import streamlit as st
import pdfplumber

from dotenv import load_dotenv
import os
from google import genai

# LOAD ENVIRONMENT VARIABLES
load_dotenv()

# INITIALIZE GEMINI
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# PAGE CONFIGURATION
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# CUSTOM UI STYLING
st.markdown("""
<style>
.main {
    background-color: #0e1117;
}

h1 {
    color: #4da6ff;
}

h2, h3 {
    color: #ffffff;
}

div.stButton > button {
    background-color: #2563eb;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
    font-weight: bold;
}

div.stButton > button:hover {
    background-color: #1d4ed8;
    color: white;
}

div[data-testid="stMetric"] {
    background-color: #1e293b;
    padding: 15px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# PDF text extraction function
def extract_resume_text(pdf_file):
    extracted_text = ""

    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            text = page.extract_text()

            if text:
                extracted_text += text + "\n"

    return extracted_text

def extract_skills(text):
    skills_list = [
        "Python",
        "Java",
        "C++",
        "SQL",
        "Machine Learning",
        "Deep Learning",
        "Data Analysis",
        "Pandas",
        "NumPy",
        "Scikit-learn",
        "TensorFlow",
        "PyTorch",
        "NLP",
        "Computer Vision",
        "Power BI",
        "Excel",
        "AWS",
        "Azure",
        "Docker",
        "Git",
        "Linux",
        "Communication",
        "Problem Solving"
    ]

    found_skills = []

    for skill in skills_list:
        if skill.lower() in text.lower():
            found_skills.append(skill)

    return found_skills

# JOB DESCRIPTION SKILL EXTRACTION
def extract_job_skills(text):
    return extract_skills(text)

# SKILL COMPARISON FUNCTION
def compare_skills(resume_skills, job_skills):
    matched_skills = []
    missing_skills = []

    for skill in job_skills:
        if skill in resume_skills:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    total_skills = len(job_skills)

    if total_skills > 0:
        match_percentage = (len(matched_skills) / total_skills) * 100
    else:
        match_percentage = 0

    return matched_skills, missing_skills, match_percentage

# GEMINI AI RESUME ANALYSIS
def analyze_resume_with_ai(resume_text, job_description):
    prompt = f"""
    You are an expert technical recruiter and resume analyst.

    Analyze the candidate's resume against the job description.

    RESUME:
    {resume_text}

    JOB DESCRIPTION:
    {job_description}

    Provide your analysis in the following sections:

    1. Candidate Profile
    2. Key Strengths
    3. Weaknesses
    4. Job Suitability
    5. Resume Improvement Suggestions
    6. Final Recommendation

    Keep the analysis professional, detailed, and easy to understand.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text

# Page Configuration
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# Application Header
st.title("📄 AI Resume Analyzer & Job Matcher")
st.markdown("### Analyze your resume and discover how well you match a job.")

st.divider()

# Main Layout
left_column, right_column = st.columns(2)

# Resume Upload Section
with left_column:
    st.subheader("📤 Upload Your Resume")

    uploaded_resume = st.file_uploader(
        "Upload your resume in PDF format",
        type=["pdf"]
    )

if uploaded_resume:
    st.success("Resume uploaded successfully!")

    resume_text = extract_resume_text(uploaded_resume)

    resume_skills = extract_skills(resume_text)

    if resume_skills:
        st.subheader("🛠️ Skills Detected in Resume")
        st.write(", ".join(resume_skills))
    else:
        st.warning("No predefined skills were detected.")

    if not resume_text.strip():
        st.error("No text could be extracted. Please upload a text-based PDF resume.")
    else:
        st.success("Resume text extracted successfully!")

    with st.expander("📄 View Extracted Resume Text"):
        st.text(resume_text)

# Job Description Section
with right_column:
    st.subheader("💼 Job Description")

    job_description = st.text_area(
    "Paste the complete job description here",
    placeholder="Example: We are looking for a Python developer with knowledge of SQL, Machine Learning, Pandas, and data analysis...",
    height=250
)

if job_description.strip():
    st.info(f"Job description entered: {len(job_description.split())} words")

    jd_skills = extract_job_skills(job_description)

    if jd_skills:
        st.subheader("🎯 Skills Required for This Job")
        st.write(", ".join(jd_skills))
    else:
        st.warning("No predefined skills detected in the job description.")

# Analyze Button
st.divider()

if st.button("🔍 Analyze Resume", use_container_width=True):
    if uploaded_resume is None:
        st.warning("Please upload your resume first.")

    elif not job_description.strip():
        st.warning("Please enter a job description.")

    else:
        st.success("Resume and Job Description received successfully!")
        resume_text = extract_resume_text(uploaded_resume)

        # AI ANALYSIS
        with st.spinner("🤖 Gemini AI is analyzing your resume..."):
          ai_analysis = analyze_resume_with_ai(resume_text, job_description)

        st.subheader("🤖 AI Resume Analysis")
        st.markdown(ai_analysis)

resume_skills = extract_skills(resume_text)
job_skills = extract_job_skills(job_description)

matched_skills, missing_skills, match_percentage = compare_skills(
    resume_skills, job_skills
)

st.divider()

st.subheader("📊 Resume Match Analysis")
col1, col2, col3 = st.columns(3)

col1.metric("🎯 Match Score", f"{match_percentage:.1f}%")
col2.metric("✅ Matched Skills", len(matched_skills))
col3.metric("❌ Missing Skills", len(missing_skills))

st.progress(int(match_percentage))
# Match Score Visualization
import plotly.graph_objects as go

fig = go.Figure(go.Indicator(
    mode="gauge+number",
    value=match_percentage,
    title={"text": "Resume Match Score"},
    gauge={
        "axis": {"range": [0, 100]},
        "bar": {"color": "royalblue"},
        "steps": [
            {"range": [0, 40], "color": "#ffcccc"},
            {"range": [40, 70], "color": "#fff2cc"},
            {"range": [70, 100], "color": "#d9ead3"}
        ]
    }
))

st.plotly_chart(fig, use_container_width=True)

if match_percentage >= 80:
    st.success("🟢 Excellent Match! Your resume fits this job very well.")
elif match_percentage >= 60:
    st.info("🟡 Good Match! Your resume matches many job requirements.")
elif match_percentage >= 40:
    st.warning("🟠 Moderate Match. Consider improving your resume.")
else:
    st.error("🔴 Low Match. Your resume needs significant improvement.")

# Skills Display
skill_col1, skill_col2 = st.columns(2)

with skill_col1:
    st.subheader("✅ Matched Skills")
    if matched_skills:
        for skill in matched_skills:
            st.success(f"✓ {skill}")
    else:
        st.write("No matching skills found.")

with skill_col2:
    st.subheader("❌ Missing Skills")
    if missing_skills:
        for skill in missing_skills:
            st.error(f"✗ {skill}")
    else:
        st.success("No missing skills! 🎉")
    # Resume Improvement Suggestions
st.divider()
st.subheader("💡 Resume Improvement Suggestions")

if missing_skills:
    st.write("Consider improving your resume by adding or learning these skills:")

    for skill in missing_skills:
        st.markdown(f"- 📚 Improve your knowledge of **{skill}**")
else:
    st.success("Your resume covers all the required skills!")

# INTERVIEW QUESTIONS GENERATOR

st.divider()
st.subheader("🎯 Interview Questions Generator")

if st.button("Generate Interview Questions"):
    with st.spinner("Generating interview questions..."):
        interview_prompt = f"""
        Based on the candidate's resume and the job description,
        generate 10 interview questions.

        Include:
        1. 3 Python technical questions
        2. 2 Machine Learning questions
        3. 2 SQL/Database questions
        4. 2 Questions based on the candidate's projects
        5. 1 HR question

        Resume:
        {resume_text}

        Job Description:
        {job_description}
        """

try:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=interview_prompt
    )

    st.markdown("### 📝 Generated Interview Questions")
    st.markdown(response.text)

except Exception as e:
        st.error("Gemini AI is temporarily busy. Please try again in a few minutes.")

# AI INTERVIEW ANSWER ASSISTANT

st.divider()
st.subheader("🤖 AI Interview Answer Assistant")

user_question = st.text_area(
    "Enter an interview question:",
    placeholder="e.g., Tell me about yourself or explain your project..."
)

if st.button("Generate Answer"):
    if user_question.strip():
        with st.spinner("Generating your interview answer..."):

            answer_prompt = f"""
            You are an interview preparation assistant.

            Generate a personalized interview answer based on the candidate's resume
            and the job description.

            Instructions:
            - Use simple, natural English.
            - Make the answer easy for a fresher to speak in an interview.
            - Keep the answer around 100-150 words.
            - Use the candidate's real skills and projects where relevant.
            - Do not invent experience or achievements.
            - Use a confident but natural tone.

            Resume:
            {resume_text}

            Job Description:
            {job_description}

            Interview Question:
            {user_question}
            """

            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=answer_prompt
                )

                st.markdown("### 💬 Suggested Interview Answer")
                st.write(response.text)

            except Exception as e:
                st.error("AI is temporarily unavailable. Please try again later.")

    else:
        st.warning("Please enter an interview question first.")

# RESUME IMPROVEMENT ASSISTANT

st.divider()
st.subheader("📈 Resume Improvement Assistant")

if st.button("Improve My Resume"):
    with st.spinner("Analyzing your resume and finding improvements..."):

        improvement_prompt = f"""
        You are an expert resume reviewer and ATS optimization specialist.

        Analyze the candidate's resume based on the job description.

        Provide the analysis in these sections:

        1. Resume Strengths
        - Identify the strongest parts of the resume.

        2. Weak Areas
        - Identify missing or weak sections.

        3. Missing Skills
        - List relevant skills the candidate should learn based on the job description.

        4. ATS Keywords
        - Suggest important keywords that should be included naturally.

        5. Project Improvements
        - Suggest how the candidate can make project descriptions stronger.

        6. Action Plan
        - Give 5 practical steps to improve the resume.

        Use simple language and honest recommendations.
        Do not invent qualifications or experience.

        Resume:
        {resume_text}

        Job Description:
        {job_description}
        """

        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=improvement_prompt
            )

            st.markdown("### 📊 Resume Improvement Report")
            st.markdown(response.text)

        except Exception as e:
            st.error("AI is temporarily unavailable. Please try again later.")

# DOWNLOAD ANALYSIS REPORT

st.divider()
st.subheader("📥 Download Analysis Report")
report_content = f"""
AI RESUME ANALYZER - ANALYSIS REPORT
======================================

RESUME SKILLS:
{', '.join(resume_skills)}

JOB SKILLS:
{', '.join(job_skills)}

MATCHED SKILLS:
{', '.join(matched_skills)}

MISSING SKILLS:
{', '.join(missing_skills)}

SKILL MATCH PERCENTAGE:
{match_percentage}%

AI RESUME ANALYSIS:
{ai_analysis if 'ai_analysis' in locals() else "AI analysis not generated yet."}

GENERATED BY AI RESUME ANALYZER
"""
st.download_button(
    label="📥 Download Analysis Report",
    data=report_content,
    file_name="Resume_Analysis_Report.txt",
    mime="text/plain"
)