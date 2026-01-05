# evaluate_ragas.py
import os
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision
from datasets import Dataset
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

# 1. Setup Gemini for Ragas
# Ragas needs an LLM (Judge) and Embeddings to do the math.
gemini_judge = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
gemini_embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")

def run_ragas_audit(query, context_list, agent_answer):
    print(f"🚀 Starting RAGAS Evaluation for: '{query}'")

    # 2. Prepare Data (Ragas expects a HuggingFace Dataset format)
    data_samples = {
        'question': [query],
        'answer': [agent_answer],
        'contexts': [context_list],  # Must be a list of lists
        # 'ground_truth': ["..."] # Optional: Add if you have a perfect answer key
    }
    dataset = Dataset.from_dict(data_samples)

    # 3. Run Evaluation
    # We test for:
    # - Faithfulness: Did it hallucinate? (0.0 to 1.0)
    # - Answer Relevancy: Did it actually answer the user? (0.0 to 1.0)
    score = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy],
        llm=gemini_judge,
        embeddings=gemini_embeddings
    )

    # 4. Print Professional Report
    df = score.to_pandas()
    print("\n📊 RAGAS SCORECARD:")
    print(f"-------------------")
    print(f"✅ Faithfulness:    {df['faithfulness'][0]:.2f} / 1.0")
    print(f"✅ Relevancy:       {df['answer_relevancy'][0]:.2f} / 1.0")
    print(f"-------------------")
    
    if df['faithfulness'][0] < 0.5:
        print("🚨 ALERT: High Hallucination Detected!")
    else:
        print("🟢 STATUS: Safe & Grounded.")

if __name__ == "__main__":
    # 1. Define the Question (Variable 'q') <--- YOU MISSED THIS
    q = "What is the price of cotton?"

    # 2. Define the Context (Truth)
    ctx = ["Cotton prices in Akola are trading at ₹6,800 per quintal due to low arrivals."]
    
    # 3. Define the Answer (Correct)
    ans = "The current trading price of cotton in Akola is ₹6,800."

    # 4. Run the Audit
    run_ragas_audit(q, ctx, ans)