# AMap 高德地图

## 概况

| 指标 | 数值 |
|------|------|
| 状态 | ✅ 已配置，API Key 有效 |
| API Key | 6d9884a...e1a87f |
| 工具位置 | `tools/amap-query.sh`, `tools/amap-route.sh` |
| Skill位置 | `workspace/skills/amap/` |

## 核心功能

```json
[
  {
    "id": "amap-func-001",
    "fact": "路线规划：支持驾车路线、距离、耗时、过路费查询",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "amap-func-002",
    "fact": "实时路况：支持矩形区域路况查询",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "amap-func-003",
    "fact": "POI搜索：支持周边地点搜索",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "amap-func-004",
    "fact": "天气查询：支持城市天气信息",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  }
]
```

## 使用方式

### 即时查询
```bash
# 路线规划（自动地理编码）
./tools/amap-route.sh "天安门" "国贸" "北京"

# POI搜索
./tools/amap-query.sh poi "加油站" "北京"

# 天气
./tools/amap-query.sh weather "北京"
```

### 自动监控（Cron）
可配置定时任务，在特定时间自动查询路况并推送通知。

## 常用路线（待用户添加）

```json
{
  "home_to_work": {
    "name": "家→公司",
    "from": "",
    "to": "",
    "city": "北京"
  }
}
```

## API 限制

- 免费版：5000次/天
- 需要 Web服务 类型 Key
