from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import shutil
import os
import asyncio
from fastapi.middleware.cors import CORSMiddleware
# Import your existing brain
from src.graph import graph
from src.tools.ingest import ingest_documents

# Initialize App
app = FastAPI(
    title="Deep Research Agent API",
    description="An Autonomous Agent API that combines Web Search (Tavily) with Internal RAG (Gemini).",
    version="1.0"
)
# 👇 ADD THIS BLOCK
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Allow React to connect
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# --- Data Models (Pydantic) ---
class ResearchRequest(BaseModel):
    topic: str

class ResearchResponse(BaseModel):
    final_report: str
    file_path: str

# --- Endpoints ---

@app.get("/")
def home():
    return {"message": "Deep Research Agent API is Running 🚀"}

@app.post("/ingest")
async def ingest_knowledge(file: UploadFile = File(...)):
    """
    Upload a PDF file to the server and ingest it into the Vector DB.
    """
    file_location = f"data.pdf"
    
    # 1. Save the uploaded file locally
    try:
        with open(file_location, "wb+") as file_object:
            shutil.copyfileobj(file.file, file_object)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    # 2. Trigger the Ingestion Logic (your existing tool)
    try:
        # Running synchronously because ingest is a heavy blocking operation
        ingest_documents(file_location)
        return {"status": "success", "message": f"Successfully ingested {file.filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

@app.post("/research", response_model=ResearchResponse)
async def run_research(request: ResearchRequest):
    """
    Trigger the Autonomous Agent to research a topic.
    """
    print(f"🚀 API Request: {request.topic}")
    
    initial_state = {
        "topic": request.topic,
        "queries": [],
        "rag_query": "",
        "research_data": [],
        "final_report": "",
        "file_path": ""
    }
    
    try:
        # Run the LangGraph (It is already async!)
        result = await graph.ainvoke(initial_state)
        
        return {
            "final_report": result['final_report'],
            "file_path": result.get('file_path', 'Not saved')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)