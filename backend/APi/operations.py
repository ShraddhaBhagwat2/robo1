# machine_backend/API/operations.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies import get_db
import models
import json
from datetime import datetime

router = APIRouter(prefix="/ops", tags=["Operations"])

# ---------------------------------------------------------
# 1. SCAN API - Called when you click "Scan QR" in Tkinter
# ---------------------------------------------------------
@router.post("/scan-qr")
def scan_reagent_qr(qr_string: str, db: Session = Depends(get_db)):
    """
    Input: "D0001-BATCH2025-PACK1"
    Logic: Adds +50 tests to the local stock JSON.
    """
    try:
        # 1. Parse the QR String
        # Assuming format: Distributor-Batch-Pack (e.g., D0001-BATCH55-PACK1)
        parts = qr_string.split('-')
        if len(parts) < 3:
             raise HTTPException(status_code=400, detail="Invalid QR Format")
             
        dist_code = parts[0]
        batch_id = parts[1]
        
        # 2. Get the latest Stock Snapshot
        last_snapshot = db.query(models.LocalStockSnapshot).order_by(models.LocalStockSnapshot.id.desc()).first()
        
        current_stock = []
        if last_snapshot and last_snapshot.stock_json:
            try:
                current_stock = json.loads(last_snapshot.stock_json)
            except:
                current_stock = []

        # 3. Add the New Item
        new_item = {
            "sr_no": len(current_stock) + 1,
            "batch_id": batch_id,
            "distributor": dist_code,
            "unopened_packs": 1,
            "opened_tests": 0,
            "total": 50, # Assuming 1 pack = 50 tests
            "added_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        current_stock.append(new_item)

        # 4. Save New Snapshot
        new_snapshot = models.LocalStockSnapshot(
            stock_json=json.dumps(current_stock),
            average_consumption=last_snapshot.average_consumption if last_snapshot else 0,
            synced=False # Mark as unsynced so it gets uploaded later
        )
        
        db.add(new_snapshot)
        db.commit()
        
        return {"status": "success", "added_tests": 50, "batch": batch_id, "total_items": len(current_stock)}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ---------------------------------------------------------
# 2. RUN TEST API - Called when you click "Start Analysis"
# ---------------------------------------------------------
@router.post("/run-test")
def run_test_consumption(sample_id: str, db: Session = Depends(get_db)):
    """
    Logic: Deducts 1 test from stock AND logs it in the Consumption table.
    """
    # 1. Get Stock
    snapshot = db.query(models.LocalStockSnapshot).order_by(models.LocalStockSnapshot.id.desc()).first()
    if not snapshot or not snapshot.stock_json:
        raise HTTPException(status_code=400, detail="No Stock Available")
    
    stock_list = json.loads(snapshot.stock_json)
    
    # 2. Find a pack with stock
    stock_deducted = False
    for item in stock_list:
        total = int(item.get("total", 0))
        if total > 0:
            item["total"] = str(total - 1) # Deduct 1
            # Logic to move from 'unopened' to 'opened' could go here
            stock_deducted = True
            break
    
    if not stock_deducted:
        raise HTTPException(status_code=400, detail="Out of Stock!")

    # 3. Save Updated Stock Snapshot
    new_snapshot = models.LocalStockSnapshot(
        stock_json=json.dumps(stock_list),
        average_consumption=snapshot.average_consumption,
        synced=False
    )
    db.add(new_snapshot)
    
    # ---------------------------------------------------------
    # 4. LOG CONSUMPTION (Fixed & Enabled)
    # ---------------------------------------------------------
    from datetime import datetime
    current_month = datetime.now().strftime("%B %Y") # e.g., "December 2025"
    
    # Check if we already have a row for this month
    log_entry = db.query(models.Consumption).filter(models.Consumption.month == current_month).first()
    
    if not log_entry:
        # Create a new row for this month
        log_entry = models.Consumption(
            month=current_month,
            positive=1,     # First test of the month!
            negative=0,
            peak_time_count=0,
            off_peak_time_count=0
        )
        db.add(log_entry)
    else:
        # Update existing row
        log_entry.positive += 1
        
    # 5. Commit Changes
    db.commit()
    
    # Calculate remaining for UI
    total_remaining = sum(int(i["total"]) for i in stock_list)

    return {
        "status": "success", 
        "remaining_stock": total_remaining,
        "message": f"Test run for {sample_id}. Consumption logged."
    }


@router.get("/current-stock")
def get_current_stock(db: Session = Depends(get_db)):
    """
    View the current stock level (Useful for debugging)
    """
    snapshot = db.query(models.LocalStockSnapshot).order_by(models.LocalStockSnapshot.id.desc()).first()
    
    if not snapshot or not snapshot.stock_json:
        return {"total_items": 0, "stock": []}
        
    stock_list = json.loads(snapshot.stock_json)
    
    # Calculate total remaining tests
    total_tests = sum(int(item.get("total", 0)) for item in stock_list)
    
    return {
        "total_tests_remaining": total_tests
    }