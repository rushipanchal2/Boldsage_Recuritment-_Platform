import os
import re
from PyPDF2 import PdfReader
from docx import Document
import io


class ResumeParser:
    """Parse resumes from various file formats"""
    
    SUPPORTED_FORMATS = ['.pdf', '.docx', '.doc', '.txt']
    
    @staticmethod
    def extract_text_from_pdf(file_content):
        """Extract text from PDF file content"""
        try:
            reader = PdfReader(io.BytesIO(file_content))
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
    
    @staticmethod
    def extract_text_from_docx(file_content):
        """Extract text from DOCX file content"""
        try:
            doc = Document(io.BytesIO(file_content))
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text.strip()
        except Exception as e:
            raise Exception(f"Error reading DOCX: {str(e)}")
    
    @staticmethod
    def extract_text_from_txt(file_content):
        """Extract text from TXT file content"""
        try:
            if isinstance(file_content, bytes):
                return file_content.decode('utf-8', errors='ignore').strip()
            return file_content.strip()
        except Exception as e:
            raise Exception(f"Error reading TXT: {str(e)}")
    
    @classmethod
    def parse_resume(cls, file_content, filename):
        """
        Main method to parse resume based on filename extension
        
        Args:
            file_content: Binary file content (bytes)
            filename: Original filename with extension
            
        Returns:
            Extracted text from resume
        """
        _, ext = os.path.splitext(filename.lower())
        
        if ext not in cls.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported file format: {ext}. Supported: {cls.SUPPORTED_FORMATS}")
        
        if ext == '.pdf':
            return cls.extract_text_from_pdf(file_content)
        elif ext in ['.docx', '.doc']:
            return cls.extract_text_from_docx(file_content)
        elif ext == '.txt':
            return cls.extract_text_from_txt(file_content)
        else:
            raise ValueError(f"Unknown file format: {ext}")
    
    @staticmethod
    def extract_email(text):
        """Extract email from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails[0] if emails else None
    
    @staticmethod
    def extract_phone(text):
        """Extract phone number from text"""
        phone_pattern = r'[\+]?[(]?[0-9]{1,3}[)]?[-\s\.]?[(]?[0-9]{1,4}[)]?[-\s\.]?[0-9]{1,4}[-\s\.]?[0-9]{1,9}'
        phones = re.findall(phone_pattern, text)
        return phones[0] if phones else None
    
    @classmethod
    def extract_basic_info(cls, text):
        """Extract basic information from resume text"""
        return {
            'email': cls.extract_email(text),
            'phone': cls.extract_phone(text),
            'text': text
        }