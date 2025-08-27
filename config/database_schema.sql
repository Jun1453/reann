-- Database schema for HNSW-based seismic repeating event search system
-- This schema stores earthquake events, their features, and sequence information

-- Events table: Core earthquake information
CREATE TABLE IF NOT EXISTS events (
    event_id TEXT PRIMARY KEY,           -- Unique event identifier (timestamp)
    group_id INTEGER NOT NULL,           -- Repeating event sequence ID
    datetime TEXT NOT NULL,              -- Event occurrence time (ISO format)
    longitude REAL NOT NULL,             -- Event longitude (degrees)
    latitude REAL NOT NULL,              -- Event latitude (degrees)
    depth REAL NOT NULL,                 -- Event depth (km)
    magnitude REAL,                      -- Event magnitude
    waveform_path TEXT,                  -- Path to waveform files
    response_path TEXT,                  -- Path to response files
    is_training BOOLEAN NOT NULL,        -- Whether event is in training set
    download_status TEXT DEFAULT 'pending', -- Download status: pending, downloading, completed, failed
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sequences table: Information about repeating event sequences
CREATE TABLE IF NOT EXISTS sequences (
    group_id INTEGER PRIMARY KEY,        -- Repeating event sequence ID
    event_count INTEGER NOT NULL,        -- Number of events in sequence
    centroid_longitude REAL,             -- Centroid longitude
    centroid_latitude REAL,              -- Centroid latitude
    centroid_depth REAL,                 -- Centroid depth
    spatial_bounds TEXT,                 -- JSON: {lon_min, lon_max, lat_min, lat_max, depth_min, depth_max}
    magnitude_range TEXT,                -- JSON: {min_mag, max_mag}
    time_span TEXT,                      -- JSON: {start_time, end_time}
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Features table: Extracted features for each event
CREATE TABLE IF NOT EXISTS features (
    event_id TEXT PRIMARY KEY,
    waveform_features BLOB,              -- Serialized numpy array of FFT magnitude spectra
    spatial_features BLOB,               -- Serialized numpy array of [lon, lat, depth] normalized
    combined_features BLOB,              -- Final feature vector for HNSW (waveform + spatial)
    feature_dimension INTEGER,           -- Dimension of the feature vector
    extraction_status TEXT DEFAULT 'pending', -- Feature extraction status
    extraction_metadata TEXT,            -- JSON: extraction parameters and metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (event_id) REFERENCES events (event_id)
);

-- HNSW index metadata table: Information about built HNSW indices
CREATE TABLE IF NOT EXISTS hnsw_indices (
    index_id INTEGER PRIMARY KEY AUTOINCREMENT,
    index_name TEXT UNIQUE NOT NULL,     -- Name of the HNSW index
    index_path TEXT NOT NULL,            -- File path to saved index
    feature_dimension INTEGER NOT NULL,  -- Dimension of indexed features
    num_elements INTEGER NOT NULL,       -- Number of elements in index
    index_parameters TEXT,               -- JSON: HNSW parameters (M, ef_construction, etc.)
    training_events TEXT,                -- JSON: List of event IDs used for training
    validation_events TEXT,              -- JSON: List of event IDs used for validation
    performance_metrics TEXT,            -- JSON: Index performance metrics
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Query results table: Store query results for analysis
CREATE TABLE IF NOT EXISTS query_results (
    result_id INTEGER PRIMARY KEY AUTOINCREMENT,
    query_event_id TEXT NOT NULL,        -- ID of the query event
    target_event_id TEXT NOT NULL,       -- ID of the target event found
    target_group_id INTEGER NOT NULL,    -- Group ID of the target event
    rank INTEGER NOT NULL,               -- Rank of this result
    distance REAL NOT NULL,              -- Distance/similarity score
    is_correct BOOLEAN,                  -- Whether this is the correct sequence
    query_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (query_event_id) REFERENCES events (event_id),
    FOREIGN KEY (target_event_id) REFERENCES events (event_id)
);

-- Evaluation metrics table: Store evaluation results
CREATE TABLE IF NOT EXISTS evaluation_metrics (
    evaluation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    index_id INTEGER NOT NULL,           -- HNSW index used for evaluation
    evaluation_name TEXT NOT NULL,       -- Name/description of evaluation
    top_k_accuracy TEXT,                 -- JSON: {k: accuracy} for different K values
    sequence_identification_accuracy REAL, -- Overall sequence identification accuracy
    mean_reciprocal_rank REAL,           -- Mean reciprocal rank
    precision_recall TEXT,               -- JSON: {precision, recall} per sequence
    confusion_matrix TEXT,               -- JSON: Confusion matrix data
    evaluation_metadata TEXT,            -- JSON: Additional evaluation parameters
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (index_id) REFERENCES hnsw_indices (index_id)
);

-- Data quality table: Track data quality metrics
CREATE TABLE IF NOT EXISTS data_quality (
    event_id TEXT PRIMARY KEY,
    waveform_quality_score REAL,         -- Quality score for waveform data (0-1)
    station_coverage INTEGER,            -- Number of stations with data
    sampling_rate REAL,                  -- Sampling rate in Hz
    duration REAL,                       -- Duration in seconds
    signal_to_noise_ratio REAL,          -- Estimated signal-to-noise ratio
    quality_issues TEXT,                 -- JSON: List of quality issues found
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (event_id) REFERENCES events (event_id)
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_events_group_id ON events(group_id);
CREATE INDEX IF NOT EXISTS idx_events_datetime ON events(datetime);
CREATE INDEX IF NOT EXISTS idx_events_training ON events(is_training);
CREATE INDEX IF NOT EXISTS idx_events_download_status ON events(download_status);
CREATE INDEX IF NOT EXISTS idx_features_extraction_status ON features(extraction_status);
CREATE INDEX IF NOT EXISTS idx_query_results_query_event ON query_results(query_event_id);
CREATE INDEX IF NOT EXISTS idx_query_results_target_group ON query_results(target_group_id);

-- Create triggers for updating timestamps
CREATE TRIGGER IF NOT EXISTS update_events_timestamp 
    AFTER UPDATE ON events
    BEGIN
        UPDATE events SET updated_at = CURRENT_TIMESTAMP WHERE event_id = NEW.event_id;
    END;

CREATE TRIGGER IF NOT EXISTS update_sequences_timestamp 
    AFTER UPDATE ON sequences
    BEGIN
        UPDATE sequences SET updated_at = CURRENT_TIMESTAMP WHERE group_id = NEW.group_id;
    END;

CREATE TRIGGER IF NOT EXISTS update_features_timestamp 
    AFTER UPDATE ON features
    BEGIN
        UPDATE features SET updated_at = CURRENT_TIMESTAMP WHERE event_id = NEW.event_id;
    END;

-- Insert default sequence for events without group assignment
INSERT OR IGNORE INTO sequences (group_id, event_count) VALUES (0, 0);

-- Create view for easy access to complete event information
CREATE VIEW IF NOT EXISTS event_summary AS
SELECT 
    e.event_id,
    e.group_id,
    e.datetime,
    e.longitude,
    e.latitude,
    e.depth,
    e.magnitude,
    e.is_training,
    e.download_status,
    f.extraction_status,
    f.feature_dimension,
    dq.waveform_quality_score,
    dq.station_coverage
FROM events e
LEFT JOIN features f ON e.event_id = f.event_id
LEFT JOIN data_quality dq ON e.event_id = dq.event_id;

-- Create view for sequence statistics
CREATE VIEW IF NOT EXISTS sequence_summary AS
SELECT 
    s.group_id,
    s.event_count,
    s.centroid_longitude,
    s.centroid_latitude,
    s.centroid_depth,
    COUNT(CASE WHEN e.is_training THEN 1 END) as training_events,
    COUNT(CASE WHEN NOT e.is_training THEN 1 END) as validation_events,
    AVG(e.magnitude) as avg_magnitude,
    MIN(e.magnitude) as min_magnitude,
    MAX(e.magnitude) as max_magnitude
FROM sequences s
JOIN events e ON s.group_id = e.group_id
GROUP BY s.group_id;
