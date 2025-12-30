import time
import requests
import sqlite3
import json
from datetime import datetime

from sqlalchemy import true

# ==========================================
# CONFIGURATION
# ==========================================
LOCAL_DB_PATH = "test.db"
# NOTE: When ready, change 127.0.0.1 to your Public IP (103.88.83.224)
CLOUD_API_URL = "http://127.0.0.1:8000/stock/sync"
CLOUD_TEST_URL = "http://127.0.0.1:8000/sync/test-result"
MACHINE_ID = "MAH001" 

# ==========================================
# 1. STOCK SYNC (Sends Latest Snapshot)
# ==========================================
def sync_stock():
    """Fetches the latest unsynced stock and sends it."""
    try:
        conn = sqlite3.connect(LOCAL_DB_PATH)
        cursor = conn.cursor()
        
        # Get latest unsynced stock
        cursor.execute("SELECT id, stock_json, average_consumption FROM local_stock_snapshots WHERE synced=0 ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        
        if row:
            row_id, stock_json, avg = row
            print(f"📦 Found Stock Update (ID: {row_id}). Sending...")
            
            payload = {
                "machine_id": MACHINE_ID,
                "stock_json": stock_json,
                "consumption_count": avg or 0
            }
            
            try:
                response = requests.post(CLOUD_API_URL, json=payload)
                if response.status_code == 200:
                    print("✅ Stock Upload Success!")
                    conn.execute("UPDATE local_stock_snapshots SET synced=1 WHERE id=?", (row_id,))
                    conn.commit()
                else:
                    print(f"❌ Stock Error: {response.text}")
            except Exception as e:
                print(f"⚠️ Stock Connect Error: {e}")
        else:
            print("👍 No new Stock data to sync.")
            
        conn.close()
    except Exception as e:
        print(f"Stock DB Error: {e}")

# ==========================================
# 2. MIDNIGHT DUMP (Sends ALL Pending Tests)
# ==========================================
def sync_test_results_dump():
    """Loops through ALL unsynced reports and sends them one by one."""
    try:
        conn = sqlite3.connect(LOCAL_DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # 🔥 CHANGED: Removed 'LIMIT 1'. We want ALL unsynced data now.
        cursor.execute("SELECT * FROM test_results WHERE synced=0")
        rows = cursor.fetchall()
        
        if not rows:
            print("👍 No new Test Results to sync.")
            conn.close()
            return

        print(f"🚀 Found {len(rows)} unsynced test results. Starting Dump...")

        for row in rows:
            data = dict(row)
            payload = {
                "sample_id": data["sample_id"],
                "patient_name": data.get("patient_name"),
                "test_name": data["test_name"],
                "result_value": data.get("result_value"),
                "result_status": data.get("result_status"),
                "parasite_detected": bool(data["parasite_detected"]),
                "parasite_species": data.get("parasite_species"),
                "device_id": MACHINE_ID,
                "test_performed_at": str(data.get("created_at"))
            }

            try:
                response = requests.post(CLOUD_TEST_URL, json=payload)
                
                if response.status_code == 200:
                    print(f"   ✅ Sent Sample: {data['sample_id']}")
                    # Mark this specific row as synced
                    conn.execute("UPDATE test_results SET synced=1 WHERE id=?", (data["id"],))
                    conn.commit()
                else:
                    print(f"   ❌ Failed Sample {data['sample_id']}: {response.text}")
            
            except Exception as e:
                print(f"   ⚠️ Connection Error: {e}")
                # Don't break loop, try next one
        
        conn.close()
        print("🏁 Midnight Dump Finished.")

    except Exception as e:
        print(f"Test Result Sync Error: {e}")

# ==========================================
# 3. MAIN SCHEDULER LOOP
# ==========================================
def sync_loop():
    print(f"🕰️ Scheduler Started... Waiting for Midnight (00:00).")
    
    last_run_date = None # Tracks if we already ran today

    while True:
        now = datetime.now()
        
        # --- LOGIC: Run only between 12:00 AM and 12:05 AM ---
        if now.hour == 0 and now.minute < 5:
        
            # Check if we haven't run yet today
            if last_run_date != now.date():
                print("\n🕛 It is Midnight! Waking up for Daily Sync...")
                
                # 1. Run Stock Sync
                sync_stock()
                
                # 2. Run Test Result Dump (Sends all pending reports)
                sync_test_results_dump()
                
                # 3. Mark today as done
                last_run_date = now.date()
                print("✅ Daily Sync Complete. Waiting for tomorrow...\n")
            
            else:
                # We already ran today, just waiting for time to pass 00:05
                pass

        # Check the clock every 60 seconds
        time.sleep(60)

if __name__ == "__main__":
    sync_loop()