import pandas as pd
import numpy as np

def distribute_monthly_to_daily(df, year_col='Year', month_col='Month', value_cols=None):
    """
    Distributes monthly values across days in that month.
    """
    daily_rows = []
    for _, row in df.iterrows():
        year = int(row[year_col])
        month = int(row[month_col])
        start_date = pd.Timestamp(year=year, month=month, day=1)
        end_date = start_date + pd.offsets.MonthEnd(0)
        days_in_month = end_date.day
        
        date_range = pd.date_range(start_date, end_date)
        for date in date_range:
            daily_row = {'Date': date}
            for col in value_cols:
                daily_row[col] = row[col] / days_in_month
            daily_rows.append(daily_row)
            
    return pd.DataFrame(daily_rows)

def aggregate_to_weekly(df, date_col='Date', value_cols=None, agg_func='sum'):
    """
    Aggregates daily data to weekly grain.
    Weeks end on Sunday.
    """
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    # Resample to weekly, using 'W-SUN' to end on Sunday
    weekly_df = df.set_index(date_col)[value_cols].resample('W-SUN').agg(agg_func).reset_index()
    return weekly_df
