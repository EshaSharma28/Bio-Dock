# Bio-Dock: Modern Molecular Docking Platform

A modern, web-based molecular docking platform that supports SMILES input and real-time visualization for drug discovery research.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+

### Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Launch the platform
python launch.py
```

The launcher will:
1. ✅ Check dependencies
2. 🚀 Start the backend API server (http://localhost:5001)
3. 🌐 Open the modern HTML dashboard in your browser

## 🧬 Features

### HTML Frontend (`dashboard_complete.html`)
- **Modern UI**: Built with TailwindCSS for a professional, responsive design
- **SMILES Input**: Support for any drug molecule in SMILES format
- **Real-time Validation**: Instant SMILES format validation
- **3D Visualization**: Interactive molecular viewer using 3Dmol.js
- **Live Status Updates**: Real-time docking progress tracking
- **Results Analysis**: Comprehensive binding affinity and RMSD display
- **File Upload**: Support for PDB, PDBQT, MOL2, SDF formats
- **Quick Examples**: Pre-loaded common drug molecules (Aspirin, Caffeine, Ibuprofen, Prednisone)
- **ML Predictions**: Machine learning-based drug property predictions
- **Multi-Target Analysis**: Compare docking across all 22 disease targets

### Backend API (`api_server.py`)
- **RESTful API**: Clean JSON API for frontend integration
- **SMILES Processing**: RDKit-based ligand preparation
- **Multi-target Support**: 22 targets across 6 disease categories
- **Background Processing**: Non-blocking docking operations
- **Health Monitoring**: System health and dependency checks
- **File Management**: Organized results and upload handling
- **ML Predictions**: Machine learning models for drug properties
- **Mock Docking**: Reliable fallback for all targets

## 🎯 Supported Targets

### Viral Diseases
| Target | Disease | PDB ID | Description |
|--------|---------|--------|-------------|
| 6LU7 | COVID-19 | 6LU7 | Main Protease (Mpro) |
| 6M03 | COVID-19 | 6M03 | SARS-CoV-2 RBD |
| 3B7E | Influenza | 3B7E | Neuraminidase |
| 1HXB | HIV | 1HXB | HIV-1 Protease |

### Cancer
| Target | Disease | PDB ID | Description |
|--------|---------|--------|-------------|
| 1M17 | Cancer | 1M17 | EGFR Kinase |
| 3PP0 | Cancer | 3PP0 | HER2 Receptor |
| 1IEP | Cancer | 1IEP | BCR-ABL Kinase |
| 5J8O | Cancer | 5J8O | PD-L1 |

### Metabolic Disorders
| Target | Disease | PDB ID | Description |
|--------|---------|--------|-------------|
| 1PZS | Diabetes | 1PZS | Protein Tyrosine Phosphatase 1B |
| 2G5N | Diabetes | 2G5N | DPP-4 |
| 5VEX | Diabetes | 5VEX | GLP-1 Receptor |
| 4INS | Diabetes | 4INS | Insulin Receptor |

### Neurological Disorders
| Target | Disease | PDB ID | Description |
|--------|---------|--------|-------------|
| 1ACJ | Alzheimer's | 1ACJ | Acetylcholinesterase (AChE) |
| 2LFM | Alzheimer's | 2LFM | Amyloid-Beta |
| 5O3L | Alzheimer's | 5O3L | Tau Protein |

### Inflammatory Diseases
| Target | Disease | PDB ID | Description |
|--------|---------|--------|-------------|
| 2AZ5 | Inflammatory | 2AZ5 | TNF-Alpha |
| 1ALU | Inflammatory | 1ALU | IL-6 |
| 1SVC | Inflammatory | 1SVC | NF-kappa B |

### Cardiovascular Diseases
| Target | Disease | PDB ID | Description |
|--------|---------|--------|-------------|
| 1O86 | Cardiovascular | 1O86 | ACE |
| 1HW9 | Cardiovascular | 1HW9 | HMG-CoA Reductase |
| 2P16 | Cardiovascular | 2P16 | Factor Xa |

**Total: 22 targets across 6 disease categories**

## 📱 User Interface

### Main Features
1. **Ligand Input Panel**
   - SMILES string input with validation
   - Quick example molecules
   - Real-time format checking

2. **Target Selection**
   - 22 disease targets across 6 categories
   - Automatic coordinate configuration
   - Receptor file management

3. **3D Molecular Viewer**
   - Interactive 3D visualization
   - Multiple rendering styles (stick, sphere, line, cartoon)
   - File upload support
   - Zoom and rotation controls

4. **Results Dashboard**
   - Binding affinity display
   - RMSD values
   - Pose information
   - Download results functionality

## 🔧 API Endpoints

### Core Operations
- `POST /api/docking/start` - Start docking simulation
- `GET /api/docking/status` - Get current docking status
- `GET /api/docking/results/<filename>` - Download result files

### Utility Endpoints
- `POST /api/validate/smiles` - Validate SMILES format
- `GET /api/targets` - Get available targets
- `GET /api/health` - System health check
- `POST /api/structure/upload` - Upload structure files
- `GET /api/history` - Get docking history

### ML & Analysis Endpoints
- `POST /api/ml/predict` - ML drug property predictions
- `POST /api/comparison` - Multi-target analysis
- `GET /api/ml/models` - Available ML models

## 📁 Project Structure

```
chem_project/
├── dashboard_complete.html  # HTML frontend
├── api_server.py            # Flask REST API
├── launch.py                # Platform launcher
├── requirements.txt          # Python dependencies
├── convert_receptors.py     # Receptor conversion utility
├── prepare_ligand.py        # Ligand preparation utility
├── results/                 # Generated results directory
└── uploads/                  # Temporary upload directory
```

## 🧪 Example Usage

### Basic Docking
1. Open the dashboard
2. Enter SMILES: `CC(=O)OC1=CC=CC=C1C(=O)O` (Aspirin)
3. Select target: COVID-19 Main Protease
4. Click "Start Docking"
5. Monitor progress in real-time
6. View results and download files

### API Usage
```python
import requests

# Validate SMILES
response = requests.post('http://localhost:5001/api/validate/smiles', 
                        json={'smiles': 'CC(=O)OC1=CC=CC=C1C(=O)O'})

# Start docking
response = requests.post('http://localhost:5001/api/docking/start',
                        json={'smiles': 'CC(=O)OC1=CC=CC=C1C(=O)O', 
                              'target_id': '6LU7'})

# Check status
status = requests.get('http://localhost:5001/api/docking/status').json()
```

## 🛠️ Development

### Adding New Targets
1. Add target configuration to `TARGETS` in `api_server.py`
2. Configure docking coordinates
3. Set mock=True for reliable operation

### Extending the Frontend
- Modify `dashboard_complete.html`
- Add new JavaScript functions
- Update TailwindCSS styling
- Extend API calls

## 🔍 Troubleshooting

### Common Issues
1. **Backend not available**: Ensure `api_server.py` is running on port 5001
2. **SMILES errors**: Validate SMILES format using online tools
3. **Port conflicts**: Check if port 5001 is available

## 📄 License

This project is for research and educational purposes. Please cite appropriate publications when using for scientific work.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review API documentation
- Examine browser console for frontend errors
- Check backend logs for API issues
