
import streamlit as st
import requests


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"
MAX_FILE_SIZE = 10 * 1024 * 1024

SUPPORTED_FORMATS = [
    "pdf",
    "docx",
    "xlsx",
    "txt",
    "md"
]


# ==================================================
# 2. SESSION STATE
# ==================================================

if "latest_answer" not in st.session_state:
    st.session_state.latest_answer = None

if "document_to_delete" not in st.session_state:
    st.session_state.document_to_delete = None


# ==================================================
# 3. API FUNCTIONS
# ==================================================

def get_documents():
    """Retrieve uploaded documents from FastAPI."""

    try:
        response = requests.get(
            f"{API_URL}/documents/",
            timeout=30
        )

        response.raise_for_status()

        return response.json(), None

    except requests.RequestException as error:
        return None, str(error)


def upload_document(uploaded_file):
    """Upload and process a document."""

    try:
        response = requests.post(
            f"{API_URL}/documents/upload",
            files={
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type
                )
            },
            timeout=180
        )

        if not response.ok:
            try:
                message = response.json().get(
                    "detail",
                    response.text
                )
            except ValueError:
                message = response.text

            return None, message

        return response.json(), None

    except requests.RequestException as error:
        return None, str(error)


def delete_document(document_id):
    """Delete a document from FastAPI."""

    try:
        response = requests.delete(
            f"{API_URL}/documents/{document_id}",
            timeout=30
        )

        if not response.ok:
            try:
                message = response.json().get(
                    "detail",
                    response.text
                )
            except ValueError:
                message = response.text

            return None, message

        return response.json(), None

    except requests.RequestException as error:
        return None, str(error)


def ask_question(question):
    """Send a question to the AI question-answering API."""

    try:
        response = requests.post(
            f"{API_URL}/questions/ask",
            json={
                "question": question
            },
            timeout=180
        )

        if not response.ok:
            try:
                message = response.json().get(
                    "detail",
                    response.text
                )
            except ValueError:
                message = response.text

            return None, message

        return response.json(), None

    except requests.RequestException as error:
        return None, str(error)


# ==================================================
# 4. APPLICATION HEADING
# ==================================================

st.title("DocuMind AI")

st.subheader(
    "Your documents. Smarter answers."
)

st.write(
    "Upload your documents and ask questions "
    "based on their contents."
)


# ==================================================
# 5. SIDEBAR
# ==================================================

with st.sidebar:

    st.title("DocuMind AI")

    st.write("Document Intelligence Platform")

    st.divider()

    st.write("Supported formats:")

    st.write(
        "PDF, DOCX, XLSX, TXT and MD"
    )

    st.divider()

    try:
        health_response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )

        if health_response.ok:
            st.success("Backend connected")
        else:
            st.warning("Backend unavailable")

    except requests.RequestException:
        st.error("Backend disconnected")


# ==================================================
# 6. MAIN APPLICATION SECTIONS
# ==================================================

upload_tab, documents_tab, question_tab = st.tabs(
    [
        "Upload Documents",
        "My Documents",
        "Ask Questions"
    ]
)


# ==================================================
# 7. UPLOAD DOCUMENTS TAB
# ==================================================

with upload_tab:

    st.header("Upload a Document")

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=SUPPORTED_FORMATS
    )

    if uploaded_file:

        st.write(
            f"**Filename:** {uploaded_file.name}"
        )

        st.write(
            f"**File size:** "
            f"{uploaded_file.size / 1024:.2f} KB"
        )

        if uploaded_file.size > MAX_FILE_SIZE:

            st.error(
                "The uploaded file exceeds the 10 MB limit."
            )

        else:

            if st.button(
                "Upload and Process Document",
                key="upload_button"
            ):

                with st.spinner(
                    "Uploading and processing your document..."
                ):

                    result, error = upload_document(
                        uploaded_file
                    )

                if error:

                    st.error(
                        f"Upload failed: {error}"
                    )

                else:

                    st.success(
                        "Document uploaded and processed successfully!"
                    )

                    st.subheader("Processing Results")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Text Length",
                        result.get("text_length", 0)
                    )

                    col2.metric(
                        "Chunks Created",
                        result.get("chunk_count", 0)
                    )

                    col3.metric(
                        "Stored Chunks",
                        result.get("stored_chunks", 0)
                    )

                    with st.expander(
                        "View processing details"
                    ):

                        st.json(result)


