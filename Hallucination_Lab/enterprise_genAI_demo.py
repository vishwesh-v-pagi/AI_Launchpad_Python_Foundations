from pathlib import Path
 
def retrieve_document(filename):
    """Read the company document and return its contents."""
 
    file_path = Path(filename)
 
    if not file_path.exists():
        print("Document not found!")
        return None
 
    content = file_path.read_text(encoding="utf-8")
 
    print("\n--- RETRIEVED COMPANY DOCUMENT ---")
    print(content)
 
    return content
 
 
# Test the retrieval component
company_context = retrieve_document("leave_policy.txt")
 
import os
import requests
from dotenv import load_dotenv
 
# 1. Load API configuration
load_dotenv()
 
API_KEY = os.getenv("OPENAI_API_KEY")
 
MODEL = "openai.gpt-5.6-sol"
 
URL = "https://openai.generative.engine.capgemini.com/v1/chat/completions"
 
if not API_KEY:
    raise ValueError("OPENAI_API_KEY missing in .env")
 
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}
 
# 2. Employee question
question = "How many annual leave days do employees receive?"
 
# 3. Function to ask OpenAI
def ask_openai(prompt):
 
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_completion_tokens": 500
    }
 
    response = requests.post(
        URL,
        headers=HEADERS,
        json=payload,
        timeout=120
    )
 
    response.raise_for_status()
 
    result = response.json()
 
    # Track token consumption
    usage = result.get("usage", {})
 
    print("\nInput Tokens:", usage.get("prompt_tokens", "N/A"))
    print("Output Tokens:", usage.get("completion_tokens", "N/A"))
    print("Total Tokens:", usage.get("total_tokens", "N/A"))
 
    return (
        result["choices"][0]["message"]["content"]
        or "[No response]"
    )
 
 
# 4. Generate answer using retrieved document
try:
 
    if company_context:
 
        prompt = f"""
Answer the employee's question using ONLY the
company policy provided below.
 
If the answer is not available, say:
"This information is not available in the policy."
 
Do not guess or invent information.
 
COMPANY POLICY:
{company_context}
 
EMPLOYEE QUESTION:
{question}
"""
 
        print("\n--- OPENAI RESPONSE ---")
        print(ask_openai(prompt))
 
    else:
        print("Company document not available.")
 
except requests.exceptions.HTTPError as e:
    print("\nAPI ERROR:", e)
    print("DETAILS:", e.response.text)
 
except requests.exceptions.RequestException as e:
    print("\nCONNECTION ERROR:", e)
 
except Exception as e:
    print("\nERROR:", e)