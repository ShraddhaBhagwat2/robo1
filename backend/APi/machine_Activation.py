# machine_backend/main.py
from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from database import SessionLocal
import models
from dependencies import get_db
from datetime import datetime

router = APIRouter(prefix="/activation",tags=["Activation"])
@router.post("/activate")
def activate_machine(data: dict, db: Session = Depends(get_db)):

    activation = models.MachineActivation(
        machine_id=data["machine_id"],
        dist_name=data["dist_name"],
        dist_code=data["dist_code"],
        activated=True,
        activated_at=datetime.utcnow()
    )

    db.add(activation)
    db.commit()
    return {"status": "activated"}
