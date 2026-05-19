-- Fact table
CREATE TABLE IF NOT EXISTS fact_usage (
    usage_id INTEGER PRIMARY KEY AUTOINCREMENT,
    time_id BIGINT,
    region_id BIGINT,
    call_count INTEGER,
    sms_count INTEGER,
    internet_mb DOUBLE,
    FOREIGN KEY (time_id) REFERENCES dim_time(time_id),
    FOREIGN KEY (region_id) REFERENCES dim_region(region_id)
);

-- Dimensions
CREATE TABLE IF NOT EXISTS dim_time (
    time_id BIGINT PRIMARY KEY,
    date DATE,
    hour INTEGER,
    day INTEGER,
    month INTEGER,
    weekday VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS dim_region (
    region_id BIGINT PRIMARY KEY,
    region_name VARCHAR(100),
    city VARCHAR(100)
);
