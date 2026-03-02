# demo_api.py - 简化版API，用于演示
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from datetime import datetime

app = FastAPI(
    title="Pet AI API - Demo",
    description="AI宠物健康监测系统API演示版",
    version="1.0.0-demo"
)

# 数据模型
class HealthMetrics(BaseModel):
    daily_activity: int = 3000
    sleep_hours: float = 10
    eating_normal: bool = True
    abnormal_detected: bool = False

class PetProfile(BaseModel):
    name: str
    breed: str
    age: int
    weight: float

# 模拟健康评分计算
def calculate_health_score(metrics):
    scores = {
        'activity': min(metrics['daily_activity'] / 3600, 1.0) * 25,
        'sleep': min(metrics['sleep_hours'] / 12, 1.0) * 25,
        'eating': 25 if metrics['eating_normal'] else 15,
        'behavior': 25 if not metrics['abnormal_detected'] else 10
    }
    
    total_score = sum(scores.values())
    
    if total_score >= 90:
        grade, status = 'A', '优秀'
    elif total_score >= 75:
        grade, status = 'B', '良好'
    elif total_score >= 60:
        grade, status = 'C', '一般'
    else:
        grade, status = 'D', '需关注'
    
    # 生成建议
    recommendations = []
    if scores['activity'] < 20:
        recommendations.append({
            'category': '运动',
            'issue': '活动量不足',
            'suggestion': '建议增加户外活动时间，每天至少散步30分钟',
            'priority': 'high'
        })
    
    if scores['behavior'] < 20:
        recommendations.append({
            'category': '行为',
            'issue': '检测到异常行为',
            'suggestion': '建议密切观察或咨询兽医',
            'priority': 'high'
        })
    
    if not recommendations:
        recommendations.append({
            'category': '整体',
            'issue': '无',
            'suggestion': '健康状况良好，继续保持',
            'priority': 'low'
        })
    
    return {
        'total_score': round(total_score, 1),
        'grade': grade,
        'status': status,
        'breakdown': {k: round(v, 1) for k, v in scores.items()},
        'recommendations': recommendations
    }

# API端点
@app.get("/")
def read_root():
    return {
        "message": "🐾 Pet AI API 演示版运行中",
        "version": "1.0.0-demo",
        "docs": "/docs",
        "endpoints": [
            "/api/v1/health/score",
            "/api/v1/health/report"
        ]
    }

@app.post("/api/v1/health/score")
def health_score(metrics: HealthMetrics):
    """计算健康评分"""
    result = calculate_health_score(metrics.dict())
    return {
        "status": "success",
        "timestamp": datetime.now().isoformat(),
        **result
    }

@app.post("/api/v1/health/report")
def weekly_report(pet_profile: PetProfile, metrics: HealthMetrics):
    """生成周健康报告"""
    health_result = calculate_health_score(metrics.dict())
    
    report = {
        "status": "success",
        "report_type": "周健康报告",
        "generated_at": datetime.now().isoformat(),
        "pet_info": {
            "name": pet_profile.name,
            "breed": pet_profile.breed,
            "age": f"{pet_profile.age}岁",
            "weight": f"{pet_profile.weight}kg"
        },
        "health_summary": health_result,
        "next_check": "建议7天后复查"
    }
    
    return report

@app.get("/api/v1/detect/demo")
def detect_demo():
    """行为检测演示"""
    return {
        "status": "success",
        "message": "这是演示端点，完整版需要上传视频/图片",
        "demo_result": {
            "detections": [
                {"class": "正常活动", "confidence": 0.95, "time": "14:30:22"},
                {"class": "进食", "confidence": 0.88, "time": "12:15:10"}
            ],
            "alerts": [],
            "summary": "今日活动正常，无异常行为"
        }
    }

if __name__ == "__main__":
    print("🚀 启动 Pet AI API 演示版...")
    print("📖 API文档: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
