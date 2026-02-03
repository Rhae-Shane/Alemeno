import pandas as pd
import os

def debug_excel():
    files = ['customer_data.xlsx', 'loan_data.xlsx']
    for f in files:
        if os.path.exists(f):
            print(f"Reading {f}...")
            try:
                df = pd.read_excel(f, nrows=5)
                print(f"Columns: {df.columns.tolist()}")
                print(df.head())
            except Exception as e:
                print(f"Error reading {f}: {e}")
        else:
            print(f"File {f} not found.")

if __name__ == "__main__":
    debug_excel()
