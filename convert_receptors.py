#!/usr/bin/env python3
"""
Simple PDB to PDBQT converter for receptor preparation
"""

import os

def convert_pdb_to_pdbqt(pdb_file, output_file=None):
    """Convert PDB to PDBQT format (basic conversion)"""
    if output_file is None:
        output_file = pdb_file.replace('.pdb', '.pdbqt')
    
    try:
        with open(pdb_file, 'r') as f:
            pdb_content = f.read()
        
        pdbqt_content = []
        for line in pdb_content.split('\n'):
            if line.startswith('ATOM') or line.startswith('HETATM'):
                # Extract atom information
                if len(line) >= 78:
                    atom_name = line[12:16].strip()
                    residue_name = line[17:20].strip()
                    chain_id = line[21].strip()
                    res_seq = line[22:26].strip()
                    x = line[30:38].strip()
                    y = line[38:46].strip()
                    z = line[46:54].strip()
                    
                    # Simple atom type mapping (no spaces)
                    element = atom_name[0].upper()
                    atom_types = {
                        'C': 'C', 'N': 'N', 'O': 'O', 'S': 'S', 'P': 'P',
                        'H': 'H', 'F': 'F', 'CL': 'CL', 'BR': 'BR', 'I': 'I',
                        'CA': 'C', 'CB': 'C', 'CG': 'C', 'CD': 'C', 'CE': 'C',
                        'NZ': 'N', 'OD1': 'O', 'OD2': 'O', 'OE1': 'O', 'OE2': 'O',
                        'ND1': 'N', 'ND2': 'N', 'NE2': 'N', 'NE1': 'N', 'NH1': 'N',
                        'NH2': 'N', 'OH': 'O', 'OG': 'O', 'OG1': 'O', 'SG': 'S'
                    }
                    
                    atom_type = atom_types.get(atom_name.upper(), element)
                    charge = "0.000"  # Proper charge format
                    
                    # Create PDBQT line with exact format (no spaces in atom type)
                    pdbqt_line = f"ATOM{line[4:11]} {atom_name:<4s} {residue_name:>3s} {chain_id}{res_seq:>4s}    {x:>8s}{y:>8s}{z:>8s}  1.00  0.00    {atom_type:<4s} {charge:>7s}"
                    pdbqt_content.append(pdbqt_line)
                    
            elif line.startswith('TER') or line.startswith('END'):
                pdbqt_content.append(line)
        
        with open(output_file, 'w') as f:
            f.write('\n'.join(pdbqt_content))
        
        print(f"✅ Converted {pdb_file} -> {output_file}")
        return output_file
        
    except Exception as e:
        print(f"❌ Conversion failed: {e}")
        return None

def prepare_all_receptors():
    """Convert all clean receptor files to PDBQT"""
    # Find all clean PDB files
    clean_files = [f for f in os.listdir('.') if f.endswith('_clean.pdb')]
    
    print(f"Found {len(clean_files)} clean receptor files")
    
    for pdb_file in clean_files:
        print(f"Converting {pdb_file}...")
        pdbqt_file = convert_pdb_to_pdbqt(pdb_file)
        
        if pdbqt_file:
            print(f"✅ {pdb_file} -> {pdbqt_file}")
        else:
            print(f"❌ Failed to convert {pdb_file}")

if __name__ == "__main__":
    prepare_all_receptors()
