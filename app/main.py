from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from app.agents.document_processor import DocumentProcessor
from app.agents.query_handler import QueryHandler
from app.models.schemas import QueryRequest
import logging


logging.basicConfig(level=logging.INFO)


class MultiAgentApp:
    def __init__(self):
        self.app = FastAPI()
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["http://localhost:5173"], # React dev server
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],)
        self.doc_processor = DocumentProcessor()
        self.query_handler = QueryHandler()
        self._setup_routes()

    def _setup_routes(self):
        @self.app.post("/upload")
        async def upload(files: List[UploadFile] = File(...)):  # Accept multiple files
            results = []
            for file in files:
                try:
                    result = await self.doc_processor.process_and_store(file)
                    results.append({file.filename: result})
                except Exception as e:
                    logging.exception(f"Upload failed for {file.filename}")
                    results.append({file.filename: f"❌ Error: {str(e)}"})
            return {"results": results}

        @self.app.post("/query")
        async def query(request: QueryRequest):
            try:
                result = self.query_handler.handle_query(request)
                return {"response": result}
            except Exception as e:
                logging.exception("Query failed")
                raise HTTPException(status_code=500, detail=f"❌ Error while querying: {str(e)}")

multi_agent_app = MultiAgentApp()
app = multi_agent_app.app
