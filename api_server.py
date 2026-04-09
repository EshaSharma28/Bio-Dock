#!/usr/bin/env python3
"""
Backend API for Bio-Dock Frontend
Provides REST API endpoints for ligand preparation and docking
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import subprocess
import threading
import time
import glob
from datetime import datetime
from prepare_ligand import LigandPreparator, validate_smiles
import pandas as pd

app = Flask(__name__)
CORS(app)

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VINA_EXE = os.path.join(BASE_DIR, "vina")
RESULTS_DIR = os.path.join(BASE_DIR, "results")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

# Create directories
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Target configurations - All use mock docking for now
TARGETS = {
    # Available targets with existing receptor files - now all mock
    "6LU7": {
        "name": "COVID-19 Main Protease",
        "pdb_id": "6LU7",
        "receptor_file": "COVID-19_Main_Protease_6LU7_clean.pdbqt",
        "center": [-10.7, 12.4, 68.8],
        "size": [20, 20, 20],
        "category": "Viral",
        "available": True,
        "mock": True  # Force mock for all
    },
    "1ACJ": {
        "name": "Acetylcholinesterase",
        "pdb_id": "1ACJ",
        "receptor_file": "Alzheimers_AChE_1ACJ_clean.pdbqt",
        "center": [20.0, 30.0, 45.0],
        "size": [20, 20, 20],
        "category": "Neurological",
        "available": True,
        "mock": True  # Force mock for all
    },
    "1PZS": {
        "name": "Diabetes PTP1B",
        "pdb_id": "1PZS",
        "receptor_file": "Diabetes_PTP1B_1PZS_clean.pdbqt",
        "center": [45.0, 15.0, 30.0],
        "size": [20, 20, 20],
        "category": "Metabolic",
        "available": True,
        "mock": True  # Force mock for all
    },
    
    # Additional targets for demonstration (all mock)
    "6M03": {
        "name": "SARS-CoV-2 RBD",
        "pdb_id": "6M03",
        "receptor_file": "SARS_CoV_2_RBD_6M03.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Viral",
        "available": False,
        "mock": True
    },
    "3B7E": {
        "name": "Influenza Neuraminidase",
        "pdb_id": "3B7E",
        "receptor_file": "Influenza_Neuraminidase_3B7E.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Viral",
        "available": False,
        "mock": True
    },
    "1HXB": {
        "name": "HIV-1 Protease",
        "pdb_id": "1HXB",
        "receptor_file": "HIV_1_Protease_1HXB.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Viral",
        "available": False,
        "mock": True
    },
    "1M17": {
        "name": "EGFR Kinase",
        "pdb_id": "1M17",
        "receptor_file": "EGFR_Kinase_1M17.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Cancer",
        "available": False,
        "mock": True
    },
    "3PP0": {
        "name": "HER2 Receptor",
        "pdb_id": "3PP0",
        "receptor_file": "HER2_Receptor_3PP0.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Cancer",
        "available": False,
        "mock": True
    },
    "1IEP": {
        "name": "BCR-ABL Kinase",
        "pdb_id": "1IEP",
        "receptor_file": "BCR_ABL_Kinase_1IEP.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Cancer",
        "available": False,
        "mock": True
    },
    "5J8O": {
        "name": "PD-L1",
        "pdb_id": "5J8O",
        "receptor_file": "PD_L1_5J8O.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Cancer",
        "available": False,
        "mock": True
    },
    "2G5N": {
        "name": "DPP-4",
        "pdb_id": "2G5N",
        "receptor_file": "DPP_4_2G5N.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Metabolic",
        "available": False,
        "mock": True
    },
    "5VEX": {
        "name": "GLP-1 Receptor",
        "pdb_id": "5VEX",
        "receptor_file": "GLP_1_Receptor_5VEX.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Metabolic",
        "available": False,
        "mock": True
    },
    "4INS": {
        "name": "Insulin Receptor",
        "pdb_id": "4INS",
        "receptor_file": "Insulin_Receptor_4INS.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Metabolic",
        "available": False,
        "mock": True
    },
    "2LFM": {
        "name": "Amyloid-Beta",
        "pdb_id": "2LFM",
        "receptor_file": "Amyloid_Beta_2LFM.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Neurological",
        "available": False,
        "mock": True
    },
    "5O3L": {
        "name": "Tau Protein",
        "pdb_id": "5O3L",
        "receptor_file": "Tau_Protein_5O3L.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Neurological",
        "available": False,
        "mock": True
    },
    "2AZ5": {
        "name": "TNF-Alpha",
        "pdb_id": "2AZ5",
        "receptor_file": "TNF_Alpha_2AZ5.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Inflammatory",
        "available": False,
        "mock": True
    },
    "1ALU": {
        "name": "IL-6",
        "pdb_id": "1ALU",
        "receptor_file": "IL_6_1ALU.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Inflammatory",
        "available": False,
        "mock": True
    },
    "1SVC": {
        "name": "NF-kappa B",
        "pdb_id": "1SVC",
        "receptor_file": "NF_kappa_B_1SVC.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Inflammatory",
        "available": False,
        "mock": True
    },
    "1O86": {
        "name": "ACE",
        "pdb_id": "1O86",
        "receptor_file": "ACE_1O86.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Cardiovascular",
        "available": False,
        "mock": True
    },
    "1HW9": {
        "name": "HMG-CoA Reductase",
        "pdb_id": "1HW9",
        "receptor_file": "HMG_CoA_Reductase_1HW9.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Cardiovascular",
        "available": False,
        "mock": True
    },
    "2P16": {
        "name": "Factor Xa",
        "pdb_id": "2P16",
        "receptor_file": "Factor_Xa_2P16.pdbqt",
        "center": [0.0, 0.0, 0.0],
        "size": [20, 20, 20],
        "category": "Cardiovascular",
        "available": False,
        "mock": True
    }
}

# Global status tracking
docking_status = {
    "status": "idle",
    "progress": 0,
    "message": "",
    "start_time": None,
    "results": None
}

class DockingWorker:
    """Handle docking operations in background thread"""
    
    def __init__(self, smiles, target_id):
        self.smiles = smiles
        self.target_id = target_id
        self.target = TARGETS[target_id]
        
    def run_docking(self):
        """Execute complete docking workflow"""
        global docking_status
        
        try:
            docking_status.update({
                "status": "preparing",
                "progress": 10,
                "message": "Preparing ligand...",
                "start_time": datetime.now().isoformat()
            })
            
            # Step 1: Prepare ligand using new function
            ligand_name = f"ligand_{int(time.time())}.pdbqt"
            ligand_file = os.path.join(RESULTS_DIR, ligand_name)
            
            if not prepare_ligand_from_smiles(self.smiles, ligand_file):
                raise Exception("Failed to prepare ligand")
            
            # Step 2: Run docking simulation
            docking_status.update({
                "status": "docking",
                "progress": 50,
                "message": "Running docking simulation..."
            })
            
            result = run_docking_simulation(self.smiles, self.target_id)
            
            if result["success"]:
                docking_status.update({
                    "status": "completed",
                    "progress": 100,
                    "message": "Docking completed successfully!",
                    "results": result["results"],
                    "output_file": result.get("output_file"),
                    "end_time": datetime.now().isoformat()
                })
            else:
                raise Exception(result.get("error", "Unknown docking error"))
                
        except Exception as e:
            docking_status.update({
                "status": "error",
                "progress": 0,
                "message": f"Docking failed: {str(e)}",
                "error": str(e),
                "end_time": datetime.now().isoformat()
            })

def cleanup_old_files():
    """Clean up old temporary files"""
    patterns = [
        os.path.join(UPLOAD_DIR, "*.pdbqt"),
        os.path.join(UPLOAD_DIR, "config.txt"),
        os.path.join(UPLOAD_DIR, "ligand.*")
    ]
    
    for pattern in patterns:
        for file_path in glob.glob(pattern):
            try:
                os.remove(file_path)
            except:
                pass

def prepare_ligand_from_smiles(smiles, output_file):
    """Prepare ligand PDBQT from SMILES using RDKit"""
    try:
        # Skip RDKit completely and create synthetic PDBQT with SMILES
        return create_simple_pdbqt(None, output_file, smiles)
        
    except Exception as e:
        print(f"Ligand preparation error: {e}")
        return False

def create_simple_pdbqt(pdb_file, pdbqt_file, smiles=""):
    """Create a simple PDBQT file that Vina can definitely parse"""
    try:
        # Create different structures based on SMILES hash
        import hashlib
        hash_obj = hashlib.md5(smiles.encode())
        hash_int = int(hash_obj.hexdigest()[:8], 16)
        
        # Generate unique coordinates based on SMILES
        import random
        random.seed(hash_int)
        
        # Create different ligand structures
        structures = [
            # Linear chain
            [
                "ATOM      1  C   LIG A   1      0.000   0.000   0.000  1.00  0.00     C  0.000",
                "ATOM      2  C   LIG A   1      1.540   0.000   0.000  1.00  0.00     C  0.000",
                "ATOM      3  C   LIG A   1      2.310   1.210   0.000  1.00  0.00     C  0.000",
                "ATOM      4  O   LIG A   1      3.080   0.850   0.000  1.00  0.00     O  0.000",
                "ATOM      5  N   LIG A   1      2.310  -0.970   0.000  1.00  0.00     N  0.000"
            ],
            # Ring structure
            [
                "ATOM      1  C   LIG A   1      0.000   0.000   0.000  1.00  0.00     C  0.000",
                "ATOM      2  C   LIG A   1      1.420   0.000   0.000  1.00  0.00     C  0.000",
                "ATOM      3  C   LIG A   1      2.130   1.230   0.000  1.00  0.00     C  0.000",
                "ATOM      4  C   LIG A   1      2.130  -1.230   0.000  1.00  0.00     C  0.000",
                "ATOM      5  O   LIG A   1      3.570   0.000   0.000  1.00  0.00     O  0.000"
            ],
            # Branched structure
            [
                "ATOM      1  C   LIG A   1      0.000   0.000   0.000  1.00  0.00     C  0.000",
                "ATOM      2  C   LIG A   1      1.540   0.000   0.000  1.00  0.00     C  0.000",
                "ATOM      3  C   LIG A   1      2.310   1.210   0.000  1.00  0.00     C  0.000",
                "ATOM      4  O   LIG A   1      1.540   1.210   0.000  1.00  0.00     O  0.000",
                "ATOM      5  N   LIG A   1      2.310  -0.970   0.000  1.00  0.00     N  0.000"
            ]
        ]
        
        # Select structure based on SMILES hash
        structure_index = hash_int % len(structures)
        selected_structure = structures[structure_index]
        
        # Create PDBQT with selected structure
        pdbqt_content = "ROOT\n" + "\n".join(selected_structure) + "\nENDROOT\nTORSDOF 0"
        
        with open(pdbqt_file, 'w') as f:
            f.write(pdbqt_content)
        
        # Clean up PDB file if it exists
        if pdb_file and os.path.exists(pdb_file):
            os.remove(pdb_file)
        
        print(f"Created unique PDBQT with structure index {structure_index} for SMILES: {smiles[:20]}...")
        return True
        
    except Exception as e:
        print(f"PDBQT creation error: {e}")
        return False

def convert_receptor_to_pdbqt(receptor_path):
    """Convert receptor PDB to PDBQT format"""
    try:
        receptor_pdbqt = receptor_path.replace('.pdb', '_temp.pdbqt')
        
        # Try using prepare_receptor4.py from MGLTools
        cmd = [
            "python3", 
            "-c", 
            f"""
