# HNSW-Based Seismic Repeating Event Search System

A graph-based approximate nearest neighbor search system for identifying seismic repeating events using Hierarchical Navigable Small World (HNSW) graphs. The system combines waveform similarity and spatial proximity to classify earthquakes into repeating event sequences.

## 🎯 Project Overview

This system addresses the challenge of identifying earthquakes that belong to the same repeating event sequence. Repeating earthquakes are events that occur in the same location with similar source mechanisms, making them valuable for understanding fault behavior and seismic hazard assessment.

**Key Features:**
- **Waveform Analysis**: FFT-based feature extraction from seismic waveforms
- **Spatial Clustering**: Incorporates hypocenter location (longitude, latitude, depth)
- **HNSW Search**: Fast approximate nearest neighbor search using hierarchical graphs
- **Sequence Validation**: 70/30 train-validation split for model evaluation
- **Real-time Querying**: Ability to classify new earthquakes into existing sequences

## 🏗️ Architecture

```
Earthquake Catalog → Data Download → Feature Extraction → HNSW Index → Query System
       ↓                    ↓              ↓              ↓           ↓
   Igarashi2020      Hi-net/HinetPy   FFT + Spatial   hnswlib    Sequence ID
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+** with pip
2. **Hi-net credentials** (NIED_USER and NIED_PASS environment variables)
3. **Sufficient storage** for waveform data (several GB)

### Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd reann
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   # Create .env file
   echo "NIED_USER=your_username" > .env
   echo "NIED_PASS=your_password" >> .env
   ```

4. **Initialize project structure:**
   ```bash
   python config/settings.py
   ```

### Basic Usage

1. **Download seismic data:**
   ```python
   from src.data_manager import SeismicDataManager
   
   manager = SeismicDataManager(catalog_path, client)
   manager.download_all_events()
   ```

2. **Build HNSW index:**
   ```python
   from src.hnsw_model import SeismicHNSW
   
   model = SeismicHNSW(dim=feature_dimension)
   model.build_index(training_features, training_event_ids)
   ```

3. **Query for sequence:**
   ```python
   results = model.query(query_features, k=10)
   ```

## 📁 Project Structure

```
reann/
├── data/                    # Data storage
│   ├── raw/                # Downloaded waveforms and responses
│   ├── processed/          # Extracted features
│   └── catalog/            # Earthquake catalogs
├── src/                    # Source code
│   ├── data_manager.py     # Data download and management
│   ├── feature_extractor.py # Feature extraction pipeline
│   ├── hnsw_model.py       # HNSW implementation
│   ├── database.py         # Database operations
│   ├── evaluation.py       # Model evaluation
│   └── query_system.py     # Query interface
├── config/                 # Configuration files
│   ├── settings.py         # Project settings
│   └── database_schema.sql # Database schema
├── notebooks/              # Jupyter notebooks
├── scripts/                # Utility scripts
├── logs/                   # Log files
├── models/                 # Saved HNSW indices
├── results/                # Evaluation results
└── requirements.txt        # Python dependencies
```

## 🔧 Configuration

Key configuration parameters in `config/settings.py`:

- **HNSW Parameters**: M=16, ef_construction=200, ef_search=50
- **Feature Extraction**: 100 Hz sampling, 10s windows, 1-20 Hz bandpass
- **Data Split**: 70% training, 30% validation
- **Feature Weights**: 80% waveform, 20% spatial

## 📊 Data Sources

- **Earthquake Catalog**: Igarashi2020_MOESM2_ESM.csv
- **Waveform Data**: Hi-net (High-sensitivity seismograph network, Japan)
- **Station Responses**: Hi-net response files for instrument correction

## 🧪 Evaluation Metrics

- **Sequence Identification Accuracy**: % of events correctly assigned
- **Top-K Accuracy**: % of events where true sequence appears in top-K results
- **Mean Reciprocal Rank (MRR)**: Average of 1/rank for correct sequence
- **Precision/Recall**: Per-sequence performance breakdown

## 🔬 Technical Details

### Feature Extraction
- **Waveform Features**: FFT magnitude spectra with frequency band filtering
- **Spatial Features**: Normalized longitude, latitude, and depth coordinates
- **Feature Combination**: Weighted concatenation with L2 normalization

### HNSW Implementation
- **Distance Metric**: Cosine similarity for normalized features
- **Graph Construction**: Hierarchical layers with navigable small world properties
- **Search Strategy**: Greedy search with dynamic candidate list expansion

### Database Design
- **SQLite**: Lightweight, file-based database
- **Normalized Schema**: Separate tables for events, features, and sequences
- **Performance**: Indexed queries for fast data retrieval

## 📈 Performance

- **Index Building**: ~O(n log n) for n events
- **Query Time**: ~O(log n) average case
- **Memory Usage**: ~O(n) for index storage
- **Scalability**: Designed for 10,000+ events

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Hi-net**: High-sensitivity seismograph network data
- **Igarashi et al. (2020)**: Repeating earthquake catalog
- **HNSW Algorithm**: Efficient approximate nearest neighbor search

## 📚 References

1. Igarashi, T., et al. (2020). "Repeating earthquakes in the source region of the 2011 Tohoku-Oki earthquake"
2. Malkov, Y., & Yashunin, D. (2018). "Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs"
3. ObsPy Development Team (2021). "ObsPy: A Python Toolbox for seismology/seismological observatories"

## 📞 Support

For questions and support:
- Create an issue on GitHub
- Check the documentation in `notebooks/`
- Review the configuration in `config/`

---

**Note**: This system is designed for research purposes. Always validate results against ground truth data and consider the limitations of approximate nearest neighbor search methods.
