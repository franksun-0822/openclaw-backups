#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox AI结构化处理 + 飞书云文档同步系统
- 合并原分类和扩展分类
- AI结构化每篇文章
- 同步到飞书云文档
- 避免重复处理
"""

import sqlite3
import os
import re
import json
from datetime import datetime

# 配置
CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
VAULT_PATH = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox导入/🤖 智能分类"
PROCESSED_LOG = os.path.expanduser("~/.openclaw/workspace/cubox_processed.json")

# 完整分类规则（原25个 + 扩展20个 = 45个分类）
ALL_CATEGORIES = [
    # ===== AI技术类 =====
    (['openclaw', 'open claw', 'clawdbot', 'mcp', 'skill', 'gateway', 'telegram', 
      'ai agent', 'agent团队', '智能体', 'multi-agent', '飞书bot', 'aiops'], '⚡ OpenClaw'),
    
    (['coze', '扣子', 'seedance', '豆包', '字节', '即梦'], '🤖 扣子Coze'),
    
    (['ai大模型', 'llm', 'gpt', 'claude', 'kimi', '千问', 'qwen',
      'notebooklm', 'rag', 'chatdev', '上下文工程', 'openai'], '🤖 AI与大模型'),
    
    (['python', 'claude code', 'ai编程', 'trae', 'github', '代码', 
      '小程序', 'ui设计', 'ollama', 'api key', '编程'], '💻 编程开发'),
    
    # ===== 思维认知类 =====
    (['孙子兵法', '守势', '蓄势', '破势', '六势', '兵者', '诡道', '三十六计'], '📗 孙子兵法'),
    
    (['毛选', '矛盾论', '实践论', '论持久战', '持久战', '矛盾', 
      '战略思维', '全局观', '博弈智慧', '游击战'], '📕 毛选与战略'),
    
    (['鬼谷子', '谋略', '做局', '识局', '破局', '纵横', '捭阖', 
      '借势', '布局', '权术'], '🎭 谋略与权术'),
    
    (['系统思维', '结构化思维', '框架思维', '体系化', '结构生成'], '🌐 系统思维'),
    
    (['逻辑思维', '思考框架', '二阶思维', '奥卡姆剃刀', 
      '概率思维', '分析事物', '视角', '费马帕斯卡'], '🎯 逻辑思维'),
    
    (['底层逻辑', '本质', '第一性原理'], '🔍 底层逻辑'),
    
    (['认知', '认知觉醒', '自控力', '心理学', '性缘脑', '事缘脑', 
      '灰度决策', '金字塔', '内卷', '阶级', '六度', '深度思考', 
      '纳瓦尔', '思考致富', '富人的习惯'], '🧠 认知与心理'),
    
    (['沟通', '非暴力沟通', '好好说话', '话术', '拿捏', '求人办事', 
      '滋养你的人', '分寸感', '人际', '纳入决策'], '💬 人性与沟通'),
    
    # ===== 职场管理类 =====
    (['职场', '管理', '领导力', '向上管理', '团队', 'hr', '麦肯锡', 
      '述职', '授权', 'ceo', '人生规划', '人生重构', '老板', 
      '救火队长', '架构师', '复盘', '年终总结', '沐尘100'], '💼 职场与管理'),
    
    (['组织', 'hr', '人才', '招聘', '绩效'], '🏢 组织与HR'),
    
    (['流程', '华为流程', '美的流程', '流程铁三角', 
      '流程绩效', '流程优化', '闭环', 'sop'], '⚙️ 流程管理'),
    
    (['供应链', 'srm', '供应商', '华为供应链', '京东供应链', 
      '美的供应链', '采购'], '📦 供应链'),
    
    (['ppt', '汇报', '述职报告', '信息图', '演示'], '📊 汇报与演示'),
    
    # ===== 商业创业类 =====
    (['创业', '赚钱', '副业', '商业思维', '稻盛和夫', '干法', 
      '富人', '思考致富', '颠覆与重构', 'ipd', '资源池化', 
      '现金流', '杠杆', '第二曲线'], '🚀 创业与商业'),
    
    (['产品', '运营', '需求', '增长', '数据分析', '用户'], '📱 产品与运营'),
    
    (['股票', '基金', '投资', '理财', 'a股', '港股', '美股', 'etf', '指数', 
      '价值投资', '巴菲特', '段永平', '韭菜', '止盈', '止损', '仓位', '定投'], 
     '💰 投资理财'),
    
    # ===== 学习成长类 =====
    (['如何阅读', '学习方法', '高效学习', '读书', '阅读', 
      '像马一样思考', '学习sop'], '📖 学习与阅读'),
    
    (['《', '读后感', '本书', '第.*本', '读书偷智'], '📚 书籍推荐'),
    
    (['英语', '雅思', '托福', '口语', '听力', '背单词', '翻译', '外语', 
      '日语', '韩语'], '🌍 英语与外语'),
    
    (['写作', '文案', '公众号', '知乎', '小红书', '表达', '演讲', '故事', 
      '修辞', '文采'], '✍️ 写作与表达'),
    
    # ===== 工具技术类 =====
    (['obsidian', '笔记系统', '知识库'], '📝 Obsidian与笔记'),
    
    (['n8n', 'github项目', '工具', 'nas', 'home lab'], '🖥️ NAS与工具'),
    
    (['iphone', 'mac', 'apple', '华为', '小米', '手机', '电脑', '相机', 
      '数码', '科技', '发布会', '评测'], '📱 科技与数码'),
    
    # ===== 历史人文类 =====
    (['资治通鉴', '张良', '权力', '帝王术'], '📜 资治通鉴与历史'),
    
    (['历史', '明朝', '清朝', '唐朝', '宋朝', '三国', '史记', '文化', 
      '传统', '国学'], '📜 历史与文化'),
    
    (['哲学', '苏格拉底', '柏拉图', '亚里士多德', '尼采', '佛学', '道德经', 
      '易经', '星座', '命理'], '🤔 哲学与宗教'),
    
    # ===== 心理情绪类 =====
    (['焦虑', '抑郁', '情绪', '压力', '内耗', '心理咨询', '疗愈', '正念', 
      '幸福感', '心理学'], '🧘 心理与情绪'),
    
    (['社交', '人脉', '圈子', '饭局', '送礼', '情商', '聊天', '约会', 
      '相亲', '婚姻'], '🤝 社交与人脉'),
    
    # ===== 生活兴趣类 =====
    (['健身', '跑步', '瑜伽', '冥想', '睡眠', '饮食', '营养', '减肥', 
      '健康', '养生', '中医', '体检', '免疫力'], '💪 健康与运动'),
    
    (['买房', '房产', '房价', '装修', '家居', '宜家', '收纳', '风水', 
      '房贷', '租房', '户型', '楼盘'], '🏠 房产与家居'),
    
    (['育儿', '教育', '孩子', '亲子', '早教', '学区房', '高考', '考研', 
      '家庭教育', '母婴', '奶粉', '怀孕'], '👨‍👩‍👧‍👦 家庭与育儿'),
    
    (['美食', '菜谱', '烹饪', '烘焙', '咖啡', '茶', '餐厅', '食材', 
      '厨房', '料理', '米其林'], '🍳 美食与烹饪'),
    
    (['旅游', '旅行', '酒店', '机票', '签证', '攻略', '景点', '日本', 
      '欧洲', '东南亚', '自驾游'], '✈️ 旅游与地理'),
    
    (['汽车', '电动车', '特斯拉', '比亚迪', '新能源', '驾照', '保养', 
      '油耗', '车险', '二手车', '出行', '地铁'], '🚗 汽车与出行'),
    
    (['电影', '电视剧', '综艺', '明星', '八卦', '影评', '票房', 'netflix', 
      'hbo', '韩剧', '美剧'], '🎬 影视与娱乐'),
    
    (['音乐', '演唱会', '乐队', '钢琴', '吉他', '画画', '摄影', '展览', 
      '博物馆', '艺术'], '🎨 音乐与艺术'),
    
    # ===== 其他专业类 =====
    (['法律', '律师', '合同', '劳动法', '婚姻法', '政策', '社保', '公积金', 
      '税务', '发票'], '⚖️ 法律与政策'),
    
    (['科学', '物理', '化学', '生物', '宇宙', '量子', '相对论', '进化论', 
      '科普', 'nasa'], '🔬 科学与科普'),
    
    (['新闻', '热点', '热搜', '时事', '政治', '经济', '社会', '国际', 
      '疫情', '战争'], '📰 时事与新闻'),
    
    (['搞笑', '段子', '笑话', '沙雕', 'meme', '吐槽', '奇葩', '神回复'], '😂 搞笑与幽默'),
]

def classify_article(title, desc):
    """完整分类"""
    text = (title + " " + (desc or "")).lower()
    
    for keywords, category in ALL_CATEGORIES:
        for keyword in keywords:
            if keyword.lower() in text:
                return category
    
    return None  # 返回None而不是"其他"，表示需要AI进一步分类

def load_processed():
    """加载已处理的文章记录"""
    if os.path.exists(PROCESSED_LOG):
        with open(PROCESSED_LOG, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_processed(processed):
    """保存已处理的文章记录"""
    with open(PROCESSED_LOG, 'w', encoding='utf-8') as f:
        json.dump(processed, f, ensure_ascii=False, indent=2)

def get_all_articles():
    """获取所有文章"""
    conn = sqlite3.connect(CUBOX_DB)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE 
        FROM ZBOOKMARK 
        ORDER BY ZCREATEDATE DESC
    """)
    
    articles = cursor.fetchall()
    conn.close()
    
    return articles

def main():
    """主函数：分类统计"""
    articles = get_all_articles()
    processed = load_processed()
    
    print(f"📚 总文章数: {len(articles)}")
    print(f"📝 已处理: {len(processed)}")
    print(f"🔄 待处理: {len(articles) - len(processed)}")
    print("="*60)
    
    # 分类统计
    stats = {}
    need_ai_classify = 0
    
    for title, url, desc, createdate in articles:
        if not title:
            continue
            
        category = classify_article(title, desc or "")
        
        if category is None:
            need_ai_classify += 1
            category = '🤖 待AI分类'
        
        stats[category] = stats.get(category, 0) + 1
    
    print("\n分类统计（45个主题）:")
    print("="*60)
    for cat, count in sorted(stats.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count} 篇")
    
    print(f"\n需要AI进一步分类: {need_ai_classify} 篇")

if __name__ == "__main__":
    main()
