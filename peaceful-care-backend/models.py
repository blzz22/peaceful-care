from sqlalchemy import Column, Integer, String, Float, Boolean, Date, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from database import Base

class Elder(Base):
    __tablename__ = "elders"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    gender = Column(String(10))  # "男" / "女"
    birth_date = Column(Date, nullable=True)
    id_card = Column(String(18), unique=True, nullable=True)
    room_number = Column(String(20), index=True)
    contact_name = Column(String(100))
    contact_phone = Column(String(20))
    health_notes = Column(Text, default="")
    status = Column(String(20), default="active")  # "active" or "left"
    
    # Relationship
    daily_checks = relationship("DailyCheck", back_populates="elder")

class DailyCheck(Base):
    __tablename__ = "daily_checks"
    id = Column(Integer, primary_key=True, index=True)
    elder_id = Column(Integer, ForeignKey("elders.id"))
    check_date = Column(Date, index=True)  # 如 2025-12-18
    body_temp = Column(Float)
    systolic_bp = Column(Integer)
    diastolic_bp = Column(Integer)
    heart_rate = Column(Integer, nullable=True)
    medication_taken = Column(Boolean, default=True)
    remarks = Column(Text, default="")
    
    # Relationship
    elder = relationship("Elder", back_populates="daily_checks")
    
    # 联合唯一索引：防止同一天重复录入
    __table_args__ = (UniqueConstraint('elder_id', 'check_date', name='_elder_date_uc'),)
