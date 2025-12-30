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

class TestResult(Base):
    __tablename__ = "test_results"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # Sample identification
    sample_id = Column(String(50), nullable=False, index=True)
    patient_id = Column(String(50), nullable=True)
    patient_name = Column(String(200), nullable=True)
    
    # Patient demographics
    patient_first_name = Column(String(100), nullable=True)
    patient_last_name = Column(String(100), nullable=True)
    patient_dob = Column(String(20), nullable=True)
    patient_gender = Column(String(10), nullable=True)
    patient_phone = Column(String(20), nullable=True)
    
    # Test information
    test_name = Column(String(100), nullable=False)
    test_code = Column(String(50), nullable=True)
    loinc_code = Column(String(50), nullable=True)
    
    # Test results
    result_value = Column(String(100), nullable=True)
    result_unit = Column(String(50), nullable=True)
    reference_range = Column(String(100), nullable=True)
    abnormal_flag = Column(String(10), nullable=True)
    result_status = Column(String(10), default='F')
    
    # Parasite-specific results
    parasite_detected = Column(Boolean, default=False)
    parasite_species = Column(String(200), nullable=True)
    parasite_count = Column(Integer, nullable=True)
    microscopy_findings = Column(Text, nullable=True)
    
    # Multiple observations (JSON format)
    observations_json = Column(Text, nullable=True)
    
    # Order information
    order_number = Column(String(50), nullable=True)
    ordering_provider = Column(String(200), nullable=True)
    
    # Device information
    device_id = Column(String(50), nullable=True)
    operator_id = Column(String(50), nullable=True)
    
    # Timestamps
    sample_collected_at = Column(DateTime, nullable=True)
    test_performed_at = Column(DateTime, default=datetime.utcnow)
    result_reported_at = Column(DateTime, nullable=True)
    
    # Record creation time (Cloud timestamp)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Protocol messages
    hl7_message = Column(Text, nullable=True)
    astm_message = Column(Text, nullable=True)
    
    # Transmission status (Cloud Logic)
    transmitted = Column(Boolean, default=False)
    transmitted_at = Column(DateTime, nullable=True)
    transmission_protocol = Column(String(10), nullable=True)
    transmission_status = Column(String(50), nullable=True)
    
    # Sync status
    # Note: On Cloud, 'synced' usually means "Synced to Hospital System" 
    # or it can be ignored since this IS the destination.
    synced = Column(Boolean, default=True) 
    sync_attempts = Column(Integer, default=0)