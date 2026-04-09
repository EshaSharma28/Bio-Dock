#!/usr/bin/env python3
"""
Prepare receptor files for AutoDock Vina
Converts clean PDB files to PDBQT format
"""

import os
import subprocess
from Bio.PDB import PDBParser, PDBIO, Select

class ReceptorPrep:
    def __init__(self):
        self.parser = PDBParser()
        self.io = PDBIO()
    
    def prepare_receptor(self, pdb_file, output_file=None):
        """Prepare receptor PDBQT file from clean PDB"""
        if output_file is None:
            output_file = pdb_file.replace('.pdb', '.pdbqt')
        
        try:
            # Parse PDB structure
            structure = self.parser.get_structure('receptor', pdb_file)
            
            # Keep only protein atoms
            class ProteinSelect(Select):
                def accept_atom(self, atom):
                    return atom.element != 'H'  # Remove hydrogens
            
            # Save cleaned structure
            self.io.set_structure(structure)
            self.io.save(output_file, ProteinSelect())
            
            # Convert to PDBQT using Open Babel
            cmd = ["obabel", output_file, "-opdbqt", "-O", output_file, "-h"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                print(f"✅ Prepared receptor: {output_file}")
                return output_file
            else:
                print(f"❌ Open Babel conversion failed: {result.stderr}")
                return None
                
        except Exception as e:
            print(f"❌ Receptor preparation failed: {e}")
            return None

def prepare_all_receptors():
    """Prepare all receptor files"""
    prep = ReceptorPrep()
    
    # Find all clean PDB files
    clean_files = [f for f in os.listdir('.') if f.endswith('_clean.pdb')]
    
    print(f"Found {len(clean_files)} clean receptor files")
    
    for pdb_file in clean_files:
        print(f"Preparing {pdb_file}...")
        pdbqt_file = prep.prepare_receptor(pdb_file)
        
        if pdbqt_file:
            print(f"✅ {pdb_file} -> {pdbqt_file}")
        else:
            print(f"❌ Failed to prepare {pdb_file}")

if __name__ == "__main__":
    prepare_all_receptors()
