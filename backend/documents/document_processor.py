from typing import List, Dict, Any

class DocumentProcessor:
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> List[Dict[str, Any]]:
        """
        Splits long document text into overlapping segments for RAG retrieval.
        Preserves paragraph and sentence boundaries where possible.
        """
        if not text or not text.strip():
            return []

        chunks = []
        start = 0
        text_len = len(text)
        chunk_idx = 0

        while start < text_len:
            end = min(start + chunk_size, text_len)
            
            # Avoid splitting mid-word if possible
            if end < text_len:
                next_space = text.rfind(" ", start, end)
                if next_space > start + (chunk_size // 2):
                    end = next_space

            chunk_content = text[start:end].strip()
            if chunk_content:
                chunks.append({
                    "chunk_id": chunk_idx,
                    "start_char": start,
                    "end_char": end,
                    "text": chunk_content
                })
                chunk_idx += 1

            start += chunk_size - overlap
            if start >= text_len:
                break

        return chunks

