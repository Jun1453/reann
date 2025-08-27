# HNSW-Based Seismic Repeating Event Search System

## Project Overview
Build a graph-based approximate nearest neighbor search for sequencing seismic repeating events using Hierarchical Navigable Small World (HNSW) graphs. The system will identify earthquakes that belong to the same repeating event sequence based on waveform similarity and spatial proximity.

## Technology Stack
- **Python** - Core programming language
- **hnswlib** - HNSW implementation
- **sqlite3** - Database storage
- **obspy** - Seismic data processing
- **pandas** - Data manipulation
- **HinetPy** - Hi-net data access
- **scipy** - Signal processing (FFT)
- **numpy** - Numerical computations

## Current Status
- ✅ Earthquake catalog loaded (Igarashi2020_MOESM2_ESM.csv)
- ✅ Initial waveform downloads completed for selected event ranges
- ✅ Basic FAISS experimentation with FFT features
- 🔄 Need to complete systematic data download
- 🔄 Need to implement proper feature extraction pipeline
- 🔄 Need to build HNSW model with hnswlib
- 🔄 Need to create evaluation framework

## Implementation Plan

### Phase 1: Data Foundation (Priority: HIGH)

#### 1.1 Complete Waveform Downloads
**Status**: In Progress - Need to download remaining events systematically

**Tasks**:
- [ ] Download waveforms for all events in `catalog_filtered` (not just selected ranges)
- [ ] Implement robust error handling and resume capability
- [ ] Add data quality validation (check completeness, sampling rate, duration)
- [ ] Create download status tracking system

**Implementation**:
```python
class SeismicDataManager:
    def __init__(self, catalog, client):
        self.catalog = catalog
        self.client = client
        self.download_status = {}
        
    def download_all_events(self):
        """Download waveforms for all filtered events"""
        
    def download_batch(self, start_idx, end_idx):
        """Download waveforms for a specific batch with error handling"""
        
    def validate_waveforms(self, event_dir):
        """Check waveform quality and completeness"""
        
    def get_download_status(self):
        """Return status of all downloads"""
```

#### 1.2 Database Schema Design
**Status**: Not Started

**Tables**:
```sql
-- Events table
CREATE TABLE events (
    event_id TEXT PRIMARY KEY,
    group_id INTEGER,
    datetime TEXT,
    longitude REAL,
    latitude REAL,
    depth REAL,
    magnitude REAL,
    waveform_path TEXT,
    is_training BOOLEAN,
    feature_vector BLOB
);

-- Sequences table  
CREATE TABLE sequences (
    group_id INTEGER PRIMARY KEY,
    event_count INTEGER,
    centroid_features BLOB,
    spatial_bounds TEXT
);

-- Features table
CREATE TABLE features (
    event_id TEXT PRIMARY KEY,
    waveform_features BLOB,
    spatial_features BLOB,
    combined_features BLOB,
    FOREIGN KEY (event_id) REFERENCES events (event_id)
);
```

**Tasks**:
- [ ] Design complete database schema
- [ ] Implement database initialization
- [ ] Create data ingestion pipeline
- [ ] Add data validation and integrity checks

### Phase 2: Feature Extraction Pipeline (Priority: HIGH)

#### 2.1 Waveform Feature Extraction
**Status**: Partially Implemented - Basic FFT in notebook

**Tasks**:
- [ ] Implement robust multi-channel waveform processing
- [ ] Add frequency band filtering (1-20 Hz typical for earthquakes)
- [ ] Handle variable-length waveforms through resampling/windowing
- [ ] Normalize FFT magnitude spectra properly
- [ ] Add quality checks for extracted features

**Implementation**:
```python
class FeatureExtractor:
    def __init__(self, target_sampling_rate=100, window_length=10.0, freq_bands=[1, 20]):
        self.sampling_rate = target_sampling_rate
        self.window_length = window_length
        self.freq_bands = freq_bands
        
    def extract_waveform_features(self, st):
        """Extract FFT magnitude spectra from ObsPy stream"""
        
    def preprocess_waveform(self, st):
        """Apply filtering, resampling, and windowing"""
        
    def compute_fft_features(self, data):
        """Compute and normalize FFT magnitude spectra"""
```

#### 2.2 Spatial Feature Extraction
**Status**: Not Started

**Tasks**:
- [ ] Normalize coordinates to similar scales as waveform features
- [ ] Consider UTM coordinate conversion for better distance metrics
- [ ] Apply appropriate scaling and normalization
- [ ] Handle coordinate precision and outliers

#### 2.3 Feature Combination
**Status**: Not Started

**Tasks**:
- [ ] Implement weighted combination of waveform and spatial features
- [ ] Ensure proper normalization across feature types
- [ ] Experiment with different weighting schemes
- [ ] Create feature vector validation

### Phase 3: HNSW Model Implementation (Priority: MEDIUM)

#### 3.1 Core HNSW Implementation
**Status**: Not Started - Need to switch from FAISS to hnswlib

