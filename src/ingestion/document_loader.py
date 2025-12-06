"""Document loader for various file formats"""

import os
from pathlib import Path
from typing import List, Dict, Any
import PyPDF2
import docx
import markdown


class DocumentLoader:
    """Load documents from various file formats including .txt, .md, .pdf, and .docx"""
    
    SUPPORTED_EXTENSIONS = {'.txt', '.md', '.pdf', '.docx'}
    
    @staticmethod
    def load_document(file_path: Path) -> Dict[str, Any]:
        """
        Loads a document from the provided file path and returns both the content, as well as the file's metadata.
        
        Args:
            file_path: Path to the document file
            
        Returns a dictionary with both 'content' and 'metadata' keys
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        extension = file_path.suffix.lower()
        
        if extension not in DocumentLoader.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file format: {extension}. "
                f"Supported formats: {DocumentLoader.SUPPORTED_EXTENSIONS}"
            )
        
        # Extract metadata from the file
        metadata = {
            'source': str(file_path),
            'filename': file_path.name,
            'file_type': extension[1:],  # Remove the dot
            'file_size': file_path.stat().st_size,
        }
        
        # Load content based on file type
        if extension == '.txt':
            content = DocumentLoader._load_txt(file_path)
        elif extension == '.md':
            content = DocumentLoader._load_markdown(file_path)
        elif extension == '.pdf':
            content = DocumentLoader._load_pdf(file_path)
        elif extension == '.docx':
            content = DocumentLoader._load_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {extension}")
        
        return {
            'content': content,
            'metadata': metadata
        }
    
    @staticmethod
    def _load_txt(file_path: Path) -> str:
        """Load plain text file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    @staticmethod
    def _load_markdown(file_path: Path) -> str:
        """Load markdown file (as plain text for now)"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    @staticmethod
    def _load_pdf(file_path: Path) -> str:
        """Load PDF file and extract text"""
        text_content = []
        try:
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page_num, page in enumerate(pdf_reader.pages, start=1):
                    text = page.extract_text()
                    if text.strip():
                        text_content.append(f"--- Page {page_num} ---\n{text}")
        except Exception as e:
            raise ValueError(f"Error reading PDF file {file_path}: {str(e)}")
        
        return '\n\n'.join(text_content)
    
    @staticmethod
    def _load_docx(file_path: Path) -> str:
        """Load DOCX file and extract text"""
        try:
            doc = docx.Document(file_path)
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            return '\n\n'.join(paragraphs)
        except Exception as e:
            raise ValueError(f"Error reading DOCX file {file_path}: {str(e)}")
    
    @staticmethod
    def load_directory(directory_path: Path) -> List[Dict[str, Any]]:
        """
        Load all supported documents from a directory for one-shot upload.
        
        Args:
            directory_path: Path to directory containing documents
            
        Returns a list of document dictionaries with 'content' and 'metadata'
        """
        directory_path = Path(directory_path)
        
        if not directory_path.exists() or not directory_path.is_dir():
            raise ValueError(f"Directory not found: {directory_path}")
        
        documents = []
        
        # Recursively find all supported files
        for file_path in directory_path.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in DocumentLoader.SUPPORTED_EXTENSIONS:
                try:
                    doc = DocumentLoader.load_document(file_path)
                    documents.append(doc)
                except Exception as e:
                    print(f"Warning: Failed to load {file_path}: {str(e)}")
                    continue
        
        return documents






