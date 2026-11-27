import streamlit as st
import pdfplumber

from dotenv import load_dotenv
import os
from google import genai
from fpdf import FPDF

def create_resume_pdf(resume_text):
    from fpdf import FPDF

    pdf = FPDF()
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    usable_width = pdf.w - pdf.l_margin - pdf.r_margin

    resume_text = resume_text.encode("latin-1", "replace").decode("latin-1")

    for line in resume_text.split("\n"):
        line = line.strip()

        if not line:
            pdf.ln(3)
            continue

        # Section heading
        if line.startswith("##"):
            pdf.ln(3)
            pdf.set_font("Arial", "B", 13)
            heading = line.replace("#", "").strip()
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(usable_width, 8, heading)
            pdf.set_font("Arial", size=10)

        else:
            pdf.set_font("Arial", size=10)
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(usable_width, 6, line.replace("# ", "").strip())

    return bytes(pdf.output())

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
# RESUME SCORE
resume_score = int((match_percentage * 0.7) + (min(len(resume_skills), 10) * 3))
resume_score = min(resume_score, 100)
# RESUME SCORE BREAKDOWN
skills_score = int(match_percentage * 0.4)
content_score = 20
job_alignment_score = int(match_percentage * 0.3)
projects_score = min(len(resume_skills) * 2, 10)
st.subheader("📊 Resume Score Breakdown")

col_a, col_b, col_c, col_d = st.columns(4)

col_a.metric("🛠️ Skills", f"{skills_score}/40")
col_b.metric("🎯 Job Alignment", f"{job_alignment_score}/30")
col_c.metric("📄 Content", f"{content_score}/20")
col_d.metric("🚀 Projects", f"{projects_score}/10")
# RESUME IMPROVEMENT SUGGESTIONS
st.divider()
st.subheader("💡 Resume Improvement Suggestions")

if skills_score < 30:
    st.warning("🛠️ Add more relevant technical skills to your resume.")

if job_alignment_score < 25:
    st.warning("🎯 Include more keywords and skills mentioned in the job description.")

if content_score < 20:
    st.warning("📄 Improve your resume summary, experience, and achievements.")

if projects_score < 10:
    st.warning("🚀 Add more relevant projects with technologies and measurable results.")

if resume_score >= 80:
    st.success("🌟 Your resume is strong! Make small improvements to tailor it to each job.")
elif resume_score >= 60:
    st.info("👍 Your resume is good, but some improvements can increase your chances.")
else:
    st.error("📈 Your resume needs improvement. Follow the suggestions above.")

st.divider()

st.subheader("📊 Resume Match Analysis")
st.metric("🏆 Resume Score", f"{resume_score}/100")
if resume_score >= 90:
    score_rating = "Excellent 🌟"
elif resume_score >= 75:
    score_rating = "Very Good 👍"
elif resume_score >= 60:
    score_rating = "Good 😊"
elif resume_score >= 40:
    score_rating = "Needs Improvement ⚠️"
else:
    score_rating = "Poor ❌"

st.caption(f"Rating: {score_rating}")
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
st.divider()

st.subheader("📊 Resume Score Explanation")

st.write(f"""
Your resume received a score of **{resume_score}/100**.

- **Skills:** {skills_score}/40 — Based on how well your skills match the job.
- **Job Alignment:** {job_alignment_score}/30 — Based on relevance to the job description.
- **Content:** {content_score}/20 — Resume content quality.
- **Projects:** {projects_score}/10 — Based on the skills identified in your resume.
""")

# ATS COMPATIBILITY CHECKER
st.divider()
st.subheader("📄 ATS Compatibility Checker")

ats_score = 0
ats_checks = []

if resume_text:
    # Check resume length
    if len(resume_text) > 500:
        ats_score += 20
        ats_checks.append("✅ Resume contains sufficient text")
    else:
        ats_checks.append("❌ Resume content is too short")

    # Check important resume sections
    sections = ["education", "experience", "skills", "projects"]
    found_sections = [section for section in sections if section in resume_text.lower()]

    ats_score += len(found_sections) * 15

    for section in sections:
        if section in resume_text.lower():
            ats_checks.append(f"✅ {section.title()} section detected")
        else:
            ats_checks.append(f"⚠️ {section.title()} section missing")

    # Check contact information
    if "@" in resume_text:
        ats_score += 10
        ats_checks.append("✅ Email address detected")
    else:
        ats_checks.append("⚠️ Email address not detected")

    ats_score = min(ats_score, 100)

    st.metric("ATS Compatibility Score", f"{ats_score}/100")
    st.progress(ats_score / 100)

    for check in ats_checks:
        st.write(check)

    if ats_score >= 80:
        st.success("Excellent! Your resume appears ATS-friendly.")
    elif ats_score >= 60:
        st.warning("Your resume is reasonably ATS-friendly but needs improvement.")
    else:
        st.error("Your resume needs improvement for ATS compatibility.")

# ATS KEYWORD CHECKER
st.divider()
st.subheader("🔍 ATS Keyword Analysis")

