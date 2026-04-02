import pandas as pd

print("Loading the full cohort dataset...")
# 1. Load the massive dataset you just built
df = pd.read_csv("IndiaCAN_Full_Cohort_Dataset.csv")

# 2. Rename the ID column to match his exact wording
df.rename(columns={'Patient_Barcode': 'patient_id'}, inplace=True)

# 3. Add the missing modality columns (Placeholders for your next steps)
df['Gene variant'] = "Pending GDC MAF Download"
df['imaging'] = "Pending TCIA API Access"
df['proteomics'] = "Pending PDC Mapping (Optional)"

# 4. Reorder the columns to put his exact requested format at the VERY front
all_columns = df.columns.tolist()

# The specific columns he asked for to act as the "anchor" of the table
sir_format_front = ['patient_id', 'Gene variant', 'imaging', 'proteomics']

# Remove these from the main list to prevent duplicates
for col in sir_format_front:
    if col in all_columns:
        all_columns.remove(col)

# Recombine: Sir's format first, then your clinical data, then the 60,000 RNA-seq genes
final_column_order = sir_format_front + all_columns

# Apply the new order
df_formatted = df[final_column_order]

# 5. Save the perfectly formatted table
output_name = "IndiaCAN_MTP_Final_Table.csv"
df_formatted.to_csv(output_name, index=False)

print(f"\nSUCCESS! Table formatted exactly to specs and saved as {output_name}")
print("\nFirst 5 columns of your new table:")
# This prints just the headers and top row to prove it works
print(df_formatted.iloc[:, :5].head(1))