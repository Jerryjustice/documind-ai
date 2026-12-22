
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.embedding_service import generate_embeddings
from app.services.vector_store import search_similar_chunks
from app.services.qa_service import generate_answer


router = APIRouter(
    prefix="/questions",
    tags=["Questions"]
)


class QuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=2000
    )


@router.post("/ask")
def ask_question(request: QuestionRequest):
    """
    Answer a question using uploaded documents.
    """

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid question."
        )

    try:
        # Step 1: Convert the question into an embedding
        question_embedding = generate_embeddings(
            [question]
        )[0]

        # Step 2: Search for relevant document chunks
        matches = search_similar_chunks(
            query_embedding=question_embedding,
            n_results=3
        )

        # Step 3: Check whether documents were found
        if not matches:
            return {
                "question": question,
                "answer": (
                    "No uploaded documents were found. "
                    "Please upload a document first."
                ),
                "sources": []
            }

        # Step 4: Build the document context
        context = "\n\n".join(
            (
                f"Document: {item['metadata']['filename']}\n"
                f"Chunk: {item['metadata']['chunk_index']}\n"
                f"Content: {item['text']}"
            )
            for item in matches
        )

        # Step 5: Generate an AI answer
        answer = generate_answer(
            question=question,
            context=context
        )

        # Step 6: Prepare source references
        sources = [
            {
                "document_id": item["metadata"]["document_id"],
                "filename": item["metadata"]["filename"],
                "chunk_index": item["metadata"]["chunk_index"]
            }
            for item in matches
        ]

        # Step 7: Return the answer and sources
        return {
            "question": question,
            "answer": answer,
            "sources": sources
        }

    except (RuntimeError, ValueError) as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error