# ==================================================
# 8. MY DOCUMENTS TAB
# ==================================================

with documents_tab:

    st.header("My Documents")

    if st.button(
        "Refresh Documents",
        key="refresh_documents"
    ):
        st.rerun()

    documents_data, error = get_documents()

    if error:

        st.error(
            "Unable to retrieve documents. "
            "Please check your backend connection."
        )

    else:

        documents = documents_data.get(
            "documents",
            []
        )

        total_documents = documents_data.get(
            "total_documents",
            0
        )

        st.metric(
            "Total Uploaded Documents",
            total_documents
        )

        if not documents:

            st.info(
                "No documents have been uploaded yet."
            )

        else:

            for document in documents:

                document_id = document["document_id"]

                with st.container(border=True):

                    col1, col2, col3 = st.columns(
                        [5, 2, 1]
                    )

                    with col1:

                        st.write(
                            f"**📄 {document['filename']}**"
                        )

                        st.caption(
                            f"Document ID: {document_id}"
                        )

                    with col2:

                        st.metric(
                            "Chunks",
                            document.get("chunk_count", 0)
                        )

                    with col3:

                        if st.button(
                            "Delete",
                            key=f"delete_{document_id}"
                        ):

                            st.session_state.document_to_delete = (
                                document_id
                            )

                    if (
                        st.session_state.document_to_delete
                        == document_id
                    ):

                        st.warning(
                            f"Are you sure you want to delete "
                            f"{document['filename']}?"
                        )

                        confirm_col, cancel_col = st.columns(2)

                        with confirm_col:

                            if st.button(
                                "Confirm Delete",
                                key=f"confirm_{document_id}"
                            ):

                                result, delete_error = delete_document(
                                    document_id
                                )

                                if delete_error:

                                    st.error(delete_error)

                                else:

                                    st.success(
                                        "Document deleted successfully."
                                    )

                                    st.session_state.document_to_delete = None

                                    st.rerun()

                        with cancel_col:

                            if st.button(
                                "Cancel",
                                key=f"cancel_{document_id}"
                            ):

                                st.session_state.document_to_delete = None

                                st.rerun()


# ==================================================
# 9. ASK QUESTIONS TAB
# ==================================================

with question_tab:

    st.header("Ask Your Documents")

    st.write(
        "Ask questions and receive answers "
        "based on your uploaded documents."
    )

    with st.form("question_form"):

        question = st.text_area(
            "Enter your question",
            placeholder="What would you like to know?",
            height=120
        )

        submitted = st.form_submit_button(
            "Ask DocuMind AI"
        )

    if submitted:

        if not question.strip():

            st.warning(
                "Please enter a question."
            )

        else:

            with st.spinner(
                "Searching your documents and generating an answer..."
            ):

                result, error = ask_question(
                    question.strip()
                )

            if error:

                st.error(
                    f"Unable to generate an answer: {error}"
                )

            else:

                st.session_state.latest_answer = result

    if st.session_state.latest_answer:

        answer_data = st.session_state.latest_answer

        st.divider()

        st.subheader("Your Question")

        st.write(
            answer_data.get("question", "")
        )

        st.subheader("AI Answer")

        st.markdown(
            answer_data.get("answer", "")
        )

        st.subheader("Sources")

        sources = answer_data.get("sources", [])

        if sources:

            for index, source in enumerate(
                sources,
                start=1
            ):

                with st.expander(
                    f"Source {index}: {source['filename']}"
                ):

                    st.write(
                        f"Document ID: "
                        f"{source.get('document_id', 'N/A')}"
                    )

                    st.write(
                        f"Chunk index: "
                        f"{source['chunk_index']}"
                    )

        else:

            st.info(
                "No document sources were returned."
            )


# ==================================================
# 10. FOOTER
# ==================================================

st.divider()

st.caption(
    "DocuMind AI | Document Intelligence Platform"
)
