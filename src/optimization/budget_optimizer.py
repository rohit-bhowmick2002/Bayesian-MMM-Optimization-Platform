import pandas as pd
import numpy as np
from scipy.optimize import minimize
from pymc_marketing.mmm import MMM
import os
import pickle

def optimize_budget(total_budget, channels, mmm_model):
    """
    Optimizes budget allocation across channels to maximize predicted sales.
    """
    # Load the processed data to get the original structure
    df_original = pd.read_parquet('data/processed/model_ready_dataset.parquet')
    
    # Objective function: -Total Predicted Sales
    def objective(spends):
        # Create a dataframe with the same structure as training data
        X_df = df_original[mmm_model.channel_columns + mmm_model.control_columns + [mmm_model.date_column]].copy()
        
        # Set all spend rows to the target spends (uniform across time for this simple optimization)
        for i, col in enumerate(channels):
            X_df[col] = spends[i]
        
        # predict returns a numpy array or xarray
        preds = mmm_model.predict(X_df)
        if hasattr(preds, 'mean'):
            return -float(preds.mean())
        return -float(np.mean(preds))

    # Constraints: sum(spends) == total_budget
    cons = ({'type': 'eq', 'fun': lambda x: np.sum(x) - total_budget})
    
    # Bounds: spends >= 0
    bounds = [(0, total_budget) for _ in range(len(channels))]
    
    # Initial guess: equal distribution
    x0 = np.ones(len(channels)) * (total_budget / len(channels))
    
    res = minimize(objective, x0, method='SLSQP', bounds=bounds, constraints=cons)
    
    return res.x, -res.fun

def run_optimization():
    print("Loading model for optimization...")
    # Since pickle failed earlier but mmm.save() worked, we should load using mmm.load()
    # But wait, MMM class might not have a load method in this version.
    # Actually, from pymc_marketing.mmm import MMM; mmm = MMM.load(path)
    try:
        from pymc_marketing.mmm import MMM
        mmm = MMM.load('models/mmm_trained.nc')
    except Exception as e:
        print(f"Could not load model: {e}")
        return

    channels = mmm.channel_columns
    total_budget = 100.0 # Example budget in same units as spend
    
    print(f"Optimizing budget of {total_budget} across {channels}...")
    optimal_spends, max_sales = optimize_budget(total_budget, channels, mmm)
    
    print("Optimization results:")
    for i, col in enumerate(channels):
        print(f"  {col}: {optimal_spends[i]:.2f}")
    print(f"Predicted Sales: {max_sales:.2f}")
    
    # Save results
    results_df = pd.DataFrame({
        'Channel': channels,
        'Optimal_Spend': optimal_spends
    })
    results_df.to_csv('reports/optimal_budget.csv', index=False)

if __name__ == "__main__":
    run_optimization()
