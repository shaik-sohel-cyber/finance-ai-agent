# Finance.AI Agent

A personalized financial assistant powered by the Google Gemini API. This agent allows users to consolidate their financial data, analyze their net worth, simulate loan affordability, and detect spending anomalies through a simple conversational interface.

---

## Features

* **Conversational AI:** Ask complex financial questions in plain English.
* **Net Worth Analysis:** Uses the Gemini API to provide a dynamic summary of your assets and liabilities.
* **Loan Simulation:** Instantly calculates loan EMI and affordability based on your Debt-to-Income (DTI) ratio.
* **Anomaly Detection:** Leverages the Gemini API to identify unusual or outlier transactions in your financial records.
* **Secure Data Handling:** Demonstrates an end-to-end encrypted data pipeline for user privacy.

---

## Tech Stack

* **Backend:** Python, Flask
* **AI/LLM:** Google Gemini API
* **NLP (Intent Recognition):** Scikit-learn
* **Frontend:** HTML, Tailwind CSS, JavaScript
* **Charting:** Plotly.js

---

## How to Run Locally

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd FINANCE-AI-AGENT
    ```

2.  **Create a virtual environment and activate it:**
    ```bash
    python -m venv venv
    # On Windows
    .\venv\Scripts\activate
    # On macOS/Linux
    source venv/bin/activate
    ```

3.  **Install the required packages:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the Flask server:**
    ```bash
    python app.py
    ```

5.  Open your web browser and go to `http://127.0.0.1:5000`.