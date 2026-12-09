
import streamlit as st
from google import genai
from pypdf import PdfReader
from docx import Document
from pptx import Presentation
from io import BytesIO
import os
import re
from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="StudyMate AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #f8f9fc;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    .main-title {
        font-size: 36px;
        font-weight: 800;
        color: #5146e5;
    }
    .subtitle {
        color: #777;
        font-size: 16px;
    }
    .stButton button {
        border-radius: 10px;
        font-weight: 600;
    }
    [data-testid="stSidebar"] {
        background-color: #f0efff;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "documents" not in st.session_state:
    st.session_state.documents = {}

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "api_key" not in st.session_state:
    st.session_state.api_key = ""

# --------------------------------------------------
# API KEY
# --------------------------------------------------

try:
    secret_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    secret_key = ""

if secret_key:
    st.session_state.api_key = secret_key

# --------------------------------------------------
# DOCUMENT EXTRACTION
# --------------------------------------------------

def extract_pdf(file_bytes):
    reader = PdfReader(BytesIO(file_bytes))
    content = []

    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            content.append(
                f"\n[Page {number}]\n{text}"
            )

    return "\n".join(content)


def extract_docx(file_bytes):
    document = Document(BytesIO(file_bytes))
    content = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            content.append(paragraph.text)

    for table in document.tables:
        for row in table.rows:
            content.append(
                " | ".join(cell.text for cell in row.cells)
            )

    return "\n".join(content)


def extract_pptx(file_bytes):
    presentation = Presentation(BytesIO(file_bytes))
    content = []

    for number, slide in enumerate(
        presentation.slides, start=1
    ):
        slide_text = []

        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                slide_text.append(shape.text)

        if slide_text:
            content.append(
                f"\n[Slide {number}]\n"
                + "\n".join(slide_text)
            )

    return "\n".join(content)


def extract_text_file(file_bytes):
    return file_bytes.decode("utf-8", errors="ignore")


def process_document(file):
    file_bytes = file.getvalue()
    extension = file.name.lower().split(".")[-1]

    if extension == "pdf":
        return extract_pdf(file_bytes)

    elif extension == "docx":
        return extract_docx(file_bytes)

    elif extension == "pptx":
        return extract_pptx(file_bytes)

    elif extension == "txt":
        return extract_text_file(file_bytes)

    else:
        return ""
# --------------------------------------------------
# YOUTUBE TRANSCRIPT EXTRACTION
# --------------------------------------------------

def get_youtube_video_id(url):

    parsed = urlparse(url)
    hostname = (parsed.hostname or "").lower()

    if hostname == "youtu.be":
        video_id = parsed.path.strip("/")

    elif hostname.endswith("youtube.com"):
        if parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [""])[0]
        elif parsed.path.startswith(("/embed/", "/shorts/")):
            video_id = parsed.path.split("/")[2]
        else:
            return None

    else:
        return None

    if re.fullmatch(r"[a-zA-Z0-9_-]{11}", video_id):
        return video_id

    return None


def get_youtube_transcript(video_id):

    transcript = YouTubeTranscriptApi().fetch(
        video_id,
        languages=["en", "ur"]
    )

    text = "\n".join(
        snippet.text for snippet in transcript
    )

    return text


# --------------------------------------------------
# GEMINI AI FUNCTION
# --------------------------------------------------
def ask_gemini(prompt):

    api_key = st.session_state.api_key.strip()

    if not api_key:
        return "Please enter your Gemini API key in the sidebar first."

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        if response.text:
            return response.text

        return "The AI returned an empty response. Please try again."

    except Exception as error:
        return (
            "An error occurred while contacting Gemini.\n\n"
            f"Error: {str(error)}"
        )


# --------------------------------------------------
# SOURCE CONTEXT
# --------------------------------------------------

def get_all_sources():

    if not st.session_state.documents:
        return ""

    sources = []

    for name, content in st.session_state.documents.items():
        sources.append(
            f"\n\n========== SOURCE: {name} ==========\n"
            f"{content}"
        )

    return "\n".join(sources)[:60000]


