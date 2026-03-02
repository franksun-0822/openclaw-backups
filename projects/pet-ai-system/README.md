# 项目概述

Pet AI System - AI宠物健康监测系统

## 功能特性

- 🎥 视频/图片行为检测（YOLOv8）
- 📊 健康评分与趋势分析
- ⚠️ 异常行为告警
- 📱 RESTful API接口
- 🐳 Docker一键部署

## 快速开始

### 方式1：本地运行

```bash
# 1. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行API服务
cd api
python main.py
```

### 方式2：Docker部署

```bash
# 1. 启动所有服务
docker-compose up -d

# 2. 查看服务状态
docker-compose ps

# 3. 查看日志
docker-compose logs -f api
```

## API接口

### 1. 行为检测 - 视频

```bash
curl -X POST "http://localhost:8000/api/v1/detect/video" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@pet_video.mp4"
```

### 2. 行为检测 - 图片

```bash
curl -X POST "http://localhost:8000/api/v1/detect/image" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@pet_image.jpg"
```

### 3. 健康评分

```bash
curl -X POST "http://localhost:8000/api/v1/health/score" \
  -H "Content-Type: application/json" \
  -d '{
    "daily_activity": 4500,
    "sleep_hours": 12,
    "eating_normal": true,
    "abnormal_detected": false
  }'
```

### 4. 周健康报告

```bash
curl -X POST "http://localhost:8000/api/v1/health/report" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "小白",
    "breed": "金毛",
    "age": 3,
    "weight": 25,
    "daily_activity": 4500,
    "sleep_hours": 12,
    "eating_normal": true,
    "abnormal_detected": false
  }'
```

## 项目结构

```
pet-ai-system/
├── api/                    # 后端API
│   ├── main.py            # FastAPI主应用
│   ├── pet_detector.py    # YOLOv8行为检测
│   ├── health_monitor.py  # 健康监测算法
│   └── Dockerfile         # API服务镜像
├── web/                    # 前端应用（待开发）
├── models/                 # 模型文件
├── docs/                   # 文档
├── docker-compose.yml      # Docker编排
└── requirements.txt        # Python依赖
```

## 技术栈

- **后端**: FastAPI + Python 3.10
- **AI模型**: YOLOv8 (Ultralytics)
- **时序分析**: Prophet + scikit-learn
- **部署**: Docker + Docker Compose
- **数据库**: PostgreSQL + Redis (待集成)

## 开发计划

- [x] 基础行为检测
- [x] 健康评分系统
- [x] API接口
- [x] Docker部署
- [ ] Web前端界面
- [ ] 数据库集成
- [ ] LLM健康助手
- [ ] 实时视频流

## 许可证

MIT License
