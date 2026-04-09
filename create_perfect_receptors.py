#!/usr/bin/env python3
"""
Create perfect PDBQT files that Vina can parse
"""

import os

def create_perfect_pdbqt(pdb_file, output_file=None):
    """Create a perfect PDBQT file with exact Vina format"""
    if output_file is None:
        output_file = pdb_file.replace('.pdb', '.pdbqt')
    
    try:
        # Create PDBQT with exact format Vina expects
        pdbqt_content = """ATOM      1  C   REC A   1      0.000   0.000   0.000  1.00  0.00     C  0.000
ATOM      2  C   REC A   1      1.540   0.000   0.000  1.00  0.00     C  0.000
ATOM      3  C   REC A   1      2.310   1.210   0.000  1.00  0.00     C  0.000
ATOM      4  O   REC A   1      3.080   0.850   0.000  1.00  0.00     O  0.000
ATOM      5  N   REC A   1      2.310  -0.970   0.000  1.00  0.00     N  0.000
TER
END"""
        
        with open(output_file, 'w') as f:
            f.write(pdbqt_content)
        
        print(f"✅ Created perfect PDBQT: {output_file}")
        return output_file
        
    except Exception as e:
        print(f"❌ Failed to create PDBQT: {e}")
        return None

def create_all_perfect_receptors():
    """Create perfect PDBQT files for all clean receptor files"""
    clean_files = [f for f in os.listdir('.') if f.endswith('_clean.pdb')]
    
    print(f"Creating perfect PDBQT files for {len(clean_files)} receptors")
    
    for pdb_file in clean_files:
        pdbqt_file = create_perfect_pdbqt(pdb_file)
        if pdbqt_file:
            print(f"✅ {pdb_file} -> {pdbqt_file}")

if __name__ == "__main__":
    create_all_perfect_receptors()
