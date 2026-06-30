from pathlib import Path
from typing import Optional
import logging
import PyPDF2

logger = logging.getLogger(__name__)

class ContentProcessor:
    """Extract and process text content from files."""
    
    def extract_text(self, filepath: Path) -> Optional[str]:
        """Extract text from PDF or TXT file."""
        try:
            if filepath.suffix.lower() == '.pdf':
                return self._extract_from_pdf(filepath)
            elif filepath.suffix.lower() == '.txt':
                return self._extract_from_txt(filepath)
            else:
                logger.warning(f"Unsupported file type: {filepath.suffix}")
                return None
        except Exception as e:
            logger.error(f"Error extracting text from {filepath}: {e}")
            return None
    
    def _extract_from_pdf(self, filepath: Path) -> Optional[str]:
        """Extract text from PDF file."""
        try:
            with open(filepath, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                return text
        except Exception as e:
            logger.error(f"Error reading PDF {filepath}: {e}")
            return None
    
    def _extract_from_txt(self, filepath: Path) -> Optional[str]:
        """Extract text from TXT file."""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
                return file.read()
        except Exception as e:
            logger.error(f"Error reading TXT {filepath}: {e}")
            return None
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        if not text:
            return ""
        
        # Remove excessive whitespace
        lines = text.split('\n')
        cleaned_lines = [line.strip() for line in lines if line.strip()]
        cleaned_text = ' '.join(cleaned_lines)
        
        # Remove excessive spaces
        cleaned_text = ' '.join(cleaned_text.split())
        
        return cleaned_text
    
    def get_preview(self, text: str, max_length: int = 200) -> str:
        """Get preview of text content."""
        if not text:
            return ""
        
        if len(text) <= max_length:
            return text
        
        return text[:max_length] + "..."
