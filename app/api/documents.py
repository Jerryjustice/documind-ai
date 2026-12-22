
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.document_processor import extract_text
from app.services.text_splitter import split_text
from app.services.embedding_service import generate_embeddings
from app.services.vector_store import (
    store_embeddings,
    list_documents,
    delete_document
)


router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".xlsx",
    ".txt",
    ".md"
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload, process, and store a document.
    """

    extension = Path(file.filename or "").suffix.lower()

    # Check whether the file format is supported
    if extension not in ALLOWED_EXTENSIONS:
        await file.close()
        raise HTTPException(
            status_code=400,
            detail="Unsupported document format."
        )

    # Read the file and enforce the size limit
    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        await file.close()
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 10 MB upload limit."
        )

    if not content:
        await file.close()
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    # Generate a unique filename
    saved_filename = f"{uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / saved_filename

    try:
        file_path.write_bytes(content)

        # Step 1: Extract text from the document
        extracted_text = extract_text(str(file_path))

        if not extracted_text.strip():
            raise ValueError(
                "No readable text found in the document."
            )

        # Step 2: Split extracted text into chunks
        chunks = split_text(extracted_text)

        # Step 3: Generate embeddings
        embeddings = generate_embeddings(chunks)

        # Step 4: Generate a unique document ID
        document_id = uuid4().hex

        # Step 5: Store chunks, embeddings, and metadata
        stored_chunks = store_embeddings(
            document_id=document_id,
            chunks=chunks,
            embeddings=embeddings,
            filename=file.filename or saved_filename,
            saved_filename=saved_filename
        )

        # Step 6: Return processing information
        return {
            "message": "Document uploaded and processed successfully.",
            "document_id": document_id,
            "filename": file.filename,
            "saved_filename": saved_filename,
            "file_type": extension,
            "text_length": len(extracted_text),
            "chunk_count": len(chunks),
            "embedding_count": len(embeddings),
            "embedding_dimensions": (
                int(embeddings.shape[1])
                if len(embeddings) > 0
                else 0
            ),
            "stored_chunks": stored_chunks
        }

    except Exception as error:
        # Remove the uploaded file if processing fails
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=422,
            detail="Unable to process this document."
        ) from error

    finally:
        await file.close()


@router.get("/")
def get_documents():
    """
    Retrieve all uploaded documents.
    """

    documents = list_documents()

    return {
        "total_documents": len(documents),
        "documents": documents
    }


@router.delete("/{document_id}")
def remove_document(document_id: str):
    """
    Delete a document and its stored embeddings.
    """

    documents = list_documents()

    # Find the requested document
    document = next(
        (
            item for item in documents
            if item["document_id"] == document_id
        ),
        None
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    # Validate the stored filename before deletion
    saved_filename = document.get("saved_filename", "")

    if saved_filename:
        if Path(saved_filename).name != saved_filename:
            raise HTTPException(
                status_code=400,
                detail="Invalid stored filename."
            )

    # Delete document chunks and embeddings
    deleted_chunks = delete_document(document_id)

    # Delete the original uploaded file if available
    if saved_filename:
        file_path = UPLOAD_DIR / saved_filename
        file_path.unlink(missing_ok=True)

    return {
        "message": "Document deleted successfully.",
        "document_id": document_id,
        "filename": document["filename"],
        "deleted_chunks": deleted_chunks
    }
