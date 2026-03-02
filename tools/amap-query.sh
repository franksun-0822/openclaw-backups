#!/bin/bash
# amap-query.sh - 高德地图查询工具
# 使用: ./amap-query.sh <功能> [参数]

AMAP_KEY="${AMAP_KEY:-6d9884a9c197f55ec516d73bede1a87f}"
BASE_URL="https://restapi.amap.com/v3"

# 查询实时路况
traffic_status() {
    local city="$1"
    curl -s "${BASE_URL}/traffic/status/rectangle?key=${AMAP_KEY}&rectangle=${rectangle}&extensions=all" | jq .
}

# 路线规划（驾车）
driving_route() {
    local origin="$1"  # 起点: lng,lat
    local destination="$2"  # 终点: lng,lat
    curl -s "${BASE_URL}/direction/driving?key=${AMAP_KEY}&origin=${origin}&destination=${destination}&extensions=all" | jq '.route.paths[0] | {distance: .distance, duration: .duration, tolls: .tolls, steps: [.steps[].instruction]}'
}

# 地理编码（地址转坐标）
geocode() {
    local address="$1"
    local city="${2:-}"
    curl -s "${BASE_URL}/geocode/geo?key=${AMAP_KEY}&address=${address}&city=${city}" | jq '.geocodes[0] | {location, formatted_address}'
}

# POI搜索
poi_search() {
    local keywords="$1"
    local city="${2:-北京}"
    curl -s "${BASE_URL}/place/text?key=${AMAP_KEY}&keywords=${keywords}&city=${city}&offset=5" | jq '.pois[:5] | map({name, address, location, tel})'
}

# 天气查询
weather() {
    local city="$1"
    curl -s "${BASE_URL}/weather/weatherInfo?key=${AMAP_KEY}&city=${city}&extensions=all" | jq .
}

case "$1" in
    route|driving)
        driving_route "$2" "$3"
        ;;
    geo|geocode)
        geocode "$2" "$3"
        ;;
    poi|search)
        poi_search "$2" "$3"
        ;;
    weather)
        weather "$2"
        ;;
    *)
        echo "用法: $0 <命令> [参数]"
        echo ""
        echo "命令:"
        echo "  route <起点坐标> <终点坐标>  - 驾车路线规划"
        echo "  geo <地址> [城市]            - 地址转坐标"
        echo "  poi <关键词> [城市]          - POI搜索"
        echo "  weather <城市>               - 天气查询"
        echo ""
        echo "示例:"
        echo "  $0 route 116.481028,39.989643 116.434446,39.90816"
        echo "  $0 geo \"天安门\" 北京"
        echo "  $0 poi \"咖啡店\" 上海"
        ;;
esac
