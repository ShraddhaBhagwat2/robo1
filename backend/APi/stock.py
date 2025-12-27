from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import json

from dependencies import get_db
from models import LocalStockSnapshot, MachineActivation

router = APIRouter(prefix="/stock", tags=["Local Stock"])


def check_activation(db):
    return db.query(MachineActivation).filter_by(activated=True).first()


@router.post("/save")
def save_stock_snapshot(payload: dict, db: Session = Depends(get_db)):

    # ✅ BLOCK if machine not activated
    if not check_activation(db):
        raise HTTPException(status_code=403, detail="Machine not activated")

    snapshot = LocalStockSnapshot(
        stock_json=json.dumps(payload["items"]),
        average_consumption=int(payload.get("average_consumption", 0))
    )

    db.add(snapshot)
    db.commit()

    return {"status": "saved"}
