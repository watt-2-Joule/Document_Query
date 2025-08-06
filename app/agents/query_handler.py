import logging
import os
from langchain_huggingface.embeddings.huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores.faiss import FAISS
from langchain_community.llms import HuggingFaceHub
from langchain_openai import OpenAI
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain.chains.combine_documents.stuff import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain
from dotenv import load_dotenv

load_dotenv()
key = os.getenv('GROQ_API_Key')

class QueryHandler:
    def __init__(self):
        self.faiss_dir = "backend/vector_store/faiss_index"
        self.embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

    def handle_query(self, request):
        try:
            retriever = self._get_retriever()
            llm = ChatGroq(model="gemma2-9b-it", groq_api_key= key)

            prompt = PromptTemplate.from_template(
                """You are a helpful assistant. Answer the question using only the context below.
                
                Context:
                {context}

                Question:
                {input}

                Answer:"""
            )

            doc_chain = create_stuff_documents_chain(llm=llm, prompt=prompt)
            rag_chain = create_retrieval_chain(
                retriever=retriever,
                combine_docs_chain=doc_chain
            )

            result = rag_chain.invoke({"input": request.query})
            logging.info("✅ Successfully processed query")
            return result["answer"] if isinstance(result, dict) else result

        except Exception as e:
            logging.exception("❌ Query handling failed")
            raise

    def _get_retriever(self):
        db = FAISS.load_local(
            folder_path=self.faiss_dir,
            embeddings=self.embedding_model,
            allow_dangerous_deserialization=True
        )
        return db.as_retriever()

    def _load_llm(self, model_name: str):
        model = model_name.lower()
        if model == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            return OpenAI(openai_api_key=api_key, temperature=0)
        elif model == "huggingface":
            token = os.getenv("HUGGINGFACE_API_KEY")
            return HuggingFaceHub(repo_id="google/flan-t5-large", huggingfacehub_api_token=token)
        elif model == "groq":
            key = os.getenv("GROQ_API_KEY")
            return ChatGroq(model="gemma2-9b-it", groq_api_key=key)
        elif model =="google":
            key = os.getenv("GOOGLE_API_KEY")
            return ChatGoogleGenerativeAI(model = "gemini-1.5-pro-latest", google_api_key=key)
        else:
            raise ValueError(f"❌ Unsupported LLM model: {model_name}")
