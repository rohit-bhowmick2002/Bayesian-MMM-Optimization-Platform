import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pymc_marketing.mmm import MMM, GeometricAdstock, HillSaturation
import arviz as az
import pickle
import os
import mlflow
import mlflow.sklearn
from sklearn.metrics import mean_absolute_percentage_error

def train_model():
    print("Loading data for modeling...")
    df = pd.read_parquet('data/processed/model_ready_dataset.parquet')
    df.columns = [c.strip() for c in df.columns]
    
    date_col = 'date'
    target_col = 'GMV'
    channel_cols = ['TV_Spend', 'Digital_All', 'Other_Media']
    control_cols = ['is_special_sale', 'search_interest', 'avg_price', 'NPS']
    
    # Pre-processing: Scale features to help MCMC convergence
    # (PyMC-Marketing does some scaling, but explicit scaling for control variables helps)
    for col in channel_cols + control_cols:
        df[col] = df[col] + 1e-6 # Avoid zeros
        
    # Time-based Split (Out-of-sample validation)
    # Use last 8 weeks for testing
    test_size = 8
    train_df = df.iloc[:-test_size]
    test_df = df.iloc[-test_size:]
    
    X_train = train_df[channel_cols + control_cols + [date_col]]
    y_train = train_df[target_col]
    X_test = test_df[channel_cols + control_cols + [date_col]]
    y_test = test_df[target_col]

    mlflow.set_experiment("MMM_ElecKart_Improved")
    
    with mlflow.start_run():
        print(f"Fitting model on {len(train_df)} weeks. Testing on {len(test_df)} weeks.")
        
        mmm = MMM(
            adstock=GeometricAdstock(l_max=4),
            saturation=HillSaturation(),
            date_column=date_col,
            channel_columns=channel_cols,
            control_columns=control_cols,
            yearly_seasonality=2,
        )
        
        # Fit model
        mmm.fit(X_train, y_train, draws=1000, chains=2, tune=1000, target_accept=0.9)
        
        # 1. Training Metrics
        preds_train = mmm.predict(X_train)
        # Average across samples (first dimension in predict output for some versions)
        if len(preds_train.shape) == 3: # (chains, draws, time)
            y_pred_train = preds_train.mean(axis=(0, 1))
        elif len(preds_train.shape) == 2: # (samples, time)
            y_pred_train = preds_train.mean(axis=0)
        else:
            y_pred_train = preds_train
            
        train_mape = mean_absolute_percentage_error(y_train, y_pred_train)
        mlflow.log_metric("train_mape", train_mape)
        
        # 2. Out-of-sample Validation
        preds_test = mmm.predict(X_test)
        if len(preds_test.shape) == 3:
            y_pred_test = preds_test.mean(axis=(0, 1))
        elif len(preds_test.shape) == 2:
            y_pred_test = preds_test.mean(axis=0)
        else:
            y_pred_test = preds_test
            
        test_mape = mean_absolute_percentage_error(y_test, y_pred_test)
        mlflow.log_metric("test_mape", test_mape)
        print(f"Test MAPE: {test_mape:.4f}")
        
        # 3. Log Parameters
        mlflow.log_param("channels", channel_cols)
        mlflow.log_param("controls", control_cols)
        
        # Save Model
        os.makedirs('models', exist_ok=True)
        model_path = 'models/mmm_improved.nc'
        mmm.save(model_path)
        mlflow.log_artifact(model_path)
        
        # Diagnostics
        summary = az.summary(mmm.fit_result)
        rhat_max = summary['r_hat'].max()
        mlflow.log_metric("max_rhat", rhat_max)
        
        print("Model improved training complete. Logged to MLflow.")

if __name__ == "__main__":
    train_model()
