"""
Configuration settings for the HNSW-based seismic repeating event search system.
"""

import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
CATALOG_DIR = DATA_DIR / "catalog"

# Data paths
WAVEFORMS_DIR = RAW_DATA_DIR / "waveforms"
DOWNLOADS_DIR = RAW_DATA_DIR / "downloads"
RESPONSES_DIR = RAW_DATA_DIR / "responses"
CATALOG_FILE = CATALOG_DIR / "Igarashi2020_MOESM2_ESM.csv"

# Database settings
DATABASE_PATH = PROJECT_ROOT / "data" / "seismic_events.db"

# HNSW parameters
HNSW_CONFIG = {
    "M": 16,                    # Number of connections per layer
    "ef_construction": 200,     # Size of dynamic candidate list during construction
    "ef_search": 50,            # Size of dynamic candidate list during search
    "max_elements": 10000,      # Maximum number of elements in index
    "space": "cosine"           # Distance metric: 'cosine', 'l2', 'ip'
}

# Feature extraction parameters
FEATURE_CONFIG = {
    "target_sampling_rate": 100,    # Hz
    "window_length": 10.0,          # seconds
    "freq_bands": [1, 20],          # Hz
    "waveform_weight": 0.8,         # Weight for waveform features
    "spatial_weight": 0.2,          # Weight for spatial features
    "fft_n_points": 1024,           # FFT size
    "normalize_features": True
}

# Data download settings
DOWNLOAD_CONFIG = {
    "batch_size": 20,               # Number of events to download per batch
    "timeout": 300,                 # Download timeout in seconds
    "retry_attempts": 3,            # Number of retry attempts for failed downloads
    "delay_between_batches": 5      # Delay between batches in seconds
}

# Training/validation split
TRAIN_VALIDATION_SPLIT = 0.7

# Evaluation settings
EVALUATION_CONFIG = {
    "top_k_values": [1, 3, 5, 10],  # K values for top-K accuracy
    "distance_threshold": 0.5,        # Distance threshold for sequence assignment
    "min_sequence_size": 5            # Minimum events required for a valid sequence
}

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = PROJECT_ROOT / "logs" / "seismic_search.log"

# Create necessary directories
def ensure_directories():
    """Create necessary directories if they don't exist."""
    directories = [
        DATA_DIR,
        RAW_DATA_DIR,
        PROCESSED_DATA_DIR,
        CATALOG_DIR,
        WAVEFORMS_DIR,
        DOWNLOADS_DIR,
        RESPONSES_DIR,
        PROJECT_ROOT / "logs",
        PROJECT_ROOT / "models",
        PROJECT_ROOT / "results"
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

# Environment variables
NIED_USER = os.getenv("NIED_USER")
NIED_PASS = os.getenv("NIED_PASS")

# Validate environment
def validate_environment():
    """Validate that required environment variables are set."""
    if not NIED_USER or not NIED_PASS:
        raise ValueError(
            "NIED_USER and NIED_PASS environment variables must be set "
            "for Hi-net data access. Please check your .env file."
        )

if __name__ == "__main__":
    ensure_directories()
    print("Project directories created successfully!")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Data directory: {DATA_DIR}")
