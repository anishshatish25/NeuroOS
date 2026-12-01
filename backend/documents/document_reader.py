import os
from pathlib import Path
from typing import Dict, Any

class DocumentReader:
    @staticmethod
    def extract_text(file_path: str) -> Dict[str, Any]:
        """Extracts text from PDF, DOCX, TXT, and Markdown documents."""
        path = Path(file_path).resolve()
        if not path.exists():
            return {"success": False, "message": f"File '{file_path}' does not exist."}

        ext = path.suffix.lower()
        text = ""

        try:
            if ext == ".pdf":
                from pypdf import PdfReader
                reader = PdfReader(str(path))
                pages_text = []
                for idx, page in enumerate(reader.pages):
                    extracted = page.extract_text() or ""
                    pages_text.append(extracted)
                text = "\n\n".join(pages_text)

            elif ext == ".docx":
                import docx
                doc = docx.Document(str(path))
                text = "\n\n".join([p.text for p in doc.paragraphs if p.text.strip()])

            elif ext in [".txt", ".md", ".json", ".csv", ".py", ".html"]:
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    text = f.read()

            else:
                return {
                    "success": False,
                    "message": f"Unsupported format '{ext}'. Supported: .pdf, .docx, .txt, .md, .csv"
                }

            return {
                "success": True,
                "file_name": path.name,
                "extension": ext,
                "char_count": len(text),
                "word_count": len(text.split()),
                "text": text
            }
        except Exception as e:
            return {"success": False, "message": f"Error parsing document: {str(e)}"}

