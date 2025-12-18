from datetime import datetime, timedelta, date
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from sqlalchemy import and_
from jose import JWTError, jwt
from passlib.context import CryptContext
import pandas as pd
import os
from typing import List, Optional

from database import get_db, engine
import models, schemas

# 创建数据库表
models.Base.metadata.create_all(bind=engine)

# 初始化FastAPI应用
app = FastAPI(title="安心养老 · 老人健康日检系统", version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # 前端地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# JWT配置
SECRET_KEY = "your-secret-key"  # 生产环境中应使用环境变量
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# 密码哈希上下文
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# 模拟用户数据库（实际项目中应存储在数据库中）
fake_users_db = {
    "admin": {
        "username": "admin",
        "hashed_password": pwd_context.hash("123456"),
    }
}

# 验证密码
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# 获取用户
def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return user_dict

# 认证用户
def authenticate_user(fake_db, username: str, password: str):
    user = get_user(fake_db, username)
    if not user:
        return False
    if not verify_password(password, user["hashed_password"]):
        return False
    return user

# 创建访问令牌
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# OAuth2密码Bearer令牌
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username)
    except JWTError:
        raise credentials_exception
    user = get_user(fake_users_db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user

# 登录接口
@app.post("/login", response_model=schemas.Token)
async def login_for_access_token(user_login: schemas.UserLogin, db: Session = Depends(get_db)):
    user = authenticate_user(fake_users_db, user_login.username, user_login.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# 老人管理接口

# 获取所有老人
@app.get("/elders", response_model=List[schemas.Elder])
def get_elders(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return db.query(models.Elder).all()

# 根据ID获取老人
@app.get("/elders/{elder_id}", response_model=schemas.Elder)
def get_elder(elder_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    elder = db.query(models.Elder).filter(models.Elder.id == elder_id).first()
    if elder is None:
        raise HTTPException(status_code=404, detail="Elder not found")
    return elder

# 创建老人
@app.post("/elders", response_model=schemas.Elder)
def create_elder(elder: schemas.ElderCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_elder = models.Elder(**elder.dict())
    db.add(db_elder)
    db.commit()
    db.refresh(db_elder)
    return db_elder

# 更新老人信息
@app.put("/elders/{elder_id}", response_model=schemas.Elder)
def update_elder(elder_id: int, elder: schemas.ElderUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_elder = db.query(models.Elder).filter(models.Elder.id == elder_id).first()
    if db_elder is None:
        raise HTTPException(status_code=404, detail="Elder not found")
    for field, value in elder.dict().items():
        setattr(db_elder, field, value)
    db.commit()
    db.refresh(db_elder)
    return db_elder

# 删除老人（软删除）
@app.delete("/elders/{elder_id}", response_model=schemas.Elder)
def delete_elder(elder_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_elder = db.query(models.Elder).filter(models.Elder.id == elder_id).first()
    if db_elder is None:
        raise HTTPException(status_code=404, detail="Elder not found")
    db_elder.status = "left"
    db.commit()
    db.refresh(db_elder)
    return db_elder

# 健康检查记录接口

# 获取健康检查记录（支持按日期筛选）
@app.get("/checks", response_model=List[schemas.DailyCheckWithElderInfo])
def get_checks(check_date: Optional[date] = None, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    query = db.query(models.DailyCheck)
    if check_date:
        query = query.filter(models.DailyCheck.check_date == check_date)
    checks = query.all()
    result = []
    for check in checks:
        result.append({
            "id": check.id,
            "check_date": check.check_date,
            "body_temp": check.body_temp,
            "systolic_bp": check.systolic_bp,
            "diastolic_bp": check.diastolic_bp,
            "heart_rate": check.heart_rate,
            "medication_taken": check.medication_taken,
            "remarks": check.remarks,
            "elder_name": check.elder.name,
            "room_number": check.elder.room_number
        })
    return result

# 创建健康检查记录
@app.post("/checks", response_model=schemas.DailyCheck)
def create_check(check: schemas.DailyCheckCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    # 检查是否已存在当天记录
    existing_check = db.query(models.DailyCheck).filter(
        and_(models.DailyCheck.elder_id == check.elder_id, models.DailyCheck.check_date == check.check_date)
    ).first()
    if existing_check:
        raise HTTPException(status_code=400, detail="Daily check already exists for this elder on this date")
    
    db_check = models.DailyCheck(**check.dict())
    db.add(db_check)
    db.commit()
    db.refresh(db_check)
    return db_check

# 更新健康检查记录
@app.put("/checks/{check_id}", response_model=schemas.DailyCheck)
def update_check(check_id: int, check: schemas.DailyCheckUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_check = db.query(models.DailyCheck).filter(models.DailyCheck.id == check_id).first()
    if db_check is None:
        raise HTTPException(status_code=404, detail="Daily check not found")
    for field, value in check.dict().items():
        setattr(db_check, field, value)
    db.commit()
    db.refresh(db_check)
    return db_check

# 删除健康检查记录
@app.delete("/checks/{check_id}")
def delete_check(check_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_check = db.query(models.DailyCheck).filter(models.DailyCheck.id == check_id).first()
    if db_check is None:
        raise HTTPException(status_code=404, detail="Daily check not found")
    db.delete(db_check)
    db.commit()
    return {"message": "Daily check deleted successfully"}

# 导出健康检查记录为Excel
@app.get("/checks/export")
def export_checks(check_date: date, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    checks = db.query(models.DailyCheck).filter(models.DailyCheck.check_date == check_date).all()
    
    # 准备导出数据
    data = []
    for check in checks:
        data.append({
            "老人姓名": check.elder.name,
            "房间号": check.elder.room_number,
            "检查日期": check.check_date,
            "体温": check.body_temp,
            "高压": check.systolic_bp,
            "低压": check.diastolic_bp,
            "心率": check.heart_rate if check.heart_rate else "",
            "是否服药": "是" if check.medication_taken else "否",
            "备注": check.remarks
        })
    
    # 创建Excel文件
    df = pd.DataFrame(data)
    filename = f"健康检查记录_{check_date.strftime('%Y-%m-%d')}.xlsx"
    filepath = os.path.join(os.getcwd(), filename)
    df.to_excel(filepath, index=False)
    
    # 返回文件
    return FileResponse(filepath, filename=filename, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

# 启动应用
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
