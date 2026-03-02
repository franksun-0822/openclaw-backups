#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox 文章重新分类脚本
处理"其他文章"分类，细化分类规则
"""

import sqlite3
import os
import re
from datetime import datetime

CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")

# 扩展分类规则 - 覆盖更多主题
EXTENDED_RULES = [
    # 投资/理财/股票
    (['股票', '基金', '投资', '理财', 'a股', '港股', '美股', 'etf', '指数', 
      '价值投资', '巴菲特', '段永平', '韭菜', '止盈', '止损', '仓位', '定投'], 
     '💰 投资理财'),
    
    # 健康/运动/养生
    (['健身', '跑步', '瑜伽', '冥想', '睡眠', '饮食', '营养', '减肥', 
      '健康', '养生', '中医', '体检', '免疫力'],
     '💪 健康与运动'),
    
    # 家庭/育儿/教育
    (['育儿', '教育', '孩子', '亲子', '早教', '学区房', '高考', '考研', 
      '家庭教育', '母婴', '奶粉', '怀孕'],
     '👨‍👩‍👧‍👦 家庭与育儿'),
    
    # 房产/家居/装修
    (['买房', '房产', '房价', '装修', '家居', '宜家', '收纳', '风水', 
      '房贷', '租房', '户型', '楼盘'],
     '🏠 房产与家居'),
    
    # 汽车/出行
    (['汽车', '电动车', '特斯拉', '比亚迪', '新能源', '驾照', '保养', 
      '油耗', '车险', '二手车', '出行', '地铁'],
     '🚗 汽车与出行'),
    
    # 美食/烹饪
    (['美食', '菜谱', '烹饪', '烘焙', '咖啡', '茶', '餐厅', '食材', 
      '厨房', '料理', '米其林'],
     '🍳 美食与烹饪'),
    
    # 旅游/地理
    (['旅游', '旅行', '酒店', '机票', '签证', '攻略', '景点', '日本', 
      '欧洲', '东南亚', '自驾游'],
     '✈️ 旅游与地理'),
    
    # 影视/娱乐
    (['电影', '电视剧', '综艺', '明星', '八卦', '影评', '票房', 'netflix', 
      'hbo', '韩剧', '美剧'],
     '🎬 影视与娱乐'),
    
    # 音乐/艺术
    (['音乐', '演唱会', '乐队', '钢琴', '吉他', '画画', '摄影', '展览', 
      '博物馆', '艺术'],
     '🎨 音乐与艺术'),
    
    # 科技/数码
    (['iphone', 'mac', 'apple', '华为', '小米', '手机', '电脑', '相机', 
      '数码', '科技', '发布会', '评测'],
     '📱 科技与数码'),
    
    # 法律/政策
    (['法律', '律师', '合同', '劳动法', '婚姻法', '政策', '社保', '公积金', 
      '税务', '发票'],
     '⚖️ 法律与政策'),
    
    # 心理/情绪
    (['焦虑', '抑郁', '情绪', '压力', '内耗', '心理咨询', '疗愈', '正念', 
      '幸福感', '心理学'],
     '🧘 心理与情绪'),
    
    # 社交/人脉
    (['社交', '人脉', '圈子', '饭局', '送礼', '情商', '聊天', '约会', 
      '相亲', '婚姻'],
     '🤝 社交与人脉'),
    
    # 写作/表达
    (['写作', '文案', '公众号', '知乎', '小红书', '表达', '演讲', '故事', 
      '修辞', '文采'],
     '✍️ 写作与表达'),
    
    # 英语/外语
    (['英语', '雅思', '托福', '口语', '听力', '背单词', '翻译', '外语', 
      '日语', '韩语'],
     '🌍 英语与外语'),
    
    # 历史/文化
    (['历史', '明朝', '清朝', '唐朝', '宋朝', '三国', '史记', '文化', 
      '传统', '国学'],
     '📜 历史与文化'),
    
    # 哲学/宗教
    (['哲学', '苏格拉底', '柏拉图', '亚里士多德', '尼采', '佛学', '道德经', 
      '易经', '星座', '命理'],
     '🤔 哲学与宗教'),
    
    # 科学/科普
    (['科学', '物理', '化学', '生物', '宇宙', '量子', '相对论', '进化论', 
      '科普', 'nasa'],
     '🔬 科学与科普'),
    
    # 时事/新闻
    (['新闻', '热点', '热搜', '时事', '政治', '经济', '社会', '国际', 
      '疫情', '战争'],
     '📰 时事与新闻'),
    
    # 搞笑/幽默
    (['搞笑', '段子', '笑话', '沙雕', 'meme', '吐槽', '奇葩', '神回复'],
     '😂 搞笑与幽默'),
]

def classify_extended(title, desc):
    """扩展分类"""
    text = (title + " " + (desc or "")).lower()
    
    for keywords, category in EXTENDED_RULES:
        for keyword in keywords:
            if keyword.lower() in text:
                return category
    
    return '📄 其他'  # 最后 fallback

def reclassify_others():
    """重新分类"其他文章"""
    conn = sqlite3.connect(CUBOX_DB)
    cursor = conn.cursor()
    
    # 获取所有未被分类的文章（通过检查现有规则无法匹配的）
    cursor.execute("""
        SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE 
        FROM ZBOOKMARK 
        ORDER BY ZCREATEDATE DESC
    """)
    
    articles = cursor.fetchall()
    conn.close()
    
    # 重新分类统计
    new_stats = {}
    reclassified = 0
    
    print(f"开始重新分类 {len(articles)} 篇文章...")
    print("="*60)
    
    for title, url, desc, createdate in articles:
        if not title:
            continue
            
        # 使用扩展规则分类
        category = classify_extended(title, desc or "")
        
        # 统计
        new_stats[category] = new_stats.get(category, 0) + 1
        
        if category != '📄 其他':
            reclassified += 1
    
    print(f"\n✅ 重新分类完成！")
    print(f"   已分类: {reclassified} 篇")
    print(f"   仍属其他: {new_stats.get('📄 其他', 0)} 篇")
    print("\n新分类统计:")
    print("="*60)
    for cat, count in sorted(new_stats.items(), key=lambda x: -x[1]):
        if count > 10:  # 只显示超过10篇的分类
            print(f"  {cat}: {count} 篇")
    
    return new_stats

if __name__ == "__main__":
    reclassify_others()
