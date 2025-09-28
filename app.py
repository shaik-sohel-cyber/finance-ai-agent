# app.py

from flask import Flask, request, jsonify
from flask_cors import CORS 
import requests
import json
import time 

# Import necessary local modules
from llm_agent import get_agent_response       # NLP Intent Classifier
from financial_logic import simulate_loan_affordability # Loan Math/Logic
from security_module import decrypt_data, encrypt_data # Encryption/Decryption utilities

app = Flask(__name__)
# Crucial: Allows the index.html frontend to communicate with this backend API
CORS(app) 

# --- Gemini API Configuration ---
API_KEY = "AIzaSyCVxLFq9uQGKT2r3FURXIeNlZOWnpCXSc0" # Leave as-is for the Canvas environment
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"
# --------------------------------

# --- Placeholder User Data (Used only by SIMULATE_LOAN DTI check) ---
USER_FINANCIAL_PROFILE = {
    "annual_income": 1200000.00, # Annual Income (e.g., ₹12,00,000)
    "existing_debt_emi": 20000.00, # Existing Monthly Debt EMI (e.g., ₹20,000)
}
# ------------------------------------------------------------------


def call_gemini_api(prompt, intent, max_retries=3):
    """Handles the API call to Gemini for analysis with exponential backoff and sets system instruction."""
    
    headers = {'Content-Type': 'application/json'}
    
    # 1. Set System Instruction based on Intent
    if intent == "GET_NET_WORTH":
        sys_instruction = "You are a concise financial analysis assistant. Calculate Net Worth (Assets minus Liabilities), summarize changes, and state the final net worth clearly. Use INR for currency."
    elif intent == "ANOMALY_DETECTION":
        sys_instruction = "You are a fraud and anomaly detection specialist. Scan the provided financial records. Identify any unusual amounts, duplicate transactions, or significant spending spikes compared to other records. Present your findings clearly with the suspicious records highlighted."
    else:
        sys_instruction = "You are a general AI assistant."

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "systemInstruction": {"parts": [{"text": sys_instruction}]},
        "tools": [{"google_search": {}}]
    }
    
    # 2. API Call Logic
    for attempt in range(max_retries):
        try:
            url = f"{GEMINI_API_URL}?key={API_KEY}" if API_KEY else GEMINI_API_URL
            response = requests.post(url, headers=headers, data=json.dumps(payload))
            response.raise_for_status() 
            
            result = response.json()
            text = result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', 'API Error: No text generated.')
            return text
            
        except requests.exceptions.HTTPError as e:
            if attempt < max_retries - 1 and e.response.status_code in [429, 500, 503]:
                wait_time = 2 ** attempt
                time.sleep(wait_time)
            else:
                return f"Error: Failed to connect to Gemini API. HTTP Status: {e.response.status_code}"
        except Exception as e:
            return f"Error: An unexpected error occurred during API call: {e}"
    return "Error: Maximum retries exceeded."


# Helper function to process and decrypt records (used by multiple intents)
def get_decrypted_records(financial_records_plain):
    """Simulates the secure pipeline: encrypts incoming data and immediately decrypts it."""
    decrypted_records = []
    for record in financial_records_plain:
        try:
            # Simulate ENCRYPTION (as if saving to DB)
            type_enc = encrypt_data(record.get("type"))
            value_enc = encrypt_data(str(record.get("value")))
            
            # Simulate DECRYPTION (as if retrieving from DB for analysis)
            decrypted_records.append({
                "date": record.get("date"),
                "type": decrypt_data(type_enc),
                "description": record.get("description"),
                "value": float(decrypt_data(value_enc))
            })
        except Exception:
            continue
    return decrypted_records


@app.route('/ask_agent', methods=['POST'])
def ask_agent():
    try:
        data = request.get_json()
        user_query = data.get('query')
        financial_records_plain = data.get('financial_records', []) 
        
        if not user_query:
            return jsonify({"error": "No query provided"}), 400

        # 1. LLM Agent: Get structured command (Intent Recognition)
        structured_command = get_agent_response(user_query)
        intent = structured_command['intent']
        params = structured_command.get('parameters', {})
        
        # 2. Intent Router: Execute logic based on intent
        
        # INTENT 1: LOAN SIMULATION (Local Math)
        if intent == "SIMULATE_LOAN":
            # This is the fast, deterministic logic (local calculation)
            loan_amount = params.get('amount', 5000000.0) 
            result = simulate_loan_affordability(
                loan_amount=loan_amount,
                annual_income=USER_FINANCIAL_PROFILE['annual_income'],
                existing_debt_emi=USER_FINANCIAL_PROFILE['existing_debt_emi']
            )
            return jsonify({"status": "success", "intent": intent, "data": result})

        
        # INTENT 2 & 3: NET WORTH & ANOMALY DETECTION (Live AI Analysis)
        elif intent in ["GET_NET_WORTH", "ANOMALY_DETECTION"]:
            # This block handles both Gemini API calls

            if not financial_records_plain:
                 return jsonify({"status": "error", "message": "Please input financial records in the Data Consolidation tab before asking for analysis."}), 400

            # Step A: Securely Decrypt Records
            decrypted_records = get_decrypted_records(financial_records_plain)
            data_string = json.dumps(decrypted_records, indent=2)
            
            # Step B: Set Prompt based on specific intent
            if intent == "GET_NET_WORTH":
                prompt = f"Analyze the following records to calculate Net Worth, summarize changes, and highlight the current status. Records: {data_string}"
            else: # ANOMALY_DETECTION
                prompt = f"Analyze the following transactions for unusual activity or spikes in amount/frequency. Only list the suspicious transactions. Records: {data_string}"
            
            # Step C: Call Live Gemini API
            gemini_response = call_gemini_api(prompt, intent)
            
            return jsonify({
                "status": "success", 
                "intent": intent, 
                "data": {"analysis": gemini_response, "decrypted_data_count": len(decrypted_records)}
            })


        # Default response for unhandled intents
        return jsonify({
            "status": "success",
            "intent": intent,
            "message": f"Intent '{intent}' recognized. Logic is not yet implemented.",
        })

    except Exception as e:
        app.logger.error(f"API Error processing query: {e}")
        return jsonify({"error": "Internal Server Error during processing."}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)