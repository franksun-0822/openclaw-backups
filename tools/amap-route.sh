#!/bin/bash
# amap-route.sh - 智能路线查询（支持地址自动编码）

AMAP_KEY="${AMAP_KEY:-6d9884a9c197f55ec516d73bede1a87f}"
BASE_URL="https://restapi.amap.com/v3"

# 获取坐标
get_location() {
    local address="$1"
    local city="${2:-}"
    local result=$(curl -s "${BASE_URL}/geocode/geo?key=${AMAP_KEY}&address=${address}&city=${city}")
    echo "$result" | jq -r '.geocodes[0].location'
}

# 查询路线
query_route() {
    local origin="$1"
    local destination="$2"
    
    curl -s "${BASE_URL}/direction/driving?key=${AMAP_KEY}&origin=${origin}&destination=${destination}&extensions=all" | jq -r '
    .route.paths[0] | 
    "📍 路线信息\n" +
    "━━━━━━━━━━━━━━━━\n" +
    "🛣️ 距离: " + (.distance | tonumber / 1000 | tostring) + " km\n" +
    "⏱️ 预计时间: " + (.duration | tonumber / 60 | floor | tostring) + " 分钟\n" +
    "💰 过路费: " + (.tolls // "0") + " 元\n" +
    "🚦 红绿灯: " + (.traffic_lights // "0") + " 个\n" +
    "━━━━━━━━━━━━━━━━\n" +
    "导航指引:\n" +
    (.steps | map("• " + .instruction) | join("\n"))
    '
}

# 主逻辑
main() {
    if [ $# -lt 2 ]; then
        echo "用法: $0 <起点地址> <终点地址> [城市]"
        echo ""
        echo "示例:"
        echo "  $0 \"国贸\" \"中关村\" \"北京\""
        echo "  $0 \"上海虹桥机场\" \"外滩\" \"上海\""
        exit 1
    fi
    
    local origin_addr="$1"
    local dest_addr="$2"
    local city="${3:-}"
    
    echo "🗺️ 正在查询路线..."
    echo "起点: $origin_addr"
    echo "终点: $dest_addr"
    echo ""
    
    # 获取起点坐标
    echo "📍 正在定位起点..."
    local origin_loc=$(get_location "$origin_addr" "$city")
    if [ "$origin_loc" = "null" ] || [ -z "$origin_loc" ]; then
        echo "❌ 无法找到起点地址: $origin_addr"
        exit 1
    fi
    echo "   坐标: $origin_loc"
    
    # 获取终点坐标
    echo "📍 正在定位终点..."
    local dest_loc=$(get_location "$dest_addr" "$city")
    if [ "$dest_loc" = "null" ] || [ -z "$dest_loc" ]; then
        echo "❌ 无法找到终点地址: $dest_addr"
        exit 1
    fi
    echo "   坐标: $dest_loc"
    echo ""
    
    # 查询路线
    query_route "$origin_loc" "$dest_loc"
}

main "$@"
