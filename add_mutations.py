import pandas as pd

print("--- Step 1: Loading MAF file (this may take 1-2 minutes) ---")
# Using usecols makes it much faster and prevents memory overload
maf = pd.read_csv(
    "/mnt/newvolume/IndiaCAN_Data/TCGA-HNSC_mutations.maf.gz", 
    sep='\t', 
    comment='#', 
    usecols=['Hugo_Symbol', 'Tumor_Sample_Barcode']
)

# The MAF barcode looks like TCGA-KU-A6H8-01A... We just need the first 12 chars
maf['patient_id'] = maf['Tumor_Sample_Barcode'].str[:12]

print("--- Step 2: Aggregating mutations per patient ---")
# Group by patient to get a list of their mutated genes
mutations_per_patient = maf.groupby('patient_id')['Hugo_Symbol'].unique()

def format_mutations(gene_array):
    # Join the first 3 mutated genes, and summarize the rest
    genes = list(gene_array)
    if len(genes) > 3:
        return ", ".join(genes[:3]) + f" (+{len(genes)-3} more)"
    return ", ".join(genes)

mutation_dict = mutations_per_patient.apply(format_mutations).to_dict()

print("--- Step 3: Updating the Master Table ---")
final_df = pd.read_csv("IndiaCAN_MTP_Final_Table.csv")

# Replace the placeholder with the actual mutation data
final_df['Gene variant'] = final_df['patient_id'].map(mutation_dict).fillna("No Mutations Found")

final_df.to_csv("IndiaCAN_MTP_Final_Table.csv", index=False)
print("\n✅ SUCCESS! MTP Table is fully updated.")

# Let's peek at the final result
print("\nFirst 5 columns of your finalized table:")
print(final_df.iloc[:, :5].head(1))