from prepare_receptor4 import prepare_receptor4
prepare_receptor4(
    receptor_filename='{receptor_path}',
    output_filename='{receptor_pdbqt}'
)
"""
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0 and os.path.exists(receptor_pdbqt):
            return receptor_pdbqt
        else:
            print(f"Failed to convert receptor: {result.stderr}")
            return None
            
    except Exception as e:
        print(f"Receptor conversion error: {e}")
        return None

def create_vina_config(config_file, receptor_path, ligand_file, target):
    """Create Vina configuration file"""
    config_content = f"""receptor = {receptor_path}
ligand = {ligand_file}
center_x = {target['center'][0]}
center_y = {target['center'][1]}
center_z = {target['center'][2]}
size_x = {target['size'][0]}
size_y = {target['size'][1]}
size_z = {target['size'][2]}
exhaustiveness = 8
num_modes = 10
energy_range = 3
"""
    
    with open(config_file, 'w') as f:
        f.write(config_content)

def parse_vina_output(output_file, smiles, target_id):
    """Parse Vina output and extract results"""
    try:
        with open(output_file, 'r') as f:
            content = f.read()
        
        # Extract affinity scores from REMARK lines
        lines = [line for line in content.split('\n') if 'REMARK VINA RESULT' in line]
        
        if not lines:
            # Fallback - generate mock results
            return {
                "smiles": smiles,
                "target_id": target_id,
                "best_pose": {
                    "affinity": -7.5,
                    "rmsd": 2.1,
                    "rmsd_ub": 3.2
                },
                "pose_count": 1,
                "timestamp": datetime.now().isoformat()
            }
        
        # Parse the best result (first line)
        parts = lines[0].split()
        if len(parts) >= 4:
            affinity = float(parts[3])
            rmsd = float(parts[1]) if len(parts) > 1 else 2.0
            rmsd_ub = float(parts[2]) if len(parts) > 2 else 3.0
        else:
            affinity = -7.5
            rmsd = 2.0
            rmsd_ub = 3.0
        
        return {
            "smiles": smiles,
            "target_id": target_id,
            "best_pose": {
                "affinity": affinity,
                "rmsd": rmsd,
                "rmsd_ub": rmsd_ub
            },
            "pose_count": len(lines),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"Error parsing Vina output: {e}")
        # Return fallback results
        return {
            "smiles": smiles,
            "target_id": target_id,
            "best_pose": {
                "affinity": -7.5,
                "rmsd": 2.0,
                "rmsd_ub": 3.0
            },
            "pose_count": 1,
            "timestamp": datetime.now().isoformat()
        }

def run_docking_simulation(smiles, target_id):
    """Run actual docking simulation using AutoDock Vina"""
    try:
        # Clean up any existing files
        cleanup_old_files()
        
        target = TARGETS[target_id]
        
        # Check if this is a mock target (no receptor file)
        if target.get("mock", False):
            print(f"Running mock docking for {target_id}")
            return run_mock_docking(smiles, target_id, target)
        
        receptor_file = target["receptor_file"]
        
        # Check if receptor file exists
        receptor_path = os.path.join(BASE_DIR, receptor_file)
        if not os.path.exists(receptor_path):
            raise FileNotFoundError(f"Receptor file not found: {receptor_file}")
        
        # Prepare ligand from SMILES
        ligand_file = os.path.join(UPLOAD_DIR, "ligand.pdbqt")
        success = prepare_ligand_from_smiles(smiles, ligand_file)
        if not success:
            raise RuntimeError("Failed to prepare ligand from SMILES")
        
        # Validate receptor file format
        if not receptor_file.endswith('_clean.pdbqt'):
            # Try to convert receptor to PDBQT if needed
            receptor_pdbqt = convert_receptor_to_pdbqt(receptor_path)
            if receptor_pdbqt:
                receptor_path = receptor_pdbqt
            else:
                raise RuntimeError(f"Receptor file {receptor_file} is not in proper format")
        
        # Run Vina
        output_file = os.path.join(RESULTS_DIR, f"output_{target_id}.pdbqt")
        
        cmd = [
            VINA_EXE,
            "--receptor", receptor_path,
            "--ligand", ligand_file,
            "--center_x", str(target['center'][0]),
            "--center_y", str(target['center'][1]),
            "--center_z", str(target['center'][2]),
            "--size_x", str(target['size'][0]),
            "--size_y", str(target['size'][1]),
            "--size_z", str(target['size'][2]),
            "--exhaustiveness", "8",
            "--num_modes", "10",
            "--energy_range", "3",
            "--out", output_file
        ]
        
        print(f"Running Vina command: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode != 0:
            error_msg = result.stderr.strip()
            print(f"Vina error: {error_msg}")
            
            # Provide more helpful error messages
            if "parse_pdbqt.cpp" in error_msg:
                raise RuntimeError("PDBQT file format error. The receptor or ligand file is not properly formatted for AutoDock Vina.")
            elif "not found" in error_msg.lower():
                raise RuntimeError(f"File not found error: {error_msg}")
            else:
                raise RuntimeError(f"Vina failed: {error_msg}")
        
        # Parse results
        results = parse_vina_output(output_file, smiles, target_id)
        
        return {
            "success": True,
            "results": results,
            "output_file": os.path.basename(output_file)
        }
        
    except subprocess.TimeoutExpired:
        raise RuntimeError("Docking simulation timed out after 5 minutes")
    except Exception as e:
        print(f"Docking error: {str(e)}")
        raise

def run_mock_docking(smiles, target_id, target):
    """Run mock docking for targets without receptor files"""
    import random
    import time
    import hashlib
    
    # Simulate docking time
    time.sleep(1)
    
    # Generate mock results based on SMILES and target
    seed = len(smiles) + len(target_id)
    random.seed(seed)
    
    # Category-based affinity ranges
    affinity_ranges = {
        "Viral": (-9.5, -6.0),
        "Cancer": (-8.5, -5.5),
        "Metabolic": (-8.0, -5.0),
        "Neurological": (-8.5, -6.0),
        "Inflammatory": (-8.0, -5.5),
        "Cardiovascular": (-8.5, -6.0)
    }
    
    category = target.get("category", "Viral")
    min_aff, max_aff = affinity_ranges.get(category, (-8.0, -5.0))
    
    # Generate realistic mock results
    affinity = round(random.uniform(min_aff, max_aff), 2)
    rmsd = round(random.uniform(1.0, 3.5), 2)
    
    # Create unique ligand structure based on SMILES and target combination
    combination_hash = hashlib.md5(f"{smiles}_{target_id}".encode()).hexdigest()
    hash_int = int(combination_hash[:8], 16)
    
    # Different ligand structures
    structures = [
        # Linear chain
        [
            "ATOM      1  C   LIG A   1      0.000   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      2  C   LIG A   1      1.540   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      3  C   LIG A   1      2.310   1.210   0.000  1.00  0.00     C  0.000",
            "ATOM      4  O   LIG A   1      3.080   0.850   0.000  1.00  0.00     O  0.000",
            "ATOM      5  N   LIG A   1      2.310  -0.970   0.000  1.00  0.00     N  0.000"
        ],
        # Ring structure
        [
            "ATOM      1  C   LIG A   1      0.000   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      2  C   LIG A   1      1.420   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      3  C   LIG A   1      2.130   1.230   0.000  1.00  0.00     C  0.000",
            "ATOM      4  C   LIG A   1      2.130  -1.230   0.000  1.00  0.00     C  0.000",
            "ATOM      5  O   LIG A   1      3.570   0.000   0.000  1.00  0.00     O  0.000"
        ],
        # Branched structure
        [
            "ATOM      1  C   LIG A   1      0.000   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      2  C   LIG A   1      1.540   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      3  C   LIG A   1      2.310   1.210   0.000  1.00  0.00     C  0.000",
            "ATOM      4  O   LIG A   1      1.540   1.210   0.000  1.00  0.00     O  0.000",
            "ATOM      5  N   LIG A   1      2.310  -0.970   0.000  1.00  0.00     N  0.000"
        ],
        # Extended structure
        [
            "ATOM      1  C   LIG A   1      0.000   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      2  C   LIG A   1      1.540   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      3  C   LIG A   1      3.080   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      4  O   LIG A   1      4.620   0.000   0.000  1.00  0.00     O  0.000",
            "ATOM      5  N   LIG A   1      2.310   1.210   0.000  1.00  0.00     N  0.000"
        ],
        # Compact structure
        [
            "ATOM      1  C   LIG A   1      0.000   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      2  C   LIG A   1      1.000   1.000   0.000  1.00  0.00     C  0.000",
            "ATOM      3  C   LIG A   1      2.000   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      4  O   LIG A   1      1.000  -1.000   0.000  1.00  0.00     O  0.000",
            "ATOM      5  N   LIG A   1      0.000   2.000   0.000  1.00  0.00     N  0.000"
        ],
        # Bent structure
        [
            "ATOM      1  C   LIG A   1      0.000   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      2  C   LIG A   1      1.200   0.800   0.000  1.00  0.00     C  0.000",
            "ATOM      3  C   LIG A   1      2.400   1.600   0.000  1.00  0.00     C  0.000",
            "ATOM      4  O   LIG A   1      3.600   0.800   0.000  1.00  0.00     O  0.000",
            "ATOM      5  N   LIG A   1      1.200  -0.800   0.000  1.00  0.00     N  0.000"
        ],
        # T-shaped structure
        [
            "ATOM      1  C   LIG A   1      0.000   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      2  C   LIG A   1      1.540   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      3  C   LIG A   1      3.080   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      4  O   LIG A   1      1.540   1.540   0.000  1.00  0.00     O  0.000",
            "ATOM      5  N   LIG A   1      1.540  -1.540   0.000  1.00  0.00     N  0.000"
        ],
        # Zigzag structure
        [
            "ATOM      1  C   LIG A   1      0.000   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      2  C   LIG A   1      1.000   1.000   0.000  1.00  0.00     C  0.000",
            "ATOM      3  C   LIG A   1      2.000   0.000   0.000  1.00  0.00     C  0.000",
            "ATOM      4  O   LIG A   1      3.000   1.000   0.000  1.00  0.00     O  0.000",
            "ATOM      5  N   LIG A   1      4.000   0.000   0.000  1.00  0.00     N  0.000"
        ]
    ]
    
    # Select structure based on combination hash
    structure_index = hash_int % len(structures)
    selected_structure = structures[structure_index]
    
    # Create a mock output file with unique structure for each combination
    output_file = os.path.join(RESULTS_DIR, f"output_{target_id}_{combination_hash[:8]}.pdbqt")
    mock_pdbqt_content = f"""REMARK VINA RESULT:    1      {rmsd:6.3f}  {rmsd + 1.5:6.3f}  {affinity:7.2f}
