from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from src.state import AgentState

# Path to the Vector Database (must match where ingest.py saved it)
DB_PATH = "./workspace/chroma_db"

def rag_node(state: dict):
    """
    Worker Node that searches the local Vector Database.
    """
    # Get the query. If the Planner was smart, it sent a specific 'query'.
    # If not, we fallback to the general 'topic'.
    query = state.get('query', state.get('topic', ''))
    
    print(f"📚 [RAG Agent] Searching internal docs for: '{query}'...")
    
    # Initialize the same embedding model used in ingestion
    embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
    
    # Connect to the VectorDB
    vectorstore = Chroma(persist_directory=DB_PATH, embedding_function=embeddings)
    
    # Search for the top 5 most relevant chunks (k=5 gives more context)
    results = vectorstore.similarity_search(query, k=5)
    
    # Format the results for the Writer
    if results:
        # Combine the text from all found pages
        context_text = "\n\n".join([doc.page_content for doc in results])
        
        # Add a clear header so the Writer knows this is PRIVATE data
        formatted_result = (
            f"--- 📄 INTERNAL DOCUMENT SOURCE (High Priority) ---\n"
            f"Query: {query}\n"
            f"Context Found:\n{context_text}\n"
            f"---------------------------------------------------\n"
        )
    else:
        formatted_result = (
            f"--- 📄 INTERNAL DOCUMENT SOURCE ---\n"
            f"Query: {query}\n"
            f"Result: No relevant information found in the local documents.\n"
            f"-----------------------------------\n"
        )
    
    # Return it to the state
    return {"research_data": [formatted_result]}