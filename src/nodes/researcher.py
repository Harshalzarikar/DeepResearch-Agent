import os
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

# Initialize Tavily
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def researcher_node(state: dict):
    # Note: This node receives a custom input from the 'Map' step, 
    # not the full AgentState. It receives {"query": "some search string"}
    
    query = state['query']
    print(f"🕵️ [Researcher] Searching for: '{query}'...")
    
    try:
        # Search using Tavily
        response = tavily.search(query=query, max_results=3)
        context = "\n".join([r['content'] for r in response['results']])
        
        # Format the result nicely
        result_text = f"--- Source: {query} ---\n{context}\n\n"
        
        # Return it to be added to the 'research_data' list in the main state
        return {"research_data": [result_text]}
        
    except Exception as e:
        print(f"❌ [Researcher Error]: {e}")
        return {"research_data": [f"Error searching for {query}"]}