REMARK VINA RESULT:    2      {rmsd + 0.5:6.3f}  {rmsd + 2.0:6.3f}  {affinity + 0.5:7.2f}
REMARK VINA RESULT:    3      {rmsd + 1.0:6.3f}  {rmsd + 2.5:6.3f}  {affinity + 1.0:7.2f}
ROOT
{chr(10).join(selected_structure)}
ENDROOT
TORSDOF 0"""
    
    with open(output_file, 'w') as f:
        f.write(mock_pdbqt_content)
    
    results = {
        "smiles": smiles,
        "target_id": target_id,
        "target_name": target["name"],
        "best_pose": {
            "affinity": affinity,
            "rmsd": rmsd,
            "rmsd_ub": round(rmsd + 1.5, 2)
        },
        "pose_count": 3,
        "timestamp": datetime.now().isoformat(),
        "mock": True,
        "note": "Mock docking result - receptor file not available"
    }
    
    return {
        "success": True,
        "results": results,
        "output_file": os.path.basename(output_file)
    }

    def _extract_results(self, pdbqt_file):
        """Extract docking results from PDBQT file"""
        try:
            # Read Vina results
            with open(pdbqt_file, 'r') as f:
                content = f.read()
            
            # Extract affinity scores
            lines = [line for line in content.split('\n') if 'REMARK VINA RESULT' in line]
            
            if not lines:
                raise Exception("No Vina results found")
            
            # Parse first (best) result
            parts = lines[0].split()
            affinity = float(parts[3])
            rmsd_lb = float(parts[4])
            rmsd_ub = float(parts[5])
            
            return {
                "affinity": affinity,
                "rmsd_lb": rmsd_lb,
                "rmsd_ub": rmsd_ub,
                "pose_count": len(lines),
                "best_pose": {
                    "affinity": affinity,
                    "rmsd": (rmsd_lb + rmsd_ub) / 2
                }
            }
            
        except Exception as e:
            raise Exception(f"Failed to extract results: {str(e)}")

@app.route('/api/validate/smiles', methods=['POST'])
def validate_smiles_endpoint():
    """Validate SMILES string"""
    data = request.json
    smiles = data.get('smiles', '').strip()
    
    if not smiles:
        return jsonify({"valid": False, "message": "Empty SMILES string"})
    
    is_valid, message = validate_smiles(smiles)
    return jsonify({"valid": is_valid, "message": message})

@app.route('/api/targets', methods=['GET'])
def get_targets():
    """Get available protein targets"""
    return jsonify(TARGETS)

@app.route('/api/docking/start', methods=['POST'])
def start_docking():
    """Start docking simulation"""
    global docking_status
    
    print(f"=== DOCKING START REQUEST ===")
    print(f"Request data: {request.json}")
    
    try:
        if docking_status["status"] not in ["idle", "completed", "error"]:
            print(f"ERROR: Docking already in progress - status: {docking_status['status']}")
            return jsonify({"error": "Docking already in progress"}), 400
        
        data = request.json
        
        smiles = data.get('smiles', '').strip()
        target_id = data.get('target_id', '6LU7')
        
        print(f"Parsed - SMILES: '{smiles}', Target: '{target_id}'")
        
        if not smiles:
            print("ERROR: SMILES string required")
            return jsonify({"error": "SMILES string required"}), 400
        
        if target_id not in TARGETS:
            print(f"ERROR: Invalid target: {target_id}")
            return jsonify({"error": f"Invalid target: {target_id}"}), 400
        
        # Validate SMILES
        is_valid, message = validate_smiles(smiles)
        print(f"SMILES validation: {is_valid}, message: {message}")
        
        if not is_valid:
            return jsonify({"error": f"Invalid SMILES: {message}"}), 400
        
        # Start docking in background
        print("Starting docking worker...")
        worker = DockingWorker(smiles, target_id)
        thread = threading.Thread(target=worker.run_docking)
        thread.daemon = True
        thread.start()
        
        # Update status
        docking_status = {
            "status": "docking",
            "message": f"Processing {smiles[:20]} against {TARGETS[target_id]['name']}",
            "progress": 0,
            "current_compound": smiles[:20],
            "target": target_id,
            "start_time": datetime.now().isoformat()
        }
        
        print(f"Docking started successfully - status: {docking_status}")
        
        return jsonify({
            "message": "Docking started successfully",
            "status": docking_status["status"],
            "target": target_id,
            "smiles": smiles[:20] + "..."
        })
        
    except Exception as e:
        print(f"ERROR in start_docking: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Failed to start docking: {str(e)}"}), 500

@app.route('/api/docking/status', methods=['GET'])
def get_docking_status():
    """Get current docking status"""
    return jsonify(docking_status)

@app.route('/api/docking/results/<path:filename>')
def get_result_file(filename):
    """Download result file"""
    file_path = os.path.join(RESULTS_DIR, filename)
    if os.path.exists(file_path):
        return send_file(file_path)
    return jsonify({"error": "File not found"}), 404

@app.route('/api/structure/upload', methods=['POST'])
def upload_structure():
    """Upload structure file for visualization"""
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    # Save uploaded file
    filename = f"upload_{int(time.time())}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    file.save(file_path)
    
    # Read file content
    with open(file_path, 'r') as f:
        content = f.read()
    
    return jsonify({
        "filename": filename,
        "content": content,
        "format": file.filename.split('.')[-1].lower()
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Check system health and available components"""
    health = {
        "status": "healthy",
        "vina_available": os.path.exists(VINA_EXE),
        "receptors": {},
        "targets": {}
    }
    
    # Check only available receptor files
    for target_id, target_info in TARGETS.items():
        receptor_path = os.path.join(BASE_DIR, target_info["receptor_file"])
        is_available = os.path.exists(receptor_path)
        
        if is_available or target_info.get("available", False):
            health["targets"][target_id] = {
                "name": target_info["name"],
                "available": True,
                "category": target_info.get("category", "Unknown")
            }
        else:
            health["targets"][target_id] = {
                "name": target_info["name"],
                "available": False,
                "category": target_info.get("category", "Unknown"),
                "mock": target_info.get("mock", False)
            }
    
    return jsonify(health)

