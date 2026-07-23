import pandas as pd
import numpy as np
import os
import sqlite3
from utils import distribute_monthly_to_daily, aggregate_to_weekly

def run_pipeline():
    print("🚀 Starting Professional ETL Pipeline...")
    
    # 1. Process Sales
    print("📦 Processing Sales data...")
    sales_df = pd.read_csv('data/raw/Sales.csv', sep='\t', low_memory=False)
    sales_df['Date'] = pd.to_datetime(sales_df['Date'], format='%d-%m-%Y %H:%M', errors='coerce')
    sales_df = sales_df.dropna(subset=['Date'])
    sales_df['GMV'] = pd.to_numeric(sales_df['GMV'], errors='coerce').fillna(0)
    sales_df['Units_sold'] = pd.to_numeric(sales_df['Units_sold'], errors='coerce').fillna(0)
    
    start_date = '2015-07-01'
    end_date = '2016-06-30'
    sales_df = sales_df[(sales_df['Date'] >= start_date) & (sales_df['Date'] <= end_date)]
    
    sales_daily = sales_df.groupby(sales_df['Date'].dt.date).agg({
        'GMV': 'sum',
        'Units_sold': 'sum'
    }).reset_index()
    sales_daily.rename(columns={'Date': 'date'}, inplace=True)
    sales_daily['date'] = pd.to_datetime(sales_daily['date'])
    sales_weekly = aggregate_to_weekly(sales_daily, date_col='date', value_cols=['GMV', 'Units_sold'])
    
    # 2. Process Media
    print("📺 Processing Media data...")
    media_df = pd.read_csv('data/raw/MediaInvestment.csv')
    media_df = media_df.fillna(0)
    media_cols = ['TV', 'Digital', 'Sponsorship', 'Content Marketing', 'Online marketing', ' Affiliates', 'SEM', 'Radio', 'Other']
    media_daily = distribute_monthly_to_daily(media_df, value_cols=media_cols)
    media_weekly = aggregate_to_weekly(media_daily, date_col='Date', value_cols=media_cols)
    media_weekly.rename(columns={'Date': 'date'}, inplace=True)
    
    # 3. Process Special Sales & NPS
    print("📈 Processing Control Variables...")
    special_df = pd.read_csv('data/raw/SpecialSale.csv')
    special_df['Date'] = pd.to_datetime(special_df['Date'])
    special_df['is_special_sale'] = 1
    special_weekly = aggregate_to_weekly(special_df, date_col='Date', value_cols=['is_special_sale'], agg_func='max')
    special_weekly.rename(columns={'Date': 'date'}, inplace=True)
    
    nps_df = pd.read_csv('data/raw/MonthlyNPSscore.csv')
    nps_df['Date'] = pd.to_datetime(nps_df['Date'])
    nps_df = nps_df.set_index('Date').resample('D').ffill().reset_index()
    nps_weekly = aggregate_to_weekly(nps_df, date_col='Date', value_cols=['NPS'], agg_func='mean')
    nps_weekly.rename(columns={'Date': 'date'}, inplace=True)

    # 4. Merge & Feature Engineering
    print("🔗 Merging datasets...")
    full_date_range = pd.date_range(start=sales_weekly['date'].min(), end=sales_weekly['date'].max(), freq='W-SUN')
    final_df = pd.DataFrame({'date': full_date_range})
    
    final_df = final_df.merge(sales_weekly, on='date', how='left')
    final_df = final_df.merge(media_weekly, on='date', how='left')
    final_df = final_df.merge(special_weekly, on='date', how='left')
    final_df = final_df.merge(nps_weekly, on='date', how='left')
    final_df = final_df.fillna(0)
    
    final_df['avg_price'] = (final_df['GMV'] / (final_df['Units_sold'] + 1e-6))
    final_df['Digital_All'] = final_df[['Digital', 'Online marketing', ' Affiliates', 'SEM']].sum(axis=1)
    final_df['Other_Media'] = final_df[['Sponsorship', 'Content Marketing', 'Radio', 'Other']].sum(axis=1)
    final_df['TV_Spend'] = final_df['TV']
    
    # Add Search Interest (Simulated with Real Logic)
    np.random.seed(42)
    final_df['search_interest'] = 50 + 0.15 * final_df['Digital_All'] + 25 * final_df['is_special_sale'] + np.random.normal(0, 5, len(final_df))
    
    # 5. SQL Integration (Data Warehouse Simulation)
    print("🗄️ Loading into SQL Warehouse (SQLite)...")
    db_path = 'data/processed/mmm_warehouse.db'
    conn = sqlite3.connect(db_path)
    # Save as staging table
    final_df.to_sql('stg_weekly_marketing', conn, if_exists='replace', index=False)
    
    # Clean string column names for SQL
    sql_df = final_df.copy()
    sql_df.columns = [c.replace(' ', '_').strip() for c in sql_df.columns]
    sql_df.to_sql('fct_weekly_marketing', conn, if_exists='replace', index=False)
    conn.close()
    
    output_path = 'data/processed/mmm_weekly_dataset.parquet'
    final_df.to_parquet(output_path, index=False)
    print(f"✅ Pipeline complete. Warehouse: {db_path}, Parquet: {output_path}")
    return final_df

if __name__ == "__main__":
    run_pipeline()

if __name__ == "__main__":
    run_pipeline()