**Tasks**:
- [ ] Implement HNSW using hnswlib instead of FAISS
- [ ] Configure optimal hyperparameters (M, ef_construction)
- [ ] Implement proper index building and querying
- [ ] Add index persistence and loading capabilities

**Implementation**:
```python
import hnswlib

class SeismicHNSW:
    def __init__(self, dim, max_elements=10000, M=16, ef_construction=200):
        self.dim = dim
        self.index = hnswlib.Index(space='cosine', dim=dim)
        self.index.init_index(max_elements=max_elements, M=M, ef_construction=ef_construction)
        self.event_metadata = {}
        
    def add_events(self, features, event_ids):
        """Add feature vectors to HNSW index"""
        
    def query(self, query_features, k=10):
        """Return k nearest neighbors with distances"""
        
    def save_index(self, filepath):
        """Persist HNSW index and metadata"""
```

#### 3.2 Training/Validation Split
**Status**: Not Started

**Tasks**:
- [ ] Implement stratified split ensuring each sequence has events in both sets
- [ ] 70% training, 30% validation while maintaining sequence integrity
- [ ] Create split validation and visualization

**Implementation**:
```python
def create_stratified_split(catalog_filtered, train_ratio=0.7):
    """Split ensuring each sequence has events in both sets"""
    # Implementation details...
```

### Phase 4: Evaluation Framework (Priority: MEDIUM)

#### 4.1 Metrics Implementation
**Status**: Not Started

**Primary Metrics**:
- [ ] Sequence Identification Accuracy
- [ ] Top-K Accuracy
- [ ] Mean Reciprocal Rank (MRR)
- [ ] Precision/Recall per sequence

**Additional Metrics**:
- [ ] Confusion matrix analysis
- [ ] Distance distribution analysis
- [ ] Per-sequence performance breakdown

#### 4.2 Validation Pipeline
**Status**: Not Started

**Tasks**:
- [ ] Implement comprehensive validation on test set
- [ ] Create performance visualization and analysis
- [ ] Add statistical significance testing
- [ ] Generate detailed evaluation reports

### Phase 5: Query System (Priority: LOW)

#### 5.1 Query Interface
**Status**: Not Started

**Tasks**:
- [ ] Implement query system for new earthquakes
- [ ] Add real-time feature extraction for new events
- [ ] Create sequence assignment confidence scoring
- [ ] Add query result visualization

#### 5.2 Performance Optimization
**Status**: Not Started

**Tasks**:
- [ ] Optimize query performance
- [ ] Implement caching mechanisms
- [ ] Add batch query capabilities
- [ ] Monitor memory usage and optimize

## Project Structure

```
reann/
├── data/
│   ├── raw/                    # Downloaded waveforms
│   ├── processed/              # Preprocessed features
│   └── catalog/               # Earthquake catalogs
├── src/
│   ├── data_manager.py        # Download and data management
│   ├── feature_extractor.py   # Feature extraction pipeline
│   ├── hnsw_model.py          # HNSW implementation
│   ├── database.py            # SQLite operations
│   ├── evaluation.py          # Metrics and validation
│   └── query_system.py        # Query interface
├── config/
│   ├── settings.py            # Configuration parameters
│   └── database_schema.sql    # Database schema
├── notebooks/
│   ├── hnsw.ipynb            # Current exploration notebook
│   ├── feature_analysis.ipynb # Feature visualization
│   └── evaluation.ipynb      # Results analysis
├── scripts/
│   ├── download_data.py       # Batch download script
│   ├── build_index.py         # Index building script
│   └── run_evaluation.py     # Evaluation script
└── requirements.txt           # Dependencies
```

## Key Technical Considerations

### Feature Engineering
- Balance between waveform and spatial feature importance
- Handle missing data and variable quality waveforms
- Consider cross-correlation features for waveform similarity
- Normalize features appropriately for distance metrics

### HNSW Optimization
- Start with `M=16`, `ef_construction=200`
- Use cosine similarity for normalized features
- Experiment with different distance metrics
- Monitor index quality and performance

### Scalability
- Design for incremental index updates
- Consider memory usage for large datasets
- Implement efficient querying for real-time use
- Add progress tracking for long operations

## Dependencies

```txt
obspy>=1.4.0
pandas>=1.3.0
numpy>=1.21.0
scipy>=1.7.0
hnswlib>=0.7.0
HinetPy>=0.7.0
matplotlib>=3.5.0
seaborn>=0.11.0
scikit-learn>=1.0.0
```

## Next Steps

1. **Immediate Priority**: Complete waveform downloads for all filtered events
2. **Next Week**: Implement database schema and feature extraction pipeline
3. **Following Week**: Build HNSW model and run initial experiments
4. **Final Week**: Evaluation and optimization

## Notes

- Current notebook shows basic FFT implementation but needs proper normalization
- FAISS experimentation provides good foundation for understanding HNSW concepts
- Need to switch to hnswlib for better Python integration and control
- Consider implementing incremental learning for future earthquake additions