def get_selected_source(name):

    return st.session_state.documents.get(name, "")


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 📚 StudyMate AI")
    st.caption("Your personal AI learning companion")

    st.divider()

    st.markdown("### 🔑 Gemini API Key")

    api_input = st.text_input(
        "Enter your API key",
        type="password",
        value=st.session_state.api_key,
        placeholder="Paste Gemini API key"
    )

    if api_input:
        st.session_state.api_key = api_input

    st.markdown(
        "[Get your free API key](https://aistudio.google.com/app/apikey)"
    )

    st.divider()

    menu = st.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "💬 Chat with Sources",
            "📄 Document Summary",
            "📝 MCQ Generator",
            "🎴 Flashcards",
            "🎯 Exam Questions",
            "📚 Chapter Notes",
            "📅 Study Planner",
            "🗂️ Manage Sources"
        ]
    )

    st.divider()

    st.markdown("### 📂 Your Documents")

    st.write(
        f"Uploaded: {len(st.session_state.documents)}"
    )

    for name in st.session_state.documents:
        st.caption("📄 " + name)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
 '<div class="main-title">StudyMate AI 📚</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Upload your study materials and learn smarter with AI.</div>',
    unsafe_allow_html=True
)

st.write("")


# --------------------------------------------------
# DOCUMENT UPLOAD
# --------------------------------------------------

with st.expander("➕ Upload Your Study Materials", expanded=True):

    uploaded_files = st.file_uploader(
        "Upload PDF, Word, PowerPoint or TXT files",
        type=["pdf", "docx", "pptx", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files:

        for file in uploaded_files:

            if file.name in st.session_state.documents:
                continue

            try:
                with st.spinner(f"Processing {file.name}..."):

                    extracted = process_document(file)

                    if extracted.strip():
                        st.session_state.documents[file.name] = extracted
                        st.success(f"Successfully added: {file.name}")

                    else:
                        st.warning(
                            f"No readable text found in {file.name}."
                        )

            except Exception as error:
                st.error(
                    f"Could not process {file.name}: {error}"
                )
# --------------------------------------------------
# YOUTUBE VIDEO UPLOAD
# --------------------------------------------------

with st.expander("▶️ Add YouTube Video", expanded=False):

    st.subheader("Learn from YouTube Videos")

    youtube_url = st.text_input(
        "Paste YouTube Video URL",
        placeholder="https://www.youtube.com/watch?v=..."
    )

    if st.button("Add YouTube Video", type="primary"):

        if not youtube_url.strip():
            st.warning("Please enter a YouTube URL.")

        else:

            video_id = get_youtube_video_id(youtube_url)

            if not video_id:
                st.error("Please enter a valid YouTube URL.")

            else:

                try:
                    with st.spinner("Extracting YouTube transcript..."):

                        transcript = get_youtube_transcript(video_id)

                        if transcript.strip():

                            source_name = f"YouTube - {video_id}"

                            st.session_state.documents[source_name] = transcript

                            st.success(
                                "YouTube video added successfully!"
                            )

                            st.info(
                                "You can now generate summaries, "
                                "MCQs, flashcards and notes."
                            )

                        else:
                            st.warning("No transcript was found.")

                except Exception as error:
                    st.error(
                        "Could not retrieve the video transcript. "
                        "Make sure the video is accessible and has captions."
                    )
                    st.caption(str(error))

# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if menu == "🏠 Dashboard":

    st.subheader("Welcome to your AI Study Workspace!")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Uploaded Documents",
            len(st.session_state.documents)
        )

    with col2:
        total_words = sum(
            len(text.split())
            for text in st.session_state.documents.values()
        )

        st.metric("Total Words", f"{total_words:,}")

    with col3:
        st.metric(
            "Chat Messages",
            len(st.session_state.chat_history)
        )

    st.divider()

    st.subheader("✨ What would you like to do?")

    cards = [
        ("💬 Chat with Sources", "Ask questions about your documents."),
        ("📄 Document Summary", "Create summaries of your study materials."),
        ("📝 MCQ Generator", "Generate practice questions with answers."),
        ("🎴 Flashcards", "Create flashcards to remember concepts."),
        ("🎯 Exam Questions", "Prepare important exam questions."),
        ("📚 Chapter Notes", "Generate detailed study notes."),
        ("📅 Study Planner", "Create a personalized study timetable.")
    ]

    columns = st.columns(2)

    for index, (title, description) in enumerate(cards):

        with columns[index % 2]:
            with st.container(border=True):
                st.markdown(f"### {title}")
                st.write(description)

    if not st.session_state.documents:
        st.info(
            "Start by uploading your PDF, Word, PowerPoint or TXT files above."
        )


# --------------------------------------------------
# CHAT WITH SOURCES
# --------------------------------------------------

elif menu == "💬 Chat with Sources":

    st.subheader("💬 Chat with Your Study Materials")

    if not st.session_state.documents:

        st.warning("Please upload study documents first.")

    else:

        st.caption(
            "Ask questions and get answers based on your uploaded materials."
        )

        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        user_question = st.chat_input(
            "Ask something about your documents..."
        )

        if user_question:

            st.session_state.chat_history.append({
                "role": "user",
                "content": user_question
            })

            with st.chat_message("user"):
                st.markdown(user_question)

            with st.chat_message("assistant"):

                with st.spinner("Reading your sources..."):

                    prompt = f"""
You are an educational AI assistant.

Answer the user's question using ONLY the uploaded study materials.

Rules:
1. Use simple English.
2. Explain concepts clearly.
3. Do not invent information that is not in the sources.
4. If the answer is not in the uploaded documents, say so.
5. Mention the source filename and page or slide number when available.
6. Organize long answers using headings and bullet points.

UPLOADED STUDY MATERIALS:
{get_all_sources()}

USER QUESTION:
{user_question}
"""

                    answer = ask_gemini(prompt)

                    st.markdown(answer)

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer
            })


