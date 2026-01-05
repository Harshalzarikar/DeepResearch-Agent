import os
from tavily import TavilyClient
from dotenv import load_dotenv

# --- IMPORT THE OPTIMIZER ---
# Since this file is in 'src/nodes/', we import from 'src.utils'
from src.utils import to_toon

load_dotenv()

# Initialize Tavily
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def researcher_node(state: dict):
    """
    The Researcher Worker:
    1. Receives a query.
    2. Searches Web (Tavily).
    3. Optimizes data (TOON) with Visual Proof.
    4. Returns result.
    """
    
    # Note: This node receives a custom input from the 'Map' step, 
    # not the full AgentState. It receives {"query": "some search string"}
    query = state.get('query')
    print(f"🕵️ [Researcher] Searching for: '{query}'...")
    
    try:
        # 1. RAW DATA (From Tavily)
        # We fetch results as standard JSON
        response = tavily.search(query=query, max_results=3)
        raw_results = response.get('results', [])
        
        # 2. OPTIMIZED DATA (TOON) 📉
        # This converts the heavy JSON into lightweight TOON format
        optimized_context = to_toon(raw_results)

        # --- 3. 👁️ VISUAL PROOF BLOCK (For Demo/Debugging) ---
        # This prints the comparison directly to your terminal
        print("\n" + "="*50)
        print(f"👀 VISUALIZING TOON PROCESS for: '{query}'")
        print("-" * 20)
        
        # Show the "Heavy" JSON (first 100 chars only to keep it clean)
        # We remove newlines just for the preview to fit it on one line
        json_preview = str(raw_results)[:100].replace('\n', '') 
        print(f"🔴 BEFORE (JSON): {json_preview}...")
        
        # Show the "Light" TOON (first 100 chars)
        toon_preview = optimized_context[:100].replace('\n', '\\n')
        print(f"🟢 AFTER  (TOON): {toon_preview}...")
        
        # Show the Math (Compression Stats)
        raw_len = len(str(raw_results))
        opt_len = len(optimized_context)
        
        if raw_len > 0:
            saved = raw_len - opt_len
            percent = (saved / raw_len) * 100
        else:
            saved = 0
            percent = 0
        
        print("-" * 20)
        print(f"📉 COMPRESSION: {raw_len} -> {opt_len} chars (Saved {percent:.1f}%)")
        print("="*50 + "\n")
        # -----------------------------------------------------

        # 4. Return the optimized text
        # We wrap it in a header so the Writer knows which query this came from
        final_output = f"--- Source: {query} ---\n{optimized_context}\n\n"
        
        return {"research_data": [final_output]}
        
    except Exception as e:
        print(f"❌ [Researcher Error]: {e}")
        return {"research_data": [f"Error searching for {query}: {str(e)}"]}