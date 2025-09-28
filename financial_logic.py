# financial_logic.py

def calculate_loan_emi(P: float, R_annual: float, T_years: int) -> float:
    """
    Calculates the Equated Monthly Installment (EMI) for a loan using the Amortization formula.
    P = Principal, R_annual = Annual Rate (%), T_years = Tenure (years)
    """
    # Defensive check against non-positive input
    if R_annual <= 0 or T_years <= 0:
        # If no interest or tenure, return simple division (or 0 if P is 0)
        return P / (T_years * 12) if T_years else P if P > 0 else 0

    r_monthly = R_annual / 12 / 100  # Convert annual percentage rate to monthly decimal rate
    n_months = T_years * 12

    # Amortization Formula: EMI = P * [r * (1 + r)^n] / [(1 + r)^n - 1]
    # This formula calculates the fixed monthly payment needed to repay the loan over the tenure.
    numerator = r_monthly * (1 + r_monthly)**n_months
    denominator = (1 + r_monthly)**n_months - 1
        
    emi = P * (numerator / denominator)
    return emi

def simulate_loan_affordability(loan_amount: float, annual_income: float, existing_debt_emi: float, 
                                interest_rate: float = 7.5, tenure_years: int = 20) -> dict:
    """
    Simulates a loan scenario and determines affordability based on DTI ratio (Debt-to-Income).
    This function represents the 'forecasting' and 'strategic guidance' required by the problem statement.
    """
    
    monthly_income = annual_income / 12
    # The DTI cap is the key affordability metric (set to 40% based on common banking standards)
    DTI_CAP = 40.0 
    
    # 1. Calculate Proposed Loan EMI using the formula
    new_loan_emi = calculate_loan_emi(loan_amount, interest_rate, tenure_years)
    
    # 2. Calculate DTI Metrics (DTI = (Total Monthly Debt / Gross Monthly Income) * 100)
    total_new_monthly_debt = existing_debt_emi + new_loan_emi
    
    # Handle zero/negative income case
    if monthly_income <= 0:
        verdict = "Income data suggests insufficient funds to process a loan request."
        is_affordable = False
        new_dti = "N/A"
    else:
        new_dti = (total_new_monthly_debt / monthly_income) * 100
        
        # 3. Affordability Decision
        if new_dti <= DTI_CAP:
            verdict = "AFFORDABLE: The new monthly payment keeps your Debt-to-Income ratio well within bank limits."
            is_affordable = True
        else:
            verdict = f"NOT AFFORDABLE: The new monthly payment exceeds the recommended DTI cap of {DTI_CAP}%."
            is_affordable = False

    return {
        "is_affordable": is_affordable,
        "loan_emi": round(new_loan_emi, 2),
        "new_dti_percentage": round(new_dti, 2) if isinstance(new_dti, float) else new_dti,
        "verdict": verdict,
        "details": {
            "loan_amount": loan_amount,
            "interest_rate": interest_rate,
            "tenure_years": tenure_years,
            "monthly_income": round(monthly_income, 2),
            "existing_debt_emi": existing_debt_emi
        }
    }