# --------------------------------------------------
# DOCUMENT SUMMARY
# --------------------------------------------------

elif menu == "📄 Document Summary":

    st.subheader("📄 Document Summary")

    if not st.session_state.documents:

        st.warning("Upload a document first.")

    else:

        selected = st.selectbox(
            "Select a document",
            list(st.session_state.documents.keys())
        )

        summary_type = st.selectbox(
            "Summary type",
            [
                "Detailed Summary",
                "Short Summary",
                "Chapter-wise Summary",
                "Important Points"
            ]
        )

        if st.button("✨ Generate Summary", type="primary"):

            document_text = get_selected_source(selected)

            prompt = f"""
Create a {summary_type} of the following study document.

Instructions:
- Use simple English.
- Preserve important concepts and definitions.
- Organize information using headings and bullet points.
- Include examples when they are available in the source.
- Do not invent facts.
- Mention page or slide references when available.

DOCUMENT:
{document_text[:60000]}
"""

            with st.spinner("Generating your summary..."):
                result = ask_gemini(prompt)

            st.markdown("### Your Summary")
            st.markdown(result)


# --------------------------------------------------
# MCQ GENERATOR
# --------------------------------------------------

elif menu == "📝 MCQ Generator":

    st.subheader("📝 AI MCQ Generator")

    if not st.session_state.documents:

        st.warning("Upload study materials first.")

    else:

        number = st.slider(
            "Number of questions",
            min_value=5,
            max_value=30,
            value=10
        )

        difficulty = st.selectbox(
            "Difficulty",
            ["Easy", "Medium", "Hard", "Mixed"]
        )

        if st.button("Generate MCQs", type="primary"):

            prompt = f"""
Generate {number} multiple-choice questions from the uploaded study materials.

Difficulty: {difficulty}

For every question provide:
1. Question
2. Four options (A, B, C, D)
3. Correct answer
4. Short explanation

Use only the uploaded materials.
Use clear and simple English.
Do not repeat questions.

STUDY MATERIALS:
{get_all_sources()}
"""

            with st.spinner("Creating your MCQs..."):
                result = ask_gemini(prompt)

            st.markdown("### Your Practice Questions")
            st.markdown(result)


# --------------------------------------------------
# FLASHCARDS
# --------------------------------------------------

elif menu == "🎴 Flashcards":

    st.subheader("🎴 AI Flashcard Generator")

    if not st.session_state.documents:

        st.warning("Upload study materials first.")

    else:

        number = st.slider(
            "Number of flashcards",
            5,
            30,
            10
        )

        if st.button("Generate Flashcards", type="primary"):

            prompt = f"""
Create {number} useful study flashcards from the following materials.

Format each flashcard as:

### Flashcard 1
**Question:** ...

**Answer:** ...

Use simple English.
Focus on important definitions, concepts and facts.
Use only the uploaded study materials.

MATERIALS:
{get_all_sources()}
"""

            with st.spinner("Creating flashcards..."):
                result = ask_gemini(prompt)

            st.markdown("### Your Flashcards")
            st.markdown(result)


