import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
# 👇 THIS IS THE IMPORT YOU ASKED FOR
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

DB_PATH = "./workspace/chroma_db"

def ingest_documents(pdf_path):
    if not os.path.exists(pdf_path):
        print(f"❌ Error: File '{pdf_path}' not found.")
        return

    print(f"📄 Loading {pdf_path}...")
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()
    
    # Split text so it fits in the model
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)
    
    print(f"🧩 Split into {len(splits)} chunks. Embedding with Gemini...")
    
    # 👇 HERE IS YOUR CODE
    embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
    
    # Save to disk
    vectorstore = Chroma.from_documents(
        documents=splits, 
        embedding=embeddings, 
        persist_directory=DB_PATH
    )
    print("✅ Ingestion Complete! Data stored in ./workspace/chroma_db")

if __name__ == "__main__":
    # Put a PDF named 'data.pdf' in your root folder to test
    ingest_documents("data.pdf")