import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run_eda():
    print("Starting EDA...")
    df = pd.read_parquet('data/processed/mmm_weekly_dataset.parquet')
    
    os.makedirs('reports/figures', exist_ok=True)
    
    # 1. Sales Trend with Special Sales
    plt.figure(figsize=(12, 6))
    plt.plot(df['date'], df['GMV'], label='Weekly GMV', color='blue')
    special_sales = df[df['is_special_sale'] == 1]
    plt.scatter(special_sales['date'], special_sales['GMV'], color='red', label='Special Sale', zorder=5)
    plt.title('Weekly GMV and Special Sales')
    plt.xlabel('Date')
    plt.ylabel('GMV')
    plt.legend()
    plt.savefig('reports/figures/sales_trend.png')
    plt.close()
    
    # 2. Marketing Spend Over Time
    media_cols = ['TV', 'Digital', 'Sponsorship', 'Content Marketing', 'Online marketing', ' Affiliates', 'SEM', 'Radio', 'Other']
    plt.figure(figsize=(12, 6))
    for col in media_cols:
        if df[col].sum() > 0:
            plt.plot(df['date'], df[col], label=col)
    plt.title('Marketing Spend Over Time')
    plt.xlabel('Date')
    plt.ylabel('Spend')
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig('reports/figures/marketing_spend.png')
    plt.close()
    
    # 3. Correlation Matrix
    plt.figure(figsize=(10, 8))
    corr_cols = ['GMV'] + media_cols + ['is_special_sale', 'search_interest']
    corr = df[corr_cols].corr()
    sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm')
    plt.title('Correlation Matrix')
    plt.tight_layout()
    plt.savefig('reports/figures/correlation_matrix.png')
    plt.close()
    
    print("EDA complete. Figures saved to reports/figures/")

if __name__ == "__main__":
    run_eda()
