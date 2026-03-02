# main.py
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import shutil
import os
from datetime import datetime

from pet_detector import PetBehaviorDetector
from health_monitor import PetHealthMonitor

app = FastAPI(
    title="Pet AI API",
    description="AI宠物健康监测系统API",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化组件
detector = PetBehaviorDetector()
health_monitor = PetHealthMonitor()

# 数据模型
class HealthMetrics(BaseModel):
    daily_activity: int = 3000
    sleep_hours: float = 10
    eating_normal: bool = True
    abnormal_detected: bool = False
    activity_history: Optional[List[dict]] = None

class PetProfile(BaseModel):
    name: str
    breed: str
    age: int
    weight: float

# API端点
@app.get("/")
def read_root():
    return {"message": "Pet AI API 运行中", "version": "1.0.0"}

@app.post("/api/v1/detect/video")
async def detect_video(file: UploadFile = File(...)):
    """上传视频进行行为检测"""
    try:
        # 保存上传的文件
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 处理视频
        results = detector.process_video(temp_path)
        
        # 清理临时文件
        os.remove(temp_path)
        
        # 统计结果
        total_alerts = sum(len(r['alerts']) for r in results)
        
        return {
            "status": "success",
            "total_frames": len(results),
            "total_alerts": total_alerts,
            "results": results[:10]  # 只返回前10帧结果
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/detect/image")
async def detect_image(file: UploadFile = File(...)):
    """上传图片进行行为检测"""
    try:
        # 保存上传的文件
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 处理图片
        result = detector.analyze_image(temp_path)
        
        # 清理临时文件
        os.remove(temp_path)
        
        return {
            "status": "success",
            "detections": result['detections'],
            "alerts": result['alerts'],
            "alert_needed": result['alert_needed']
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/health/score")
def health_score(metrics: HealthMetrics):
    """计算健康评分"""
    result = health_monitor.health_score(metrics.dict())
    return result

@app.post("/api/v1/health/trend")
def health_trend(activity_data: List[dict]):
    """分析活动趋势"""
    result = health_monitor.analyze_activity_trend(activity_data)
    return result

@app.post("/api/v1/health/report")
def weekly_report(pet_profile: PetProfile, metrics: HealthMetrics):
    """生成周健康报告"""
    pet_data = {
        **pet_profile.dict(),
        **metrics.dict()
    }
    report = health_monitor.generate_weekly_report(pet_data)
    return report

@app.get("/api/v1/health/thresholds")
def get_thresholds():
    """获取健康指标阈值"""
    return health_monitor.thresholds

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
