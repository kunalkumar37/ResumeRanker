import fitz  # PyMuPDF
import docx
from fastapi import UploadFile
from typing import Optional
import tempfile
import os

class FileHandler:
    """Handle file uploads and text extraction"""
    
    async def extract_text(self, file: UploadFile) -> str:
        """Extract text from uploaded file"""
        try:
            # Read file content
            content = await file.read()
            
            # Determine file type and extract text
            if file.content_type == "application/pdf":
                return self._extract_pdf_text(content)
            elif file.content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                return self._extract_docx_text(content)
            elif file.content_type == "text/plain":
                return content.decode('utf-8')
            else:
                # Try to decode as text
                try:
                    return content.decode('utf-8')
                except:
                    raise ValueError(f"Unsupported file type: {file.content_type}")
                    
        except Exception as e:
            raise ValueError(f"Failed to extract text: {str(e)}")
    
    def _extract_pdf_text(self, content: bytes) -> str:
        """Extract text from PDF"""
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(content)
                tmp_file_path = tmp_file.name
            
            # Extract text using PyMuPDF
            doc = fitz.open(tmp_file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            
            # Clean up
            os.unlink(tmp_file_path)
            
            return text.strip()
            
        except Exception as e:
            raise ValueError(f"Failed to extract PDF text: {str(e)}")
    
    def _extract_docx_text(self, content: bytes) -> str:
        """Extract text from DOCX"""
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp_file:
                tmp_file.write(content)
                tmp_file_path = tmp_file.name
            
            # Extract text using python-docx
            doc = docx.Document(tmp_file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            # Clean up
            os.unlink(tmp_file_path)
            
            return text.strip()
            
        except Exception as e:
            raise ValueError(f"Failed to extract DOCX text: {str(e)}")
