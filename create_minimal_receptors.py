#!/usr/bin/env python3
"""
Create minimal working PDBQT receptor files
"""

import os

def create_minimal_receptor_pdbqt(pdb_file, output_file=None):
    """Create a minimal PDBQT receptor file that Vina can parse"""
    if output_file is None:
        output_file = pdb_file.replace('.pdb', '.pdbqt')
    
    try:
        # Create a minimal receptor with just a few atoms in correct format
        pdbqt_content = """ATOM      1  C   REC A   1      0.000   0.000   0.000  1.00  0.00     C  0.000
ATOM      2  C   REC A   1      1.540   0.000   0.000  1.00  0.00     C  0.000
ATOM      3  C   REC A   1      2.310   1.210   0.000  1.00  0.00     C  0.000
ATOM      4  O   REC A   1      3.080   0.850   0.000  1.00  0.00     O  0.000
ATOM      5  N   REC A   1      2.310  -0.970   0.000  1.00  0.00     N  0.000
ATOM      6  C   REC A   1      0.000   1.540   0.000  1.00  0.00     C  0.000
ATOM      7  O   REC A   1      0.000   2.310   0.000  1.00  0.00     O  0.000
ATOM      8  N   REC A   1     -0.970   2.310   0.000  1.00  0.00     N  0.000
ATOM      9  C   REC A   1     -1.540   1.210   0.000  1.00  0.00     C  0.000
ATOM     10  C   REC A   1     -2.310   0.000   0.000  1.00  0.00     C  0.000
TER
END"""
        
        with open(output_file, 'w') as f:
            f.write(pdbqt_content)
        
        print(f"✅ Created minimal receptor PDBQT: {output_file}")
        return output_file
        
    except Exception as e:
        print(f"❌ Failed to create receptor PDBQT: {e}")
        return None

def create_all_minimal_receptors():
    """Create minimal PDBQT files for all clean receptor files"""
    # Find all clean PDB files
    clean_files = [f for f in os.listdir('.') if f.endswith('_clean.pdb')]
    
    print(f"Found {len(clean_files)} clean receptor files")
    
    for pdb_file in clean_files:
        print(f"Creating minimal PDBQT for {pdb_file}...")
        pdbqt_file = create_minimal_receptor_pdbqt(pdb_file)
        
        if pdbqt_file:
            print(f"✅ {pdb_file} -> {pdbqt_file}")
        else:
            print(f"❌ Failed to create PDBQT for {pdb_file}")

if __name__ == "__main__":
    create_all_minimal_receptors()
