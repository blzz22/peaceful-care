from pydantic import BaseModel, EmailStr
from datetime import date
from typing import Optional

# 用户登录相关
class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# 老人信息相关
class ElderBase(BaseModel):
    name: str
    gender: str
    birth_date: Optional[date] = None
    id_card: Optional[str] = None
    room_number: str
    contact_name: str
    contact_phone: str
    health_notes: Optional[str] = ""
    status: Optional[str] = "active"

class ElderCreate(ElderBase):
    pass

class ElderUpdate(ElderBase):
    pass

class Elder(ElderBase):
    id: int
    
    class Config:
        orm_mode = True

# 健康检查记录相关
class DailyCheckBase(BaseModel):
    elder_id: int
    check_date: date
    body_temp: float
    systolic_bp: int
    diastolic_bp: int
    heart_rate: Optional[int] = None
    medication_taken: Optional[bool] = True
    remarks: Optional[str] = ""

class DailyCheckCreate(DailyCheckBase):
    pass

class DailyCheckUpdate(DailyCheckBase):
    pass

class DailyCheck(DailyCheckBase):
    id: int
    elder: Elder
    
    class Config:
        orm_mode = True

# 简化的健康检查记录（带老人姓名和房间号）
class DailyCheckWithElderInfo(BaseModel):
    id: int
    check_date: date
    body_temp: float
    systolic_bp: int
    diastolic_bp: int
    heart_rate: Optional[int] = None
    medication_taken: Optional[bool] = True
    remarks: Optional[str] = ""
    elder_name: str
    room_number: str
    
    class Config:
        orm_mode = True
