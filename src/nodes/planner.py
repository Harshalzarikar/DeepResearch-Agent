from langchain_google_genai import ChatGoogleGenerativeAI
from src.state import AgentState
import json

def planner_node(state: AgentState):
    print(f"🧠 [Planner] Thinking about: {state['topic']}")
    
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash",max_retries=10)
    
    # We ask for TWO things: web_queries (list) and rag_query (string)
    prompt = f"""
    You are a Research Lead.
    User Topic: {state['topic']}
    
    You have two teams:
    1. WEB TEAM: Google Search (for public info).
    2. INTERNAL TEAM: Local PDF Reader (for private files, resumes, reports).

    Task:
    - If the user asks about specific details in the document (like phone, email, project names), create a specific 'rag_query' for the Internal Team.
    - If the user needs outside context, create 'web_queries'.
    - If the user implies 'don't search the web', leave 'web_queries' empty.
    
    Return JSON ONLY:
    {{
        "web_queries": ["query1", "query2"],
        "rag_query": "specific question for the internal document"
    }}
    """
    
    response = llm.invoke(prompt)
    
    try:
        # Clean up JSON (Gemini sometimes adds ```json blocks)
        content = response.content.replace("```json", "").replace("```", "").strip()
        plan = json.loads(content)
        
        return {
            "queries": plan.get("web_queries", []),
            "rag_query": plan.get("rag_query", "")
        }
    except Exception as e:
        print(f"⚠️ Planner Error: {e}")
        # Fallback: Just search the topic
        return {"queries": [state['topic']], "rag_query": state['topic']}