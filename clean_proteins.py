from Bio.PDB import PDBParser, PDBIO, Select

# This class tells the computer: "Only keep the Protein parts"
class ProteinSelect(Select):
    def accept_residue(self, residue):
        # Keep only standard amino acids (the protein)
        # Reject water (HOH) and heteroatoms (HETATM)
        return 1 if residue.id[0] == " " else 0

def clean_pdb(input_file):
    parser = PDBParser(QUIET=True)
    structure = parser.get_structure("protein", input_file)
    io = PDBIO()
    io.set_structure(structure)
    
    output_file = input_file.replace(".pdb", "_clean.pdb")
    io.save(output_file, ProteinSelect())
    print(f"Cleaned: {output_file}")

if __name__ == "__main__":
    # List of files we downloaded earlier
    files_to_clean = [
        "COVID-19_Main_Protease_6LU7.pdb",
        "Diabetes_PTP1B_1PZS.pdb",
        "Alzheimers_AChE_1ACJ.pdb"
    ]
    
    for pdb_file in files_to_clean:
        try:
            clean_pdb(pdb_file)
        except Exception as e:
            print(f"Error cleaning {pdb_file}: {e}")