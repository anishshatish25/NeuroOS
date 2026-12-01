import os
import numpy as np
from typing import Dict, Any, List, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from backend.config import settings
from backend.core.groq_service import groq_service
from backend.documents.document_reader import DocumentReader
from backend.documents.document_processor import DocumentProcessor

class RAGService:
    _loaded_documents: Dict[str, Dict[str, Any]] = {} # doc_id -> {metadata, chunks, vectorizer, tfidf_matrix}

    @classmethod
    def load_document(cls, file_path: str) -> Dict[str, Any]:
        """Ingests, parses, chunks, and indexes a document for semantic retrieval."""
        res = DocumentReader.extract_text(file_path)
        if not res.get("success"):
            return res

        text = res["text"]
        chunks = DocumentProcessor.chunk_text(text)
        if not chunks:
            return {"success": False, "message": "Document contains no readable text."}

        corpus = [c["text"] for c in chunks]
        vectorizer = TfidfVectorizer(stop_words="english")
        tfidf_matrix = vectorizer.fit_transform(corpus)

        doc_id = os.path.basename(file_path)
        cls._loaded_documents[doc_id] = {
            "path": file_path,
            "file_name": res["file_name"],
            "extension": res["extension"],
            "word_count": res["word_count"],
            "chunks": chunks,
            "vectorizer": vectorizer,
            "tfidf_matrix": tfidf_matrix
        }

        return {
            "success": True,
            "doc_id": doc_id,
            "file_name": res["file_name"],
            "chunks_count": len(chunks),
            "word_count": res["word_count"]
        }

    @classmethod
    def query_document(cls, doc_id: str, query: str, top_k: int = 3) -> Dict[str, Any]:
        """Searches document chunks and generates grounded answer with Groq or local synthesis."""
        doc = cls._loaded_documents.get(doc_id)
        if not doc:
            return {"success": False, "message": f"Document '{doc_id}' is not loaded."}

        vectorizer = doc["vectorizer"]
        tfidf_matrix = doc["tfidf_matrix"]
        chunks = doc["chunks"]

        query_vec = vectorizer.transform([query])
        scores = cosine_similarity(query_vec, tfidf_matrix).flatten()

        top_indices = np.argsort(scores)[::-1][:top_k]
        relevant_chunks = []
        for idx in top_indices:
            if scores[idx] > 0.05:
                relevant_chunks.append({
                    "chunk_id": chunks[idx]["chunk_id"],
                    "relevance_score": round(float(scores[idx]), 3),
                    "text": chunks[idx]["text"]
                })

        if not relevant_chunks:
            return {
                "success": True,
                "answer": "No relevant passages in the document matched your question.",
                "relevant_chunks": []
            }

        context_text = "\n\n---\n\n".join([f"[Excerpt {c['chunk_id']}]:\n{c['text']}" for c in relevant_chunks])

        # If Groq is available, ask Groq with strict grounding
        if groq_service.is_configured():
            prompt = (
                f"You are the NeuroOS Document Assistant. Answer the user's question based strictly on the provided document excerpts.\n"
                f"Do not invent facts outside this text. If the answer is not contained, explain that it cannot be found in the document.\n\n"
                f"DOCUMENT EXCERPTS:\n{context_text}\n\n"
                f"USER QUESTION: {query}\n\n"
                f"GROUNDED ANSWER:"
            )
            resp = groq_service.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2
            )
            answer = resp.get("content", "Unable to synthesize answer.")
        else:
            # Local extractive fallback
            answer = f"Found relevant information in Excerpt {relevant_chunks[0]['chunk_id']}:\n\n\"{relevant_chunks[0]['text'][:300]}...\""

        return {
            "success": True,
            "doc_id": doc_id,
            "query": query,
            "answer": answer,
            "relevant_chunks": relevant_chunks
        }

    @classmethod
    def summarize_document(cls, doc_id: str) -> Dict[str, Any]:
        """Generates comprehensive summary of document."""
        doc = cls._loaded_documents.get(doc_id)
        if not doc:
            return {"success": False, "message": f"Document '{doc_id}' is not loaded."}

        chunks = doc["chunks"]
        sample_text = "\n\n".join([c["text"] for c in chunks[:4]])

        if groq_service.is_configured():
            prompt = (
                f"Please provide an executive summary of this document, including key points and structural overview:\n\n"
                f"{sample_text}\n\n"
                f"EXECUTIVE SUMMARY:"
            )
            resp = groq_service.chat_completion(messages=[{"role": "user", "content": prompt}])
            summary = resp.get("content", "Summary generation failed.")
        else:
            summary = f"Document '{doc['file_name']}' comprises {doc['word_count']} words across {len(chunks)} sections. Preview: {chunks[0]['text'][:250]}..."

        return {
            "success": True,
            "doc_id": doc_id,
            "summary": summary
        }

