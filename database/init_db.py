import sqlite3

conn = sqlite3.connect('cityguard_database.db')
c = conn.cursor()

def create_table():
    c.executescript("""
    PRAGMA foreign_keys = ON;
    
    CREATE TABLE IF NOT EXISTS access (
    access_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    access_name VARCHAR(50) NOT NULL
    );
    
    CREATE TABLE IF NOT EXISTS role (
    role_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    role_name VARCHAR(50) NOT NULL
    );
    
    CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    serial_number VARCHAR(13) NOT NULL UNIQUE,
    access_id INTEGER,
    role_id INTEGER,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    sex VARCHAR(1) NOT NULL CHECK (sex = 'M' or sex = 'F'),
    CIN VARCHAR(8) NOT NULL UNIQUE,
    email VARCHAR(50) UNIQUE CHECK (email LIKE '%@%'),
    phone_number DECIMAL(10,0) UNIQUE,
    birth_date DATE CHECK (birth_date < CURRENT_TIMESTAMP),
    qr_code TEXT UNIQUE NOT NULL,
    photo_url TEXT UNIQUE,
    assigned_at DATE,
    role_assigned_at DATE,
    FOREIGN KEY (access_id) REFERENCES access(access_id) ON DELETE SET NULL,
    FOREIGN KEY (role_id) REFERENCES role(role_id) ON DELETE SET NULL
    );
    
    CREATE TABLE IF NOT EXISTS camera (
    camera_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    serial_number VARCHAR(13) NOT NULL UNIQUE,
    model_name TEXT,
    location_name TEXT,
    latitude REAL NOT NULL CHECK (latitude <= 90 and latitude >= -90),
    longitude REAL NOT NULL CHECK (longitude <= 180 and longitude >= -180),
    operational_status VARCHAR(50) NOT NULL DEFAULT 'active',
    stream_url TEXT UNIQUE NOT NULL
    );
    
    CREATE TABLE IF NOT EXISTS event (
    event_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    source_type VARCHAR(50) NOT NULL,
    event_name VARCHAR(50) NOT NULL,
    event_timestamp DATETIME NOT NULL CHECK (event_timestamp <= CURRENT_TIMESTAMP),
    confidence_score DECIMAL(3,2) CHECK (confidence_score <= 1 AND confidence_score >= 0),
    review_status VARCHAR(50) DEFAULT 'pending',
    camera_id INTEGER,
    record_by_user_id INTEGER,
    recorded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (camera_id) REFERENCES camera(camera_id) ON DELETE SET NULL,
    FOREIGN KEY (record_by_user_id) REFERENCES users(user_id) ON DELETE SET NULL
    );
    
    CREATE TABLE IF NOT EXISTS citizen (
    Citizen_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    first_name VARCHAR(50) NOT NULL DEFAULT 'unknown',
    last_name VARCHAR(50) NOT NULL DEFAULT 'unknown',
    birth_date DATE CHECK (birth_date <= CURRENT_TIMESTAMP),
    sex VARCHAR(1) NOT NULL CHECK (sex = 'M' OR sex ='F'),
    address VARCHAR(50) NOT NULL DEFAULT 'unknown',
    cin VARCHAR(8) NOT NULL UNIQUE,
    is_alive VARCHAR(1) CHECK (is_alive ='Y' OR is_alive ='N'),
    qr_code TEXT NOT NULL,
    administration_status VARCHAR(50) NOT NULL DEFAULT 'regular',
    phone_number VARCHAR(10) NOT NULL UNIQUE,
    email VARCHAR(50) NOT NULL UNIQUE CHECK (email LIKE '%@%')
    );
    
    CREATE TABLE IF NOT EXISTS vehicle (
    vehicle_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    plate_number VARCHAR(10) NOT NULL UNIQUE,
    serial_number VARCHAR(20) NOT NULL UNIQUE,
    citizen_id INTEGER,
    vehicle_type VARCHAR(20) NOT NULL DEFAULT 'unknown',
    brand VARCHAR(50) NOT NULL DEFAULT 'unknown',
    model VARCHAR(50) NOT NULL DEFAULT 'unknown',
    color VARCHAR(50) NOT NULL DEFAULT 'unknown',
    manufacture_year INTEGER DEFAULT NULL CHECK (manufacture_year >= 1900),
    ownership_start_date DATE,
    ownership_end_date DATE,
    decommission_date DATE,
    FOREIGN KEY (citizen_id) REFERENCES citizen(citizen_id) ON DELETE SET NULL
    );
    
    CREATE TABLE IF NOT EXISTS security_case (
    case_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    target_type VARCHAR(50) NOT NULL,
    citizen_id INTEGER,
    vehicle_id INTEGER,
    target_name VARCHAR(50),
    case_description TEXT,
    last_know_location TEXT,
    predicted_zone TEXT,
    case_status VARCHAR(50) NOT NULL DEFAULT 'active',
    FOREIGN KEY (citizen_id) REFERENCES citizen(citizen_id),
    FOREIGN KEY (vehicle_id) REFERENCES vehicle(vehicle_id)
    );
    
    CREATE TABLE IF NOT EXISTS target_log (
    case_id INTEGER NOT NULL,
    sequence_number INTEGER NOT NULL,
    logged_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    location VARCHAR(50) NOT NULL DEFAULT 'unknown',
    predicted_zone VARCHAR(50) NOT NULL DEFAULT 'unknown',
    observation_note TEXT,
    PRIMARY KEY (case_id, sequence_number),
    FOREIGN KEY (case_id) REFERENCES security_case(case_id)
    );
    
    CREATE TABLE IF NOT EXISTS case_event (
    case_id INTEGER NOT NULL,
    event_id INTEGER NOT NULL,
    linked_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    relevance_note TEXT,
    PRIMARY KEY (case_id, event_id),
    FOREIGN KEY (case_id) REFERENCES security_case(case_id),
    FOREIGN KEY (event_id) REFERENCES event(event_id)
    );
    """)

    conn.commit()

def insert_data():


    conn.commit()