if resume_text and job_description:
    resume_lower = resume_text.lower()
    job_lower = job_description.lower()

    important_keywords = [
        "python", "java", "sql", "machine learning",
        "deep learning", "data analysis", "pandas",
        "numpy", "scikit-learn", "tensorflow",
        "pytorch", "nlp", "docker", "aws",
        "azure", "git", "linux", "api",
        "communication", "problem solving"
    ]

    matched_keywords = [
        keyword for keyword in important_keywords
        if keyword in resume_lower and keyword in job_lower
    ]

    missing_keywords = [
        keyword for keyword in important_keywords
        if keyword in job_lower and keyword not in resume_lower
    ]

    keyword_score = (
        len(matched_keywords) / len(important_keywords) * 100
        if important_keywords else 0
    )

    col1, col2 = st.columns(2)

    col1.metric("✅ Matched Keywords", len(matched_keywords))
    col2.metric("❌ Missing Keywords", len(missing_keywords))

    st.write(f"**Keyword Match Score: {keyword_score:.1f}%**")
    st.progress(keyword_score / 100)

    if matched_keywords:
        st.success("Matched Keywords: " + ", ".join(matched_keywords))

    if missing_keywords:
        st.warning("Keywords Missing from Resume: " + ", ".join(missing_keywords))  
        st.divider()
        st.subheader("💡 Missing Keyword Resume Suggestions")

        if missing_keywords:
            st.write("AI will help you use the missing keywords in your resume.")

            if st.button("✨ Generate Keyword Suggestions"):
                with st.spinner("Generating resume suggestions..."):
                    suggestion_prompt = f"""
                    You are an expert resume writer.

                    The candidate is missing these keywords:
                    {', '.join(missing_keywords)}

                    Based on the candidate's resume:
                    {resume_text}

                    Job Description:
                    {job_description}

                    Suggest how the candidate can naturally include these missing
                    keywords in their resume.

                    Provide:
                    1. Suggested resume bullet points
                    2. Which resume section to add them to
                    3. ATS-friendly wording

                    Do not invent experience or claim skills the candidate does not have.
                    """

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=suggestion_prompt
                    )

                    st.markdown("### 📝 Suggested Resume Improvements")
                    st.write(response.text)

 # RESUME BUILDER
st.divider()
st.header("📝 Resume Builder")

st.subheader("Personal Information")

name = st.text_input("Full Name")
email = st.text_input("Email Address")
phone = st.text_input("Phone Number")
linkedin = st.text_input("LinkedIn Profile")
github = st.text_input("GitHub Profile")

st.subheader("Career Objective")
objective = st.text_area("Write your career objective")

st.subheader("Education")
education = st.text_area("Education Details")

st.subheader("Technical Skills")
skills = st.text_area("Enter your skills (comma-separated)")

st.subheader("Projects")
projects = st.text_area("Describe your projects")

st.subheader("Internship / Experience")
experience = st.text_area("Enter your internship or work experience")

st.subheader("Certifications")
certifications = st.text_area("Enter your certifications")
st.divider()

if st.button("🚀 Generate Resume"):
    if name and email:
        resume_output = f"""
# {name}

Email: {email}
Phone: {phone}
LinkedIn: {linkedin}
GitHub: {github}

## Career Objective
{objective}

## Education
{education}

## Technical Skills
{skills}

## Projects
{projects}

## Experience
{experience}

## Certifications
{certifications}
"""
        st.markdown("## 📄 Generated Resume")
        st.markdown(resume_output)
        # PDF DOWNLOAD
pdf_file = create_resume_pdf(resume_output)

st.download_button(
    label="📄 Download Resume as PDF",
    data=pdf_file,
    file_name="My_Resume.pdf",
    mime="application/pdf"
)              # RESUME SCORE SYSTEM
st.divider()
st.subheader("⭐ Resume Score")

resume_score = 0

# Contact Information (15 points)
if name:
    resume_score += 5
if email:
    resume_score += 5
if phone:
    resume_score += 5

# Career Objective (10 points)
if objective and len(objective.strip()) >= 50:
    resume_score += 10
elif objective:
    resume_score += 5

# Education (15 points)
if education and len(education.strip()) >= 50:
    resume_score += 15
elif education:
    resume_score += 7

# Technical Skills (15 points)
if skills:
    skill_count = len([s for s in skills.split(",") if s.strip()])
    resume_score += min(skill_count * 2, 15)

# Projects (20 points)
if projects and len(projects.strip()) >= 100:
    resume_score += 20
elif projects:
    resume_score += 10

# Experience (10 points)
if experience and len(experience.strip()) >= 100:
    resume_score += 10
elif experience:
    resume_score += 5

# Certifications (5 points)
if certifications:
    resume_score += 5

# LinkedIn / GitHub (10 points)
if linkedin:
    resume_score += 5
if github:
    resume_score += 5

    resume_score = min(resume_score, 100)

    st.metric("Resume Score", f"{resume_score}/100")
    st.progress(resume_score / 100)

    if resume_score >= 80:
        st.success("Excellent Resume! 🎉")
    elif resume_score >= 60:
        st.warning("Good Resume! Some improvements are recommended.")
    else:
        st.error("Your resume needs improvement.")
else:
    st.warning("Please enter at least your name and email.")

            
                                     