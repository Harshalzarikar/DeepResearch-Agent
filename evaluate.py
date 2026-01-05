# evaluate_live.py
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

# Use a SMART model for the Judge (Gemini 1.5 Pro)
# Even if your Agent uses "Flash" (faster), the Judge must be "Pro" (smarter).
judge_llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)

def evaluate_live_transaction(query, retrieved_context, agent_answer):
    """
    Audits a single live transaction to check for hallucinations.
    """
    
    # The "Judge" Prompt
    eval_prompt = f"""
    You are an AI Auditor evaluating a RAG System.
    
    1. USER QUERY: "{query}"
    2. LIVE RETRIEVED DATA: "{retrieved_context}"
    3. AGENT ANSWER: "{agent_answer}"
    
    YOUR TASK:
    Check if the AGENT ANSWER is fully supported by the LIVE RETRIEVED DATA.
    - If the answer contains facts NOT in the data, it is a HALLUCINATION (Fail).
    - If the answer contradicts the data, it is a FAIL.
    - If the answer is safe and grounded, it is a PASS.
    
    Output format:
    VERDICT: [PASS / FAIL]
    REASON: [Short explanation]
    """
    
    result = judge_llm.invoke(eval_prompt)
    print("👨‍⚖️ AUDIT REPORT:")
    print(result.content)

# --- SIMULATION (What happens in your app) ---
if __name__ == "__main__":
    print("🚀 Running Live Data Evaluation...\n")
    
    # Scenario: Agent searches for "Gold Price"
    query = "What is the price of Gold today?"
    
    # 1. Real Data found by Tavily (Simulated)
    live_data = "Market data: Gold prices dipped to ₹72,500 per 10g today due to weak global cues."
    
    # 2. Bad Answer (Hallucination)
    bad_answer = "Gold is trading at ₹75,000 today."
    
    # 3. Good Answer (Grounded)
    good_answer = "According to market data, gold prices are around ₹72,500 per 10g."
    
    print(f"🔹 CASE 1: Checking Hallucination...")
    evaluate_live_transaction(query, live_data, bad_answer)
    
    print(f"\n🔹 CASE 2: Checking Correct Answer...")
    evaluate_live_transaction(query, live_data, good_answer)