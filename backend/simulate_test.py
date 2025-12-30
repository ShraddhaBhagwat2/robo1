import sqlite3
from datetime import datetime

# CONFIGURATION
DB_PATH = "test.db"

def inject_dummy_record():
    print("💉 Injecting a Fake Patient Record into Local DB...")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. Create the table if it doesn't exist (Just in case)
    # This matches the schema we defined in models.py
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS test_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sample_id TEXT NOT NULL,
        patient_name TEXT,
        test_name TEXT,
        result_value TEXT,
        result_status TEXT,
        parasite_detected BOOLEAN,
        parasite_species TEXT,
        synced BOOLEAN DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # 2. Insert a Fake Record
    # Notice: synced=0 (False) so the Sync Script picks it up
    dummy_data = (
        "TEST-SAMPLE-999",  # sample_id
        "Test Patient (Backend)", # patient_name
        "Malaria Rapid",    # test_name
        "Positive",         # result_value
        "F",                # result_status (F=Fail/Sick)
        1,                  # parasite_detected (True)
        "P. Falciparum",    # parasite_species
        0,                  # synced (0 = False)
        datetime.now()      # created_at
    )
    
    cursor.execute("""
        INSERT INTO test_results 
        (sample_id, patient_name, test_name, result_value, result_status, parasite_detected, parasite_species, synced, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, dummy_data)
    
    conn.commit()
    conn.close()
    
    print("✅ Success! Fake record saved to 'test.db'.")
    print("👀 Watch your machine_sync.py terminal now...")

if __name__ == "__main__":
    inject_dummy_record()