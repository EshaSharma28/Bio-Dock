#!/usr/bin/env python3
"""
Ligand Preparation Module
Converts SMILES strings to PDBQT format for AutoDock Vina
"""

from rdkit import Chem
from rdkit.Chem import AllChem, rdMolAlign
from rdkit.Chem.rdmolfiles import MolToPDBBlock, MolToMolBlock
import os
import subprocess
import argparse
import json
from typing import Optional, Tuple, Dict, Any

class LigandPreparator:
    """Handle ligand preparation from SMILES to PDBQT format"""
    
    def __init__(self, output_dir: str = "."):
        self.output_dir = output_dir
        self.molecule = None
        self.smiles = None
        
    def smiles_to_mol(self, smiles: str) -> Optional[Chem.Mol]:
        """Convert SMILES to RDKit molecule object"""
        try:
            # Remove whitespace and convert to uppercase
            smiles = smiles.strip().upper()
            
            # Create molecule from SMILES
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                raise ValueError(f"Could not parse SMILES: {smiles}")
            
            # Add hydrogens
            mol = Chem.AddHs(mol)
            
            # Generate 3D coordinates
            AllChem.EmbedMolecule(mol, randomSeed=42)
            
            # Optimize geometry
            AllChem.UFFOptimizeMolecule(mol)
            
            self.molecule = mol
            self.smiles = smiles
            
            print(f"✅ Successfully converted SMILES to 3D molecule")
            print(f"   SMILES: {smiles}")
            print(f"   Atoms: {mol.GetNumAtoms()}")
            print(f"   Bonds: {mol.GetNumBonds()}")
            
            return mol
            
        except Exception as e:
            print(f"❌ Error converting SMILES to molecule: {e}")
            return None
    
    def mol_to_pdb(self, mol: Chem.Mol, filename: str) -> bool:
        """Convert RDKit molecule to PDB format"""
        try:
            pdb_block = MolToPDBBlock(mol)
            
            with open(filename, 'w') as f:
                f.write(pdb_block)
            
            print(f"✅ Saved PDB file: {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving PDB file: {e}")
            return False
    
    def pdb_to_pdbqt(self, pdb_file: str, pdbqt_file: str) -> bool:
        """Convert PDB to PDBQT using MGLTools prepare_ligand4.py"""
        try:
            # Check if prepare_ligand4.py exists (MGLTools)
            prepare_ligand_cmd = [
                "prepare_ligand4.py",
                "-l", pdb_file,
                "-o", pdbqt_file,
                "-U", "nphs",  # Keep non-polar hydrogens
                "-A", "hydrogens"  # Add hydrogens
            ]
            
            # Try to run MGLTools prepare_ligand4.py
            try:
                result = subprocess.run(prepare_ligand_cmd, 
                                      capture_output=True, 
                                      text=True, 
                                      check=True)
                print(f"✅ Converted PDB to PDBQT using MGLTools")
                return True
                
            except (subprocess.CalledProcessError, FileNotFoundError):
                print("⚠️ MGLTools not found, using Open Babel as fallback")
                
                # Fallback to Open Babel
                babel_cmd = [
                    "obabel",
                    pdb_file,
                    "-opdbqt",
                    "-O", pdbqt_file,
                    "-h"  # Add hydrogens
                ]
                
                try:
                    result = subprocess.run(babel_cmd, 
                                          capture_output=True, 
                                          text=True, 
                                          check=True)
                    print(f"✅ Converted PDB to PDBQT using Open Babel")
                    return True
                    
                except (subprocess.CalledProcessError, FileNotFoundError):
                    print("⚠️ Open Babel not found, using simple PDB to PDBQT conversion")
                    return self._simple_pdb_to_pdbqt(pdb_file, pdbqt_file)
                    
        except Exception as e:
            print(f"❌ Error converting PDB to PDBQT: {e}")
            return False
    
    def _simple_pdb_to_pdbqt(self, pdb_file: str, pdbqt_file: str) -> bool:
        """Simple PDB to PDBQT conversion (adds basic charges)"""
        try:
            with open(pdb_file, 'r') as f:
                pdb_content = f.read()
            
            # Simple conversion - add PDBQT format
            pdbqt_content = []
            for line in pdb_content.split('\n'):
                if line.startswith('ATOM') or line.startswith('HETATM'):
                    # Add partial charge (simplified)
                    modified_line = line[:80] + "  0.00  0.00"
                    pdbqt_content.append(modified_line)
                elif line.startswith('TER'):
                    pdbqt_content.append(line)
            
            with open(pdbqt_file, 'w') as f:
                f.write('\n'.join(pdbqt_content))
            
            print(f"✅ Simple PDB to PDBQT conversion completed")
            return True
            
        except Exception as e:
            print(f"❌ Error in simple PDB to PDBQT conversion: {e}")
            return False
    
    def prepare_ligand(self, smiles: str, output_name: str = None) -> Optional[str]:
        """Complete ligand preparation pipeline"""
        if output_name is None:
            output_name = "ligand"
        
        # Convert SMILES to molecule
        mol = self.smiles_to_mol(smiles)
        if mol is None:
            return None
        
        # Generate filenames
        pdb_file = f"{output_name}.pdb"
        pdbqt_file = f"{output_name}.pdbqt"
        
        # Convert to PDB
        if not self.mol_to_pdb(mol, pdb_file):
            return None
        
        # Convert to PDBQT
        if not self.pdb_to_pdbqt(pdb_file, pdbqt_file):
            return None
        
        print(f"✅ Ligand preparation completed: {pdbqt_file}")
        return pdbqt_file
    
    def get_molecule_info(self) -> Dict[str, Any]:
        """Get information about the prepared molecule"""
        if self.molecule is None:
            return {}
        
        info = {
            "smiles": self.smiles,
            "num_atoms": self.molecule.GetNumAtoms(),
            "num_bonds": self.molecule.GetNumBonds(),
            "molecular_weight": Chem.rdMolDescriptors.CalcExactMolWt(self.molecule),
            "logp": Chem.rdMolDescriptors.CalcCrippenDescriptors(self.molecule)[0],
            "num_rotatable_bonds": Chem.rdMolDescriptors.CalcNumRotatableBonds(self.molecule)
        }
        
        return info