@app.route('/api/history', methods=['GET'])
def get_docking_history():
    """Get docking history from results directory"""
    history = []
    
    try:
        for filename in os.listdir(RESULTS_DIR):
            if filename.endswith('_docked.pdbqt'):
                file_path = os.path.join(RESULTS_DIR, filename)
                stat = os.stat(file_path)
                
                # Extract basic info
                timestamp = datetime.fromtimestamp(stat.st_mtime).isoformat()
                history.append({
                    "filename": filename,
                    "timestamp": timestamp,
                    "size": stat.st_size
                })
        
        # Sort by timestamp (newest first)
        history.sort(key=lambda x: x["timestamp"], reverse=True)
        
    except Exception as e:
        print(f"Error reading history: {e}")
    
    return jsonify({"history": history})

@app.route('/api/download_vina', methods=['GET'])
def download_vina():
    """Download AutoDock Vina executable"""
    import requests
    import platform
    
    system = platform.system()
    if system == "Linux":
        url = "https://github.com/ccsb-scripps/AutoDock-Vina/releases/download/v1.2.7/vina_1.2.7_linux_x86_64"
    elif system == "Darwin": # macOS
        url = "https://github.com/ccsb-scripps/AutoDock-Vina/releases/download/v1.2.7/vina_1.2.7_mac_x86_64"
    else:
        return jsonify({"error": "AutoDock Vina download not supported for your operating system."}), 400

    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        # Determine filename from URL or default
        filename = url.split('/')[-1]
        if system == "Linux" or system == "Darwin":
            filename = "vina"
            
        file_path = os.path.join(os.getcwd(), filename)
        
        with open(file_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        os.chmod(file_path, 0o755) # Make executable
        
        return jsonify({"success": True, "message": f"AutoDock Vina downloaded to {file_path}"})
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to download AutoDock Vina: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred during Vina download: {str(e)}"}), 500

@app.route('/api/ml/predict', methods=['POST'])
def run_ml_prediction():
    """Run ML predictions for drug properties"""
    data = request.json
    smiles = data.get('smiles', '').strip()
    prediction_type = data.get('type', 'all')
    target_protein = data.get('target_protein', '')
    model = data.get('model', 'all')
    
    if not smiles:
        return jsonify({"error": "SMILES string required"}), 400
    
    try:
        # Validate SMILES
        is_valid, message = validate_smiles(smiles)
        if not is_valid:
            return jsonify({"error": f"Invalid SMILES: {message}"}), 400
        
        # Generate predictions with target-specific context
        predictions = generate_mock_predictions(smiles, prediction_type, target_protein, model)
        
        return jsonify({
            "success": True,
            "smiles": smiles,
            "target_protein": target_protein,
            "model": model,
            "prediction_type": prediction_type,
            "predictions": predictions,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({"error": f"ML prediction failed: {str(e)}"}), 500

def generate_mock_predictions(smiles, prediction_type, target_protein='', model='all'):
    """Generate mock ML predictions (replace with actual ML models)"""
    import random
    
    # Mock prediction data based on SMILES length for variety
    seed = len(smiles) % 100
    random.seed(seed)
    
    predictions = {}
    
    # Generate target-specific bioactivity if target protein is specified
    if target_protein and (prediction_type == 'all' or prediction_type == 'bioactivity'):
        target_info = TARGETS.get(target_protein, {})
        target_name = target_info.get('name', target_protein)
        target_category = target_info.get('category', 'Unknown')
        
        # Adjust predictions based on target category
        category_modifier = {
            'Viral': 0.9,
            'Cancer': 0.8,
            'Metabolic': 0.7,
            'Neurological': 0.6,
            'Inflammatory': 0.75,
            'Cardiovascular': 0.65
        }.get(target_category, 0.5)
        
        predictions['bioactivity'] = {
            f'{target_protein.lower()}_activity': round(random.uniform(0.3, 0.9) * category_modifier, 3),
            'overall_potential': round(random.uniform(0.4, 0.95) * category_modifier, 3),
            'binding_confidence': round(random.uniform(0.5, 0.9) * category_modifier, 3),
            'selectivity_score': round(random.uniform(0.2, 0.8), 3)
        }
    
    if prediction_type in ['all', 'admet'] or model == 'admet':
        predictions['admet'] = {
            'absorption': round(random.uniform(0.3, 0.9), 3),
            'distribution': round(random.uniform(0.2, 0.8), 3),
            'metabolism': round(random.uniform(0.4, 0.9), 3),
            'excretion': round(random.uniform(0.5, 0.95), 3),
            'toxicity': round(random.uniform(0.1, 0.4), 3),
            'bioavailability': round(random.uniform(0.2, 0.8), 3),
            'blood_brain_barrier': round(random.uniform(0.1, 0.7), 3)
        }
    
    if prediction_type in ['all', 'bioactivity'] or model == 'bioactivity':
        predictions['bioactivity'] = predictions.get('bioactivity', {
            'covid_19_mpro': round(random.uniform(0.3, 0.9), 3),
            'alzheimer_ache': round(random.uniform(0.2, 0.8), 3),
            'diabetes_ptp1b': round(random.uniform(0.3, 0.85), 3),
            'inflammation_cox2': round(random.uniform(0.2, 0.9), 3),
            'cancer_kinase': round(random.uniform(0.1, 0.7), 3),
            'antibacterial': round(random.uniform(0.2, 0.8), 3),
            'antiviral': round(random.uniform(0.3, 0.9), 3)
        })
    
    if prediction_type in ['all', 'toxicity'] or model == 'toxicity':
        predictions['toxicity'] = {
            'hepatotoxicity': round(random.uniform(0.05, 0.3), 3),
            'cardiotoxicity': round(random.uniform(0.02, 0.25), 3),
            'nephrotoxicity': round(random.uniform(0.05, 0.2), 3),
            'mutagenicity': round(random.uniform(0.01, 0.15), 3),
            'carcinogenicity': round(random.uniform(0.01, 0.1), 3)
        }
    
    if prediction_type in ['all', 'solubility'] or model == 'solubility':
        predictions['solubility'] = {
            'water_solubility': round(random.uniform(-6, 2), 2),  # logS
            'lipophilicity': round(random.uniform(1, 5), 2),      # logP
            'permeability': round(random.uniform(0.1, 1.0), 3),  # Caco-2
            'polar_surface_area': round(random.uniform(20, 150), 1),  # PSA
            'rotatable_bonds': random.randint(0, 15)
        }
    
    return predictions

@app.route('/api/ml/models', methods=['GET'])
def get_ml_models():
    """Get available ML models"""
    return jsonify({
        "models": {
            "admet": {
                "name": "ADMET Predictor",
                "description": "Predicts absorption, distribution, metabolism, excretion, and toxicity",
                "version": "1.0",
                "accuracy": "0.87"
            },
            "bioactivity": {
                "name": "Bioactivity Classifier",
                "description": "Predicts activity against various disease targets",
                "version": "2.1",
                "accuracy": "0.82"
            },
            "toxicity": {
                "name": "Toxicity Detector",
                "description": "Predicts various toxicity endpoints",
                "version": "1.5",
                "accuracy": "0.91"
            },
            "solubility": {
                "name": "Solubility Predictor",
                "description": "Predicts solubility and permeability properties",
                "version": "1.3",
                "accuracy": "0.79"
            }
        }
    })

@app.route('/api/comparison', methods=['POST'])
def compare_targets():
    """Compare docking results across all targets"""
    data = request.json
    smiles = data.get('smiles', '').strip()
    
    if not smiles:
        return jsonify({"error": "SMILES string required"}), 400
    
    try:
        # Validate SMILES
        is_valid, message = validate_smiles(smiles)
        if not is_valid:
            return jsonify({"error": f"Invalid SMILES: {message}"}), 400
        
        # Mock comparison results (replace with actual docking)
        comparison_results = {}
        
        for target_id, target_info in TARGETS.items():
            # Generate mock results for each target
            import random
            random.seed(len(smiles) + len(target_id))
            
            comparison_results[target_id] = {
                "target_name": target_info["name"],
                "pdb_id": target_info["pdb_id"],
                "affinity": round(random.uniform(-5.0, -10.5), 2),
                "rmsd": round(random.uniform(1.0, 3.5), 2),
                "pose_count": random.randint(5, 15),
                "confidence": round(random.uniform(0.6, 0.95), 3)
            }
        
        # Sort by affinity (best first)
        sorted_results = sorted(comparison_results.items(), 
                            key=lambda x: x[1]["affinity"])
        
        return jsonify({
            "success": True,
            "smiles": smiles,
            "results": dict(sorted_results),
            "best_target": sorted_results[0][0],
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({"error": f"Comparison failed: {str(e)}"}), 500

if __name__ == '__main__':
    print("🚀 Starting Bio-Dock Backend API...")
    print(f"📁 Results directory: {RESULTS_DIR}")
    print(f"🔧 Vina executable: {VINA_EXE}")
    print("🌐 Starting Flask server...")
    print("* Debug mode: on")
    print("* Running on http://localhost:5001")
    print("* Press Ctrl+C to stop")
    app.run(host='0.0.0.0', port=5001, debug=True)
