from sqlalchemy import (
    Column,
    String,
    Integer,
    DateTime,
    Text,
    func,
    Boolean,
)
from database import Base
from datetime import datetime

class MachineActivation(Base):
    __tablename__ = "machine_activation"

    id = Column(Integer, primary_key=True)
    machine_id = Column(String(50))
    
    # ✅ Fixed: Changed to match your Tkinter payload exactly
    dist_name = Column(String(100))  
    dist_code = Column(String(50))   

    activated = Column(Boolean, default=False)
    activated_at = Column(DateTime, default=datetime.utcnow)

class LocalStockSnapshot(Base):
    __tablename__ = "local_stock_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_json = Column(Text, nullable=False)
    average_consumption = Column(Integer)
    synced = Column(Boolean, default=False)
    retry_count = Column(Integer, default=0)
    last_sync_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.current_timestamp())

class Consumption(Base):
    __tablename__ = "consumption_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    month = Column(String(20))
    negative = Column(Integer, default=0)
    positive = Column(Integer, default=0)
    peak_time_count = Column(Integer, default=0)
    off_peak_time_count = Column(Integer, default=0) 
    created_at = Column(DateTime, default=datetime.utcnow)