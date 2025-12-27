import time
import requests
import sqlite3
import json
from datetime import datetime

# CONFIGURATION
LOCAL_DB_PATH = "test.db"  # Path to your machine's sqlite file
CLOUD_API_URL = "http://127.0.0.1:8000/stock/sync" # YOUR CLOUD URL
MACHINE_ID = "MAH001" # This should ideally come from your activation.json

def get_unsynced_data():
    """Fetch the latest UNSYNCED snapshot from local DB"""
    try:
        conn = sqlite3.connect(LOCAL_DB_PATH)
        cursor = conn.cursor()
        
        # Get the latest row where synced=0 (False)
        cursor.execute("SELECT id, stock_json, average_consumption FROM local_stock_snapshots WHERE synced=0 ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        
        return row
    except Exception as e:
        print(f"Database Error: {e}")
        return None

def mark_as_synced(row_id):
    """Update the local DB to say 'We sent this!'"""
    try:
        conn = sqlite3.connect(LOCAL_DB_PATH)
        cursor = conn.cursor()
        cursor.execute("UPDATE local_stock_snapshots SET synced=1 WHERE id=?", (row_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Update Error: {e}")

def sync_loop():
    print("🚀 Sync Worker Started...")
    while True:
        data = get_unsynced_data()
        
        if data:
            row_id, stock_json, avg_consumption = data
            print(f"📦 Found unsynced data (ID: {row_id}). Sending to Cloud...")
            
            payload = {
                "machine_id": MACHINE_ID,
                "stock_json": stock_json,
                "consumption_count": avg_consumption or 0
            }
            
            try:
                response = requests.post(CLOUD_API_URL, json=payload)
                
                if response.status_code == 200:
                    print("✅ Upload Success!")
                    mark_as_synced(row_id)
                else:
                    print(f"❌ Cloud Error: {response.status_code} - {response.text}")
                    
            except Exception as e:
                print(f"⚠️ Connection Failed: {e}")
        
        else:
            print("💤 No new data. Sleeping...")
            
        time.sleep(60) # Wait 60 seconds before checking again

if __name__ == "__main__":
    sync_loop()