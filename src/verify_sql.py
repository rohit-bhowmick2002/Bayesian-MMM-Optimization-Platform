import sqlite3
import pandas as pd

def verify_db():
    print("🔍 Verifying SQL Warehouse...")
    db_path = 'data/processed/mmm_warehouse.db'
    try:
        conn = sqlite3.connect(db_path)
        # Check tables
        tables = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table';", conn)
        print(f"Tables found: {tables['name'].tolist()}")
        
        if 'fct_weekly_marketing' in tables['name'].tolist():
            count = pd.read_sql_query("SELECT COUNT(*) as cnt FROM fct_weekly_marketing", conn)
            print(f"Row count in fct_weekly_marketing: {count['cnt'][0]}")
            
            # Show top columns
            info = pd.read_sql_query("PRAGMA table_info(fct_weekly_marketing)", conn)
            print(f"Columns: {info['name'].tolist()[:10]}...")
            
        conn.close()
        print("✅ Database verification successful.")
    except Exception as e:
        print(f"❌ Database error: {e}")

if __name__ == "__main__":
    verify_db()
