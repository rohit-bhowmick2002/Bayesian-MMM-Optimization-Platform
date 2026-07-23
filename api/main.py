import pandas as pd
import numpy as np
from scipy.optimize import minimize
from pymc_marketing.mmm import MMM
import os
import pickle

def optimize_budget(total_budget, mmm_model, df_context):
    """
    Production-ready budget optimization using scipy.
    """
    channels = mmm_model.channel_columns
    
    def objective(spends):
        # Create context for prediction
        X_df = df_context.copy()
        for i, col in enumerate(channels):
            X_df[col] = spends[i]
            
        preds = mmm_model.predict(X_df)
        # Average across samples if needed
        if len(preds.shape) >= 2:
            mean_sales = preds.mean()
        else:
            mean_sales = preds
        return -float(mean_sales)

    # Constraint: sum of spends == total_budget
    cons = ({'type': 'eq', 'fun': lambda x: np.sum(x) - total_budget})
    
    # Bounds: Min 0, Max total_budget (or historical max * 1.5)
    bounds = [(0, total_budget) for _ in range(len(channels))]
    
    # Start from current allocation if possible, else equal
    x0 = np.ones(len(channels)) * (total_budget / len(channels))
    
    res = minimize(objective, x0, method='SLSQP', bounds=bounds, constraints=cons)
    return res.x, -res.fun

# Update the API part
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="MMM & Budget Optimization API")
model = None
df_context = None

@app.on_event("startup")
def startup():
    global model, df_context
    try:
        model = MMM.load('models/mmm_improved.nc')
        df_context = pd.read_parquet('data/processed/model_ready_dataset.parquet').tail(1)
        print("Model and context loaded.")
    except Exception as e:
        print(f"Startup error: {e}")

class OptimizeRequest(BaseModel):
    total_budget: float

@app.post("/optimize")
def run_optimization_api(request: OptimizeRequest):
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    optimal_spends, max_sales = optimize_budget(request.total_budget, model, df_context)
    
    allocation = {col: float(optimal_spends[i]) for i, col in enumerate(model.channel_columns)}
    
    return {
        "total_budget": request.total_budget,
        "optimal_allocation": allocation,
        "predicted_sales": float(max_sales)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
