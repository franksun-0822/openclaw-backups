---
name: pet-ai
description: AI宠物创业技术栈完全指南 - 包含计算机视觉、行为识别、健康监测、本地部署等技术实现
homepage: https://github.com/openclaw/skills/pet-ai
metadata:
  {
    "openclaw":
      {
        "emoji": "🐾",
        "os": ["darwin", "linux"],
        "requires": { "bins": ["python3", "docker"] },
      },
  }
---

# AI宠物创业技术栈完全指南

本技能文档提供AI宠物领域从0到1的完整技术实现方案，包括行为识别、健康监测、本地部署等核心技术。

## 目录

1. [技术架构概览](#技术架构概览)
2. [计算机视觉 - YOLOv8行为识别](#计算机视觉---yolov8行为识别)
3. [健康监测算法](#健康监测算法)
4. [本地部署大模型](#本地部署大模型)
5. [Docker部署配置](#docker部署配置)
6. [快速开始](#快速开始)

---

## 技术架构概览

```
┌─────────────────────────────────────────────────────────┐
│                      应用层                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  宠物健康App  │  │  监测Dashboard│  │  告警通知    │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
├─────────────────────────────────────────────────────────┤
│                      API层                               │
│              FastAPI + WebSocket + Redis                │
├─────────────────────────────────────────────────────────┤
│                      AI模型层                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  YOLOv8      │  │  DeepSeek    │  │  Qwen3       │  │
│  │  行为识别    │  │  健康分析    │  │  对话问答    │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
├─────────────────────────────────────────────────────────┤
│                      数据层                              │
│  PostgreSQL + Milvus(向量) + MinIO(文件)                │
└─────────────────────────────────────────────────────────┘
```

---

## 计算机视觉 - YOLOv8行为识别

### 环境准备

```bash
# 创建虚拟环境
python3 -m venv pet-ai-env
source pet-ai-env/bin/activate

# 安装依赖
pip install ultralytics opencv-python torch torchvision
```

### 核心代码：宠物行为检测器

```python
# pet_detector.py
import cv2
import torch
from ultralytics import YOLO
from datetime import datetime
import numpy as np

class PetBehaviorDetector:
    """宠物行为检测器 - 基于YOLOv8"""
    
    def __init__(self, model_path='yolov8n.pt'):
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model = YOLO(model_path)
        self.model.to(self.device)
        
        # 宠物行为类别定义
        self.behavior_classes = {
            'normal': '正常',
            'eating': '进食',
            'sleeping': '睡眠',
            'playing': '玩耍',
            'scratching': '抓挠',
            'limping': '跛行',
            'shaking': '抽搐',
            'vomiting': '呕吐',
            'lethargy': '精神萎靡'
        }
        
        # 告警阈值
        self.alert_threshold = 0.75
        self.abnormal_behaviors = ['shaking', 'vomiting', 'lethargy', 'limping']
    
    def analyze_frame(self, frame):
        """分析单帧画面"""
        results = self.model(frame, verbose=False)
        
        detections = []
        alerts = []
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                class_name = result.names[cls]
                
                detection = {
                    'class': class_name,
                    'confidence': round(conf, 3),
                    'bbox': box.xyxy[0].tolist(),
                    'timestamp': datetime.now().isoformat()
                }
                
                detections.append(detection)
                
                # 异常行为检测
                if class_name in self.abnormal_behaviors and conf > self.alert_threshold:
                    alerts.append({
                        'type': 'abnormal_behavior',
                        'behavior': class_name,
                        'confidence': conf,
                        'severity': 'high' if conf > 0.9 else 'medium'
                    })
        
        return {
            'detections': detections,
            'alerts': alerts,
            'alert_needed': len(alerts) > 0
        }
    
    def process_video(self, video_path, output_path=None):
        """处理视频文件"""
        cap = cv2.VideoCapture(video_path)
        
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        results = []
        frame_count = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # 每5帧分析一次
            if frame_count % 5 == 0:
                analysis = self.analyze_frame(frame)
                results.append(analysis)
                
                # 绘制检测框
                for det in analysis['detections']:
                    x1, y1, x2, y2 = map(int, det['bbox'])
                    color = (0, 255, 0) if det['class'] not in self.abnormal_behaviors else (0, 0, 255)
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(frame, f"{det['class']} {det['confidence']:.2f}", 
                               (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            if output_path:
                out.write(frame)
            
            frame_count += 1
        
        cap.release()
        if output_path:
            out.release()
        
        return results
```

### 自定义训练脚本

```python
# train_custom_model.py
from ultralytics import YOLO

# 加载预训练模型
model = YOLO('yolov8n.pt')

# 训练自定义宠物行为检测模型
results = model.train(
    data='pet_behavior.yaml',  # 数据集配置文件
    epochs=100,
    imgsz=640,
    batch=16,
    device='cuda',
    project='pet_ai_models',
    name='behavior_detector',
    exist_ok=True
)

# 验证模型
metrics = model.val()
print(f"mAP50: {metrics.box.map50:.3f}")
print(f"mAP75: {metrics.box.map75:.3f}")
```

---

## 健康监测算法

### 时序分析 - 健康趋势预测

```python
# health_monitor.py
import pandas as pd
import numpy as np
from prophet import Prophet
from sklearn.ensemble import IsolationForest
import json

class PetHealthMonitor:
    """宠物健康监测 - 基于时序分析和异常检测"""
    
    def __init__(self):
        self.activity_threshold = 3600  # 活动量阈值（步/小时）
        self.sleep_threshold = 12  # 睡眠时长阈值（小时）
        
    def analyze_activity_trend(self, activity_data):
        """分析活动趋势"""
        df = pd.DataFrame(activity_data)
        df['ds'] = pd.to_datetime(df['timestamp'])
        df['y'] = df['activity_count']
        
        # 使用Prophet进行时序预测
        model = Prophet(
            daily_seasonality=True,
            weekly_seasonality=True,
            yearly_seasonality=False,
            interval_width=0.95
        )
        
        model.fit(df)
        
        # 预测未来7天
        future = model.make_future_dataframe(periods=7)
        forecast = model.predict(future)
        
        # 检测异常
        anomaly_detector = IsolationForest(contamination=0.1, random_state=42)
        df['anomaly'] = anomaly_detector.fit_predict(df[['y']])
        
        anomalies = df[df['anomaly'] == -1]
        
        return {
            'forecast': forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].to_dict('records'),
            'anomalies': anomalies[['ds', 'y']].to_dict('records'),
            'trend': 'decreasing' if forecast['yhat'].iloc[-1] < forecast['yhat'].iloc[0] else 'increasing'
        }
    
    def health_score(self, metrics):
        """计算健康评分"""
        scores = {
            'activity': min(metrics['daily_activity'] / self.activity_threshold, 1.0) * 25,
            'sleep': min(metrics['sleep_hours'] / self.sleep_threshold, 1.0) * 25,
            'eating': 25 if metrics['eating_normal'] else 15,
            'behavior': 25 if not metrics['abnormal_detected'] else 10
        }
        
        total_score = sum(scores.values())
        
        return {
            'total_score': total_score,
            'grade': 'A' if total_score >= 90 else 'B' if total_score >= 75 else 'C' if total_score >= 60 else 'D',
            'breakdown': scores,
            'recommendations': self._generate_recommendations(scores)
        }
    
    def _generate_recommendations(self, scores):
        """生成健康建议"""
        recommendations = []
        
        if scores['activity'] < 20:
            recommendations.append("活动量不足，建议增加户外活动时间")
        
        if scores['sleep'] < 20:
            recommendations.append("睡眠不足，建议检查睡眠环境")
        
        if scores['eating'] < 20:
            recommendations.append("食欲不振，建议就医检查")
        
        if scores['behavior'] < 20:
            recommendations.append("检测到异常行为，建议密切观察或咨询兽医")
        
        return recommendations
```

---

## 本地部署大模型

### Ollama部署配置

```bash
#!/bin/bash
# setup_ollama.sh - Ollama一键安装脚本

# 安装Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 拉取宠物AI专用模型
ollama pull qwen3:7b
ollama pull deepseek:7b
ollama pull llava:7b  # 视觉理解

# 创建自定义模型（宠物健康助手）
cat > pet_health_model << 'EOF'
FROM qwen3:7b
SYSTEM """你是一位专业的宠物健康助手。请基于用户提供的宠物数据，给出专业的健康分析和建议。
注意：
1. 你的建议仅供参考，严重情况必须建议就医
2. 使用通俗易懂的语言
3. 提供具体的 actionable 建议
"""
EOF

ollama create pet-health -f pet_health_model

# 启动服务
ollama serve &
```

### LLM集成代码

```python
# llm_integration.py
import requests
import json
from typing import List, Dict

class PetAIAssistant:
    """宠物AI助手 - 基于本地部署大模型"""
    
    def __init__(self, base_url="http://localhost:11434"):
        self.base_url = base_url
        self.model = "pet-health"
    
    def analyze_health_report(self, pet_data: Dict) -> str:
        """分析宠物健康报告"""
        
        prompt = f"""
请分析以下宠物健康数据并给出建议：

宠物信息：
- 品种：{pet_data.get('breed', '未知')}
- 年龄：{pet_data.get('age', '未知')}岁
- 体重：{pet_data.get('weight', '未知')}kg

监测数据：
- 日均活动量：{pet_data.get('daily_activity', 0)}步
- 睡眠时长：{pet_data.get('sleep_hours', 0)}小时
- 进食情况：{pet_data.get('eating_status', '正常')}
- 异常行为检测：{pet_data.get('abnormal_behaviors', '无')}

请提供：
1. 整体健康状况评估
2. 潜在风险提示
3. 具体养护建议
4. 是否需要就医
"""
        
        response = self._call_model(prompt)
        return response
    
    def _call_model(self, prompt: str) -> str:
        """调用本地模型"""
        
        response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }
        )
        
        if response.status_code == 200:
            return response.json()['response']
        else:
            return f"Error: {response.status_code}"
    
    def generate_care_plan(self, pet_profile: Dict) -> Dict:
        """生成个性化养护计划"""
        
        prompt = f"""
为以下宠物生成一周养护计划：

宠物档案：
{json.dumps(pet_profile, ensure_ascii=False, indent=2)}

请生成包含以下内容的一周计划（JSON格式）：
- 每日活动安排
- 饮食建议
- 健康监测要点
- 周末特别活动
"""
        
        response = self._call_model(prompt)
        
        try:
            return json.loads(response)
        except:
            return {"raw_response": response}
```

---

## Docker部署配置

### Docker Compose完整配置

```yaml
# docker-compose.yml
version: '3.8'

services:
  # 后端API服务
  api:
    build:
      context: ./api
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/petai
      - REDIS_URL=redis://redis:6379
      - OLLAMA_HOST=http://ollama:11434
      - MINIO_ENDPOINT=minio:9000
    depends_on:
      - db
      - redis
      - ollama
      - minio
    volumes:
      - ./models:/app/models
      - ./uploads:/app/uploads
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]

  # Ollama服务（GPU加速）
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]

  # PostgreSQL数据库
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: petai
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  # Redis缓存
  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"

  # MinIO对象存储
  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    volumes:
      - minio_data:/data
    ports:
      - "9000:9000"
      - "9001:9001"

  # Milvus向量数据库（用于AI检索）
  milvus:
    image: milvusdb/milvus:latest
    ports:
      - "19530:19530"
    volumes:
      - milvus_data:/var/lib/milvus

  # 前端应用
  web:
    build:
      context: ./web
      dockerfile: Dockerfile
    ports:
      - "3000:80"
    depends_on:
      - api

volumes:
  ollama_data:
  postgres_data:
  redis_data:
  minio_data:
  milvus_data:
```

### API服务Dockerfile

```dockerfile
# api/Dockerfile
FROM python:3.10-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

### Python依赖清单

```txt
# requirements.txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
redis==5.0.1
minio==7.2.0
python-multipart==0.0.6
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4

# AI/ML
ultralytics==8.0.200
torch==2.1.0
torchvision==0.16.0
prophet==1.1.5
scikit-learn==1.3.2
numpy==1.24.3
pandas==2.0.3
opencv-python==4.8.1.78
Pillow==10.1.0

# Vector DB
pymilvus==2.3.3

# Utils
requests==2.31.0
python-dotenv==1.0.0
pydantic==2.5.0
httpx==0.25.2
```

---

## 快速开始

### 1. 克隆并启动

```bash
# 克隆项目
git clone https://github.com/yourusername/pet-ai-system.git
cd pet-ai-system

# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps
```

### 2. 初始化模型

```bash
# 进入Ollama容器，下载模型
docker-compose exec ollama ollama pull qwen3:7b
docker-compose exec ollama ollama pull llava:7b

# 创建自定义模型
docker-compose exec ollama ollama create pet-health -f /models/pet_health_model
```

### 3. 运行示例

```python
# 测试行为检测
from pet_detector import PetBehaviorDetector

detector = PetBehaviorDetector()
results = detector.process_video('input.mp4', 'output.mp4')

# 测试健康分析
from health_monitor import PetHealthMonitor

monitor = PetHealthMonitor()
pet_data = {
    'daily_activity': 4500,
    'sleep_hours': 14,
    'eating_status': '正常',
    'abnormal_behaviors': []
}

score = monitor.health_score(pet_data)
print(f"健康评分: {score['total_score']} ({score['grade']})")
```

---

## 参考资源

- [YOLOv8官方文档](https://docs.ultralytics.com/)
- [Ollama GitHub](https://github.com/ollama/ollama)
- [Prophet预测库](https://facebook.github.io/prophet/)
- [FastAPI文档](https://fastapi.tiangolo.com/)

---

_Last updated: 2026-02-20_
