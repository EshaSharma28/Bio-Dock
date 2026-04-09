import os
import requests

# The 3 specific disease 'Locks' we discussed
protein_targets = {
    "6LU7": "COVID-19_Main_Protease",
    "1PZS": "Diabetes_PTP1B",
    "1ACJ": "Alzheimers_AChE"
}

def download_pdb(pdb_id, name):
    url = f"https://files.rcsb.org/download/{pdb_id}.pdb"
    response = requests.get(url)
    
    if response.status_code == 200:
        filename = f"{name}_{pdb_id}.pdb"
        with open(filename, "w") as f:
            f.write(response.text)
        print(f"Successfully downloaded {name} ({pdb_id})")
    else:
        print(f"Failed to download {pdb_id}")

# Run the download loop
if __name__ == "__main__":
    for pdb_id, name in protein_targets.items():
        download_pdb(pdb_id, name)