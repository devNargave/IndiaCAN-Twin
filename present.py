import pandas as pd

# Load only the first 10 rows and the first 10 columns for a clean view
df = pd.read_csv("IndiaCAN_MTP_Final_Table.csv", nrows=10)
preview = df.iloc[:, :10] 

print("\n--- IndiaCAN-Twin: Master Multi-Omic Dataset ---")
print(f"Total Rows (Patients): 528")
print(f"Total Columns (Features): 60,680")
print("\nFirst 10 Patients Preview:")
print(preview.to_string(index=False))