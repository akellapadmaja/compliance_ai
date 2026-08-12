from pypdf import PdfReader
from docx import Document
import os

class DocumentReader:

    def __init__(self):
        self.reader_map = {
                            ".pdf" : self.read_pdf,
                            ".docx" : self.read_docx
                          }
    def read(self,file_path):
        if not os.path.exists(file_path):
            raise FileNotFoundError (f"File Not Found: {file_path}")
        
        _,extension = os.path.splitext(file_path)

        extension = extension.lower()

        if extension not in self.reader_map:
            raise ValueError(f"Unsupported file type: {extension}")
        
        return self.reader_map[extension](file_path)
    
    def read_pdf(self, file_path):
        reader = PdfReader(file_path)
        text = ""

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text+= page_text + "\n"
        return text
    
    def read_docx(self, file_path):
        document = Document(file_path)

        text = ""

        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"
        return text
    