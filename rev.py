import requests
import pandas as pd

# 1. Load the GDC cases you just downloaded
print("Loading GDC cases...")
gdc_df = pd.read_csv("cases.tsv", sep="\t") 

# The GDC submitter_id is the TCGA Barcode (e.g., TCGA-BB-4227)
# We drop NA values to be safe, and get the unique list of patients
gdc_patients = set(gdc_df['submitter_id'].dropna().unique())
print(f"Loaded {len(gdc_patients)} unique HNSC patients from GDC.")

# 2. Query TCIA for all TCGA-HNSC imaging patients
tcia_endpoint = "https://services.cancerimagingarchive.net/nbia-api/services/v1/getPatient"

# We MUST tell the server to send the data as JSON, otherwise it crashes
params = {
    "Collection": "TCGA-HNSC",
    "format": "json" 
}

print("Querying TCIA database for imaging records...")
response = requests.get(tcia_endpoint, params=params)

# 3. Process the response
if response.status_code == 200:
    try:
        tcia_data = response.json()
        
        # TCIA calls the barcode 'PatientId'
        tcia_patients = set([patient['PatientId'] for patient in tcia_data])
        print(f"Found {len(tcia_patients)} HNSC patients with imaging in TCIA.")
        
        # 4. Find the intersection (patients who have RNA-seq, Clinical, AND Imaging)
        matched_patients = gdc_patients.intersection(tcia_patients)
        print(f"\nSUCCESS: Found {len(matched_patients)} patients with ALL required modalities!")
        
        # 5. Create your final Step 3 Table
        # Filter your original GDC dataframe to only keep these matched patients
        step3_df = gdc_df[gdc_df['submitter_id'].isin(matched_patients)].copy()
        
        # Add a column to confirm imaging is present
        step3_df['has_imaging'] = True
        
        # Save the matched cohort
        output_filename = "step3_hnsc_matched_imaging.csv"
        step3_df.to_csv(output_filename, index=False)
        print(f"\nSaved matched IndiaCAN-Twin cohort to {output_filename}")

    except ValueError:
        print("\nError: The server did not return JSON. Here is the raw response:")
        # Prints the first 500 characters of the error so we can read it safely
        print(response.text[:500]) 
else:
    print(f"\nError connecting to TCIA: Status Code {response.status_code}")