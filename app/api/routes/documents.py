from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.models.schemas import DocumentIngest, DocumentResponse
from app.services.vector_store import VectorStoreService
from app.services.document_processor import process_document
from app.core.config import get_settings
from app.dependencies import get_vector_store
import uuid

router = APIRouter()


@router.post("/ingest", response_model=DocumentResponse)
async def ingest_document(
    doc: DocumentIngest,
    vector_store: VectorStoreService = Depends(get_vector_store),
):
    settings = get_settings()
    chunks = process_document(
        title=doc.title,
        content=doc.content,
        metadata=doc.metadata,
        chunk_size=settings.chunk_size,
        overlap=settings.chunk_overlap,
    )
    count = vector_store.add_documents(chunks)
    doc_id = str(uuid.uuid4())
    return DocumentResponse(
        id=doc_id,
        title=doc.title,
        chunks_indexed=count,
        message=f"Successfully indexed {count} chunks from '{doc.title}'",
    )


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    vector_store: VectorStoreService = Depends(get_vector_store),
):
    settings = get_settings()
    content_bytes = await file.read()

    if file.filename.endswith(".pdf"):
        text = _extract_pdf(content_bytes)
    elif file.filename.endswith(".txt") or file.filename.endswith(".md"):
        text = content_bytes.decode("utf-8", errors="ignore")
    else:
        raise HTTPException(status_code=400, detail="Unsupported file type. Use .pdf, .txt, or .md")

    chunks = process_document(
        title=file.filename,
        content=text,
        metadata={"source": "upload", "filename": file.filename},
        chunk_size=settings.chunk_size,
        overlap=settings.chunk_overlap,
    )
    count = vector_store.add_documents(chunks)
    return {"filename": file.filename, "chunks_indexed": count}


@router.get("/search")
async def search_documents(
    query: str,
    k: int = 5,
    vector_store: VectorStoreService = Depends(get_vector_store),
):
    results = vector_store.similarity_search(query, k=k)
    return {"query": query, "results": results}


@router.get("/stats")
async def document_stats(vector_store: VectorStoreService = Depends(get_vector_store)):
    return {"total_chunks": vector_store.document_count()}


def _extract_pdf(content: bytes) -> str:
    try:
        import pypdf
        import io
        reader = pypdf.PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except ImportError:
        return content.decode("utf-8", errors="ignore")
