# llm_agent.py

# Libraries for NLP Intent Classification (lightweight LLM simulation)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
import re

# 1. Define Intents and Training Data
# This is the "knowledge" the agent is trained on.
training_data = [
    # SIMULATE_LOAN Intents
    ("Can I afford a 50 lakh home loan?", "SIMULATE_LOAN"),
    ("Simulate a mortgage for 7000000 rupees.", "SIMULATE_LOAN"),
    ("What would the payment be for a 1 million loan?", "SIMULATE_LOAN"),
    ("How much EMI for 60 lakh?", "SIMULATE_LOAN"),
    
    # GET_NET_WORTH Intents
    ("What is my net worth today?", "GET_NET_WORTH"),
    ("Show me my assets and liabilities.", "GET_NET_WORTH"),
    ("What is my total wealth?", "GET_NET_WORTH"),
    ("Analyze my finances now.", "GET_NET_WORTH"),

    # NEW: ANOMALY_DETECTION Intents
    ("Check my transactions for any unusual spending.", "ANOMALY_DETECTION"),
    ("Is there any suspicious activity?", "ANOMALY_DETECTION"),
    ("Flag any strange transactions.", "ANOMALY_DETECTION"),
    ("Did I spend too much this month?", "ANOMALY_DETECTION"),
]

# Separate texts (X) and labels (y)
X_train = [item[0] for item in training_data]
y_train = [item[1] for item in training_data]

# 2. Build and Train the Pipeline
model_pipeline = Pipeline([
    ('tfidf', TfidfVectorizer()),
    ('clf', SVC(kernel='linear', probability=True))
])

print("Training NLP Intent Classifier...")
model_pipeline.fit(X_train, y_train)
print("Training Complete.")


def get_agent_response(user_query: str) -> dict:
    """
    1. Predicts the user's intent using the trained model.
    2. Extracts structured parameters (like loan amount) using regex if needed.
    3. Returns a structured command dictionary for the backend router.
    """
    
    # 1. Predict Intent
    intent = model_pipeline.predict([user_query])[0]
    entities = {}
    
    if intent == "SIMULATE_LOAN":
        # Regex to capture numbers and units (lakh, million)
        match = re.search(r'(\d+(\.\d*)?)\s*(lakh|million|thousand|rupee|rs)?', user_query.lower())
        
        if match:
            number_str = match.group(1)
            unit = match.group(3)
            
            try:
                number = float(number_str)
            except ValueError:
                number = 0.0

            # Simple Scaling Logic
            amount = number
            if unit == 'lakh':
                amount = number * 100000.0
            elif unit == 'million':
                amount = number * 1000000.0
            elif unit == 'thousand':
                amount = number * 1000.0
            
            # Validation: Only pass the amount if it's a large, realistic amount
            if amount >= 100000.0: 
                entities['amount'] = amount
            else:
                # Default if extraction is ambiguous
                entities['amount'] = 5000000.0 

    # 2. Return Structured Command
    return {
        "query": user_query,
        "intent": intent,
        "parameters": entities
    }