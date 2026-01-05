from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from src.state import AgentState

# --- IMPORT THE OPTIMIZER ---
from src.utils import to_toon

# Path to the Vector Database (must match where ingest.py saved it)
DB_PATH = "./workspace/chroma_db"

def rag_node(state: dict):
    """
    Worker Node that searches the local Vector Database.
    Now optimized with TOON serialization to save tokens.
    """
    # Get the query. If the Planner was smart, it sent a specific 'query'.
    # If not, we fallback to the general 'topic'.
    query = state.get('query', state.get('topic', ''))
    
    print(f"📚 [RAG Agent] Searching internal docs for: '{query}'...")
    
    try:
        # 1. Setup Embeddings & VectorDB
        embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
        vectorstore = Chroma(persist_directory=DB_PATH, embedding_function=embeddings)
        
        # 2. Retrieve Documents
        # Search for top 5 relevant chunks
        docs = vectorstore.similarity_search(query, k=5)
        
        if not docs:
            return {"research_data": [f"--- Internal Docs ---\nNo data found for: {query}\n"]}

        # 3. CONVERT TO LIST OF DICTS (Required for TOON)
        # We extract content + metadata to create a structured list
        raw_results = []
        for doc in docs:
            raw_results.append({
                "content": doc.page_content,
                "source": doc.metadata.get("source", "unknown"),
                "page": doc.metadata.get("page", "N/A")
            })

        # 4. OPTIMIZE: Convert List[Dict] -> TOON 📉
        optimized_context = to_toon(raw_results)

        # --- 5. 👁️ VISUAL PROOF BLOCK (Same as Researcher) ---
        print("\n" + "="*50)
        print(f"👀 RAG OPTIMIZATION PROOF for: '{query}'")
        print("-" * 20)
        
        # Show Heavy JSON (First 100 chars)
        json_preview = str(raw_results)[:100].replace('\n', '') 
        print(f"🔴 BEFORE (JSON): {json_preview}...")
        
        # Show Light TOON (First 100 chars)
        toon_preview = optimized_context[:100].replace('\n', '\\n')
        print(f"🟢 AFTER  (TOON): {toon_preview}...")
        
        # Compression Stats
        raw_len = len(str(raw_results))
        opt_len = len(optimized_context)
        
        if raw_len > 0:
            saved = ((raw_len - opt_len) / raw_len) * 100
        else:
            saved = 0
            
        print("-" * 20)
        print(f"📉 COMPRESSION: {raw_len} -> {opt_len} chars (Saved {saved:.1f}%)")
        print("="*50 + "\n")
        # -----------------------------------------------------

        # 6. Return the Optimized Result
        formatted_result = (
            f"--- 📄 INTERNAL DOCUMENT SOURCE (High Priority) ---\n"
            f"Query: {query}\n"
            f"{optimized_context}\n"
            f"---------------------------------------------------\n"
        )
        
        return {"research_data": [formatted_result]}

    except Exception as e:
        print(f"❌ [RAG Error]: {e}")
        return {"research_data": [f"Error in RAG retrieval: {e}"]}