# --------------------------------------------------
# EXAM QUESTIONS
# --------------------------------------------------

elif menu == "🎯 Exam Questions":

    st.subheader("🎯 Important Exam Questions")

    if not st.session_state.documents:

        st.warning("Upload study materials first.")

    else:

        number = st.slider(
            "Number of exam questions",
            5,
            30,
            10
        )

        question_type = st.selectbox(
            "Question type",
            [
                "Short Questions",
                "Long Questions",
                "Mixed Questions"
            ]
        )

        if st.button("Generate Exam Questions", type="primary"):

            prompt = f"""
Prepare {number} important {question_type} using the uploaded study materials.

Requirements:
- Focus on important topics.
- Use simple and clear English.
- Avoid repeated questions.
- Include answers and explanations.
- Organize questions by topic where possible.
- Do not add information outside the sources.

MATERIALS:
{get_all_sources()}
"""

            with st.spinner("Preparing exam questions..."):
                result = ask_gemini(prompt)

            st.markdown("### Important Exam Questions")
            st.markdown(result)


# --------------------------------------------------
# CHAPTER NOTES
# --------------------------------------------------

elif menu == "📚 Chapter Notes":

    st.subheader("📚 Chapter-wise Study Notes")

    if not st.session_state.documents:

        st.warning("Upload study materials first.")

    else:

        selected = st.selectbox(
            "Choose a document",
            list(st.session_state.documents.keys())
        )

        if st.button("Generate Chapter Notes", type="primary"):

            prompt = f"""
Create organized, detailed chapter-wise study notes
from the following document.

Include:
1. Chapter or topic headings
2. Definitions
3. Detailed explanations
4. Important points
5. Examples from the source
6. Key terms
7. Possible exam questions

Use simple English.
Preserve the original document's terminology.
Do not invent missing information.

DOCUMENT:
{get_selected_source(selected)[:60000]}
"""

            with st.spinner("Preparing your notes..."):
                result = ask_gemini(prompt)

            st.markdown("### Your Study Notes")
            st.markdown(result)


# --------------------------------------------------
# STUDY PLANNER
# --------------------------------------------------

elif menu == "📅 Study Planner":

    st.subheader("📅 Personal Study Planner")

    if not st.session_state.documents:

        st.warning("Upload study materials first.")

    else:

        days = st.number_input(
            "How many days do you have to prepare?",
            min_value=1,
            max_value=90,
            value=7
        )

        hours = st.slider(
            "Daily study hours",
            1,
            12,
            3
        )

        level = st.selectbox(
            "Your current preparation level",
            [
                "Beginner",
                "Intermediate",
                "Advanced"
            ]
        )

        if st.button("Create My Study Plan", type="primary"):

            prompt = f"""
Create a practical {days}-day study timetable.

Daily available study time: {hours} hours.
Student preparation level: {level}.

Use the uploaded study materials to identify topics.

Include:
- Daily topics
- Study sessions
- Revision time
- Practice questions
- Breaks
- Final revision

Use simple English.
Make the timetable realistic.

STUDY MATERIALS:
{get_all_sources()}
"""

            with st.spinner("Building your study plan..."):
                result = ask_gemini(prompt)

            st.markdown("### Your Personalized Study Plan")
            st.markdown(result)


# --------------------------------------------------
# MANAGE SOURCES
# --------------------------------------------------

elif menu == "🗂️ Manage Sources":

    st.subheader("🗂️ Manage Your Documents")

    if not st.session_state.documents:

        st.info("You haven't uploaded any documents yet.")

    else:

        st.write(
            f"Total documents: {len(st.session_state.documents)}"
        )

        for name, content in list(
            st.session_state.documents.items()
        ):

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:
                    st.markdown(f"### 📄 {name}")
                    st.caption(
                        f"{len(content.split())} words"
                    )

                with col2:

                    if st.button(
                        "Delete",
                        key=f"delete_{name}"
                    ):

                        del st.session_state.documents[name]
                        st.rerun()

        st.divider()

        if st.button("Clear All Documents"):

            st.session_state.documents.clear()
            st.session_state.chat_history.clear()
            st.rerun()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:gray;">
        📚 StudyMate AI |
        Powered by Google Gemini and Streamlit
        <br>
        Learn Smarter. Study Better.
    </div>
    """,
    unsafe_allow_html=True
)
