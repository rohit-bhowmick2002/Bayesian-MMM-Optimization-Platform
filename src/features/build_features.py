import pandas as pd
import numpy as np
from adstock import geometric_adstock
from saturation import log_saturation

def build_features():
    print("Building features...")
    df = pd.read_parquet('data/processed/mmm_weekly_dataset.parquet')
    
    media_cols = ['TV', 'Digital', 'Sponsorship', 'Content Marketing', 'Online marketing', ' Affiliates', 'SEM', 'Radio', 'Other']
    
    # Apply Adstock (example alpha=0.5 for all)
    for col in media_cols:
        df[f'{col}_adstock'] = geometric_adstock(df[col].values, alpha=0.5)
        
    # Apply Saturation (example log)
    for col in media_cols:
        df[f'{col}_saturated'] = log_saturation(df[f'{col}_adstock'])
        
    # Trend and Seasonality (already in processed, but let's ensure they are ready)
    # Binary monthly indicators
    month_dummies = pd.get_dummies(df['month'], prefix='month', drop_first=True)
    df = pd.concat([df, month_dummies], axis=1)
    
    # Save model ready dataset
    output_path = 'data/processed/model_ready_dataset.parquet'
    df.to_parquet(output_path, index=False)
    print(f"Feature engineering complete. Dataset saved to {output_path}")

if __name__ == "__main__":
    build_features()