def make_aspirin_pdbqt():
    """Default function for aspirin preparation (backward compatibility)"""
    aspirin_smiles = "CC(=O)OC1=CC=CC=C1C(=O)O"
    preparator = LigandPreparator()
    return preparator.prepare_ligand(aspirin_smiles, "aspirin")

def prepare_from_smiles(smiles: str, output_name: str = "ligand") -> Optional[str]:
    """Prepare ligand from SMILES string"""
    preparator = LigandPreparator()
    return preparator.prepare_ligand(smiles, output_name)

def validate_smiles(smiles: str) -> Tuple[bool, str]:
    """Validate SMILES string"""
    try:
        mol = Chem.MolFromSmiles(smiles.strip())
        if mol is None:
            return False, "Invalid SMILES format"
        
        # Check for reasonable molecule size
        if mol.GetNumAtoms() > 200:
            return False, "Molecule too large (>200 atoms)"
        
        if mol.GetNumAtoms() < 2:
            return False, "Molecule too small (<2 atoms)"
        
        return True, "Valid SMILES"
        
    except Exception as e:
        return False, f"SMILES validation error: {str(e)}"

def main():
    """Command line interface"""
    parser = argparse.ArgumentParser(description="Prepare ligand from SMILES for docking")
    parser.add_argument("smiles", help="SMILES string of the ligand")
    parser.add_argument("-o", "--output", default="ligand", help="Output filename prefix")
    parser.add_argument("-v", "--validate", action="store_true", help="Only validate SMILES")
    parser.add_argument("-i", "--info", action="store_true", help="Show molecule information")
    
    args = parser.parse_args()
    
    if args.validate:
        is_valid, message = validate_smiles(args.smiles)
        print(f"Validation: {'✅' if is_valid else '❌'} {message}")
        return
    
    # Prepare ligand
    preparator = LigandPreparator()
    pdbqt_file = preparator.prepare_ligand(args.smiles, args.output)
    
    if pdbqt_file:
        print(f"✅ Successfully prepared ligand: {pdbqt_file}")
        
        if args.info:
            info = preparator.get_molecule_info()
            print("\n📊 Molecule Information:")
            for key, value in info.items():
                print(f"   {key.replace('_', ' ').title()}: {value}")
    else:
        print("❌ Failed to prepare ligand")

if __name__ == "__main__":
    main()
