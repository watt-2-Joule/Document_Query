import os
import logging
from fastapi import UploadFile
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter 
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.vectorstores import VectorStore

class DocumentProcessor:
    def __init__(self):
        self.upload_dir = "backend/uploaded_docs"
        self.faiss_dir = "backend/vector_store/faiss_index"
        self.embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        os.makedirs(self.upload_dir, exist_ok=True)
        os.makedirs(self.faiss_dir, exist_ok=True)

    async def process_and_store(self, file: UploadFile):
        file_path = os.path.join(self.upload_dir, file.filename)
        with open(file_path, "wb") as f:
            f.write(await file.read())
        logging.info(f"✅ Saved file to {file_path}")

        text = self._extract_text(file_path)
        chunks = self._split_text(text, file.filename)
        self._store_embeddings(chunks)
        return "✅ File processed and embeddings stored."

    def _extract_text(self, file_path):
        try:
            reader = PdfReader(file_path)
            text = "\n".join(page.extract_text() for page in reader.pages if page.extract_text())
            logging.info("✅ Extracted text from PDF")
            return text
        except Exception as e:
            logging.exception("❌ Failed to extract text from PDF")
            raise e

    def _split_text(self, text, filename):
        try:
            splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
            raw_chunks = splitter.split_text(text)
            # Wrap each chunk with metadata
            documents = [
                Document(page_content=chunk, metadata={"source": filename})
                for chunk in raw_chunks
            ]
            logging.info(f"✅ Split text into {len(documents)} chunks with metadata")
            return documents
        except Exception as e:
            logging.exception("❌ Failed to split text and add metadata")
            raise e

    def _store_embeddings(self, chunks):
        try:
            if os.path.exists(os.path.join(self.faiss_dir, "index.faiss")):
                # Load existing FAISS index
                db: VectorStore = FAISS.load_local(self.faiss_dir, self.embedding_model,
                                                   allow_dangerous_deserialization=True)
                db.add_documents(chunks)
                logging.info("✅ Added new documents to existing FAISS index")
            else:
                # Create new FAISS index
                db = FAISS.from_documents(chunks, self.embedding_model)
                logging.info("✅ Created new FAISS index")

            # Save updated or new FAISS index
            db.save_local(self.faiss_dir)
            logging.info(f"✅ FAISS index saved at {self.faiss_dir}")
        except Exception as e:
            logging.exception("❌ Failed to store embeddings")
            raise e