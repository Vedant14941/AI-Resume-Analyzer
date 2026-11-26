# AI Resume Analyzer & Job Matcher

An AI-powered web application that analyzes resumes, extracts skills, compares them with job descriptions, and helps candidates improve their resumes and prepare for interviews.

## 🚀 Features

- Upload resumes in PDF format
- Extract text from resumes automatically
- Identify technical and professional skills
- Extract required skills from job descriptions
- Compare resume skills with job requirements
- Calculate job compatibility percentage
- Visualize skill matching through a dashboard
- AI-powered resume analysis
- Generate personalized interview questions
- AI interview answer assistant
- Resume improvement suggestions
- Download analysis reports

## 🛠️ Technologies Used

- Python
- Streamlit
- Google Gemini AI
- PDFPlumber
- Plotly
- Pandas
- Python-dotenv

## 📂 Project Structure

```text
AI_Resume_Analyzer/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows:**

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Gemini API Key

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your own Gemini API key.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🔒 Security

- API keys are stored in environment variables.
- The `.env` file should never be uploaded to GitHub.
- Sensitive credentials should not be included in the repository.

## 👨‍💻 Author

Developed as an AI-powered resume analysis and job matching project.