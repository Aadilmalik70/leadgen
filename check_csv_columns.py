"""
Quick script to check what columns are in your CSV file.
This helps identify the exact column name Apollo uses for company website.
"""
import pandas as pd

CSV_FILE = "apollo-contacts-export (1).csv"

try:
    df = pd.read_csv(CSV_FILE)

    print("\n" + "="*70)
    print("CSV COLUMN ANALYSIS")
    print("="*70 + "\n")

    print(f"Total columns: {len(df.columns)}")
    print(f"Total rows: {len(df)}\n")

    print("All column names:")
    print("-" * 70)
    for i, col in enumerate(df.columns, 1):
        print(f"{i:3d}. {col}")

    print("\n" + "="*70)
    print("WEBSITE-RELATED COLUMNS")
    print("="*70 + "\n")

    # Find website-related columns
    website_columns = [col for col in df.columns if 'website' in col.lower() or 'url' in col.lower()]

    if website_columns:
        for col in website_columns:
            sample_values = df[col].dropna().head(3).tolist()
            print(f"Column: {col}")
            print(f"Sample values:")
            for val in sample_values:
                print(f"  - {val}")
            print()
    else:
        print("⚠️ No columns with 'website' or 'url' in the name found!")
        print("\nSearching for domain-like patterns in all columns...")

        # Check first row for domain patterns
        for col in df.columns:
            sample = str(df[col].iloc[0]) if len(df) > 0 else ""
            if any(tld in sample.lower() for tld in ['.com', '.net', '.org', '.io', 'http']):
                print(f"\nPossible website column: {col}")
                print(f"Sample value: {sample}")

    print("\n" + "="*70)
    print("FIRST ROW SAMPLE")
    print("="*70 + "\n")

    if len(df) > 0:
        first_row = df.iloc[0].to_dict()
        for key, value in list(first_row.items())[:10]:  # Show first 10 fields
            print(f"{key}: {value}")

except FileNotFoundError:
    print(f"❌ File not found: {CSV_FILE}")
    print("Please update the CSV_FILE variable with the correct path.")
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
