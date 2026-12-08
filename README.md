# 📚 AI Study Assistant

An AI-powered learning platform inspired by Google NotebookLM. Upload your study materials and use Google Gemini AI to understand topics, prepare for exams, and study more effectively.

## 🚀 Features

- **Multiple Document Upload:** Upload PDF, DOCX, PPTX, and TXT files.
- **AI Chat with Sources:** Ask questions about your uploaded study materials.
- **Document Summaries:** Generate short, detailed, and chapter-wise summaries.
- **Simple Explanations:** Understand difficult topics in easy English.
- **MCQ Generator:** Generate multiple-choice questions with answers and explanations.
- **Flashcard Generator:** Create question-and-answer flashcards.
- **Exam Preparation:** Generate important short and long exam questions.
- **Chapter-wise Notes:** Create organized study notes.
- **Study Planner:** Generate personalized study timetables.
- **Document Management:** View and delete uploaded documents.

## 🛠️ Technologies Used

- Python
- Streamlit
- Google Gemini API
- Google GenAI SDK
- PyPDF
- python-docx
- python-pptx

## 📁 Project Structure

```text
ai_student_assistant/
│
├── app.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd ai_student_assistant
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

## 🔑 Gemini API Configuration

1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey).
2. Sign in with your Google account.
3. Create a Gemini API key.
4. Enter the API key in the application sidebar.

Never upload your API key to GitHub.

## 🌐 Deployment on Streamlit Community Cloud

1. Upload your project files to GitHub.
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
3. Sign in using GitHub.
4. Create a new application.
5. Select your repository.
6. Select the `main` branch.
7. Set the main file path to `app.py`.
8. Add your Gemini API key under Advanced Settings → Secrets:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

9. Click Deploy.

## ⚠️ Important Notes

- Uploaded documents are stored in the current application session.
- Scanned PDFs are not supported by OCR in this version.
- Large documents may need to be shortened or processed in smaller sections.
- AI-generated content may contain mistakes. Verify important information against your original materials.
- Gemini API usage is subject to Google's quotas and pricing.

## 🎯 Project Goal

The goal of AI Study Assistant is to make studying easier through artificial intelligence by helping students understand educational materials, generate study resources, and prepare for examinations.

## 👨‍💻 Project Name

**AI Study Assistant**

*Learn Smarter. Study Better.*
