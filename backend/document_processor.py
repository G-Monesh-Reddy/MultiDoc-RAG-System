import fitz  # PyMuPDF
import re

def clean_text(text: str) -> str:
    # Remove multiple spaces and clean up newlines, but keep double newlines for paragraph breaks
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

async def extract_text_with_pages(file_bytes: bytes, filename: str) -> list[dict]:
    """
    Extracts text from a PDF file byte stream, returning a list of pages.
    Each page contains text and metadata.
    """
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    pages_data = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = clean_text(page.get_text())
        if text:
            pages_data.append({
                "text": text,
                "metadata": {
                    "source": filename,
                    "page": page_num + 1
                }
            })
            
    return pages_data

def structural_chunking(pages_data: list[dict], max_chunk_size: int = 1000, overlap_size: int = 200) -> list[dict]:
    """
    Intelligently chunks text by sentences/paragraphs, aiming for max_chunk_size,
    while keeping the overlap.
    """
    chunks = []
    
    for page_info in pages_data:
        text = page_info["text"]
        meta = page_info["metadata"]
        
        # Split by double newlines (paragraphs)
        paragraphs = text.split('\n\n')
        current_chunk_text = ""
        
        for para in paragraphs:
            if len(current_chunk_text) + len(para) <= max_chunk_size:
                current_chunk_text += ("\n\n" if current_chunk_text else "") + para
            else:
                if current_chunk_text:
                    chunks.append({"text": current_chunk_text, "metadata": meta.copy()})
                
                # If a single paragraph is larger than max_chunk_size, we fall back to splitting by sentences or arbitrary overlap
                if len(para) > max_chunk_size:
                    # simplistic fallback: just slice it with overlap
                    for i in range(0, len(para), max_chunk_size - overlap_size):
                        slice_text = para[i:i + max_chunk_size]
                        chunks.append({"text": slice_text, "metadata": meta.copy()})
                    current_chunk_text = "" # Handled
                else:
                    # If current chunk is not empty, start overlap
                    overlap_text = current_chunk_text[-overlap_size:] if len(current_chunk_text) > overlap_size else current_chunk_text
                    current_chunk_text = overlap_text + ("\n\n" if overlap_text else "") + para
                    
        # Add remaining text
        if current_chunk_text:
            chunks.append({"text": current_chunk_text, "metadata": meta.copy()})
            
    return chunks
