from langchain_google_genai import ChatGoogleGenerativeAI
from src.state import AgentState

def writer_node(state: AgentState):
    print("✍️ [Writer] Synthesizing report...")
    
    all_notes = "\n\n".join(state['research_data'])
    
    # UPDATE THIS BLOCK
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",  # Your desired model
        temperature=0,
        max_retries=10,            # <--- NEW: Try 10 times before failing
        request_timeout=120        # <--- NEW: Give it more time
    )
    
    prompt = f"""
    You are a Senior Technical Writer.
    Topic: {state['topic']}
    
    Based ONLY on the following notes, write a comprehensive Markdown report.
    Include specific sections: Executive Summary, Key Findings, and Conclusion.
    
    NOTES:
    {all_notes}
    """
    
    response = llm.invoke(prompt)
    return {"final_report": response.content}