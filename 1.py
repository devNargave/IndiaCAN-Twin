import requests
import json
import os

print("--- Querying GDC API for latest TCGA-HNSC Mutations ---")

# 1. Ask the API for the current file ID
files_endpoint = "https://api.gdc.cancer.gov/files"
filters = {
    "op": "and",
    "content": [
        {"op": "in", "content": {"field": "cases.project.project_id", "value": ["TCGA-HNSC"]}},
        {"op": "in", "content": {"field": "data_category", "value": ["Simple Nucleotide Variation"]}},
        {"op": "in", "content": {"field": "data_type", "value": ["Masked Somatic Mutation"]}},
        {"op": "in", "content": {"field": "access", "value": ["open"]}}
    ]
}

params = {
    "filters": json.dumps(filters), 
    "fields": "file_id,file_name", 
    "format": "JSON", 
    "size": "10"
}

try:
    response = requests.get(files_endpoint, params=params)
    data = response.json()
    
    target_file_id = None
    target_file_name = None
    
    # Look for the new "ensemble_masked" file instead of mutect2
    for file in data['data']['hits']:
        if 'ensemble_masked' in file['file_name'].lower() and file['file_name'].endswith('.maf.gz'):
            target_file_id = file['file_id']
            target_file_name = file['file_name']
            break
            
    if target_file_id:
        print(f"[+] Found Active File UUID: {target_file_id}")
        print(f"[+] Original Filename: {target_file_name}")
        
        # Save it with a clean, easy-to-read name
        save_path = "/mnt/newvolume/IndiaCAN_Data/TCGA-HNSC_mutations.maf.gz"
        print(f"\nDownloading directly to {save_path}...")
        print("Please wait, this might take 1-2 minutes depending on your Wi-Fi...")
        
        # 2. Download the actual file
        download_endpoint = f"https://api.gdc.cancer.gov/data/{target_file_id}"
        dl_resp = requests.get(download_endpoint, stream=True)
        
        with open(save_path, 'wb') as f:
            for chunk in dl_resp.iter_content(chunk_size=8192):
                if chunk: 
                    f.write(chunk)
                    
        print("\n✅ SUCCESS! The Master MAF file is now safely in your folder.")
    else:
        print("\n[!] Could not locate the ensemble_masked file. API returned these files instead:")
        for f in data['data']['hits']:
            print(f"  - {f.get('file_name', 'Unknown')}")

except Exception as e:
    print(f"\n[!] An error occurred: {e}")