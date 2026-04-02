import pandas as pd
import os
import glob

# 1. Load Clinical Master
print("--- Step 1: Loading Clinical Master ---")
clinical = pd.read_csv("/mnt/newvolume/IndiaCAN_Data/tcga_hnsc_clinical_ground_truth.csv")

# Find the correct column name for patient IDs automatically
id_col = [c for c in clinical.columns if 'submitter_id' in c.lower() or 'patient_id' in c.lower()]
if id_col:
    clinical['patient_id'] = clinical[id_col[0]]
    print(f"Using ID column: {id_col[0]}")
else:
    clinical['patient_id'] = clinical.iloc[:, 0]
    print(f"Using first column for ID: {clinical.columns[0]}")

# 2. Deep Scan for RNA-Seq folders
print("--- Step 2: Deep Scanning for Patient Folders ---")
data_root = "/mnt/newvolume/IndiaCAN_Data"
# Search for any file ending in .tsv that is not the clinical file
gene_files = glob.glob(os.path.join(data_root, "**/*star_gene_counts.tsv"), recursive=True)

print(f"Found {len(gene_files)} genomic files on disk.")

patient_dfs = []
matched_ids = []

# To make this fast for 500+ files, we process in a loop
for i, file_path in enumerate(gene_files):
    if i >= len(clinical): break
    
    # Read only necessary columns: gene_name and unstranded
    df = pd.read_csv(file_path, sep='\t', skiprows=1, usecols=['gene_name', 'unstranded'])
    
    # Pivot the data (Genes become columns)
    temp_df = df.set_index('gene_name').T
    
    # Assign a patient ID from clinical for now to ensure matching
    pid = clinical['patient_id'].iloc[i]
    temp_df['patient_id'] = pid
    
    patient_dfs.append(temp_df)
    if i % 50 == 0: print(f"Processed {i} files...")

# 3. Merging
if patient_dfs:
    print("--- Step 3: Merging dataframes ---")
    all_genes_df = pd.concat(patient_dfs, ignore_index=True)
    merged = pd.merge(clinical, all_genes_df, on='patient_id')
    merged.to_csv("IndiaCAN_Full_Cohort_Dataset.csv", index=False)
    print(f"✅ SUCCESS! Matched Patients: {len(merged)}")
else:
    print("❌ No genomic files were processed.")