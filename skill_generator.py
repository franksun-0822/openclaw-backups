#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skill 自动生成器 - 基于框架思维

使用方法:
    python skill_generator.py --name "skill-name" --description "描述" --type analysis

支持类型:
    - analysis: 分析型 (swot, pest, 五力模型等)
    - process: 流程型 (工作流, checklist等)
    - writing: 写作型 (文章, 报告等)
    - code: 代码型 (脚本, 工具等)
"""

import argparse
import os
from datetime import datetime

SKILL_TEMPLATES = {
    "analysis": {
        "description": "分析框架Skill，帮助用户系统化分析问题",
        "workflows": """## 分析流程

### Step 1: 问题界定
- 明确分析目标
- 界定分析范围
- 确定关键问题

### Step 2: 信息收集
- 收集相关数据
- 整理背景信息
- 识别关键要素

### Step 3: 框架应用
- 选择合适的分析框架
- 系统化梳理信息
- 识别模式和关系

### Step 4: 结论输出
- 总结关键发现
- 提出建议方案
- 制定行动计划
""",
        "examples": """## 使用示例

### 示例1: SWOT分析
输入: "帮我分析一家新成立的AI创业公司"
输出:
- 优势: 技术领先、团队经验丰富
- 劣势: 资金有限、品牌知名度低
- 机会: AI市场快速增长、政策支持
- 威胁: 巨头竞争、技术迭代快

### 示例2: 五力分析
输入: "分析咖啡连锁行业的竞争格局"
输出:
- 供应商议价能力: 中等（咖啡豆供应商众多）
- 购买者议价能力: 低（消费者分散）
- 新进入者威胁: 高（门槛相对较低）
- 替代品威胁: 中等（茶饮、便利店咖啡）
- 同业竞争: 极高（星巴克、瑞幸等激烈竞争）
"""
    },
    
    "process": {
        "description": "流程型Skill，帮助用户标准化执行任务",
        "workflows": """## 标准流程

### Phase 1: 准备阶段
- [ ] 明确目标和范围
- [ ] 收集必要资源
- [ ] 制定时间表

### Phase 2: 执行阶段
- [ ] 按步骤执行
- [ ] 记录中间结果
- [ ] 及时调整偏差

### Phase 3: 检查阶段
- [ ] 验证输出质量
- [ ] 检查遗漏项
- [ ] 获取反馈

### Phase 4: 收尾阶段
- [ ] 归档文档
- [ ] 总结经验
- [ ] 更新流程
""",
        "examples": """## 使用示例

### 示例1: 周报生成
输入: "生成本周工作周报"
流程:
1. 收集本周完成的任务
2. 整理关键数据和成果
3. 识别遇到的问题和解决方案
4. 规划下周工作重点
5. 生成标准化周报格式

### 示例2: 会议准备
输入: "准备项目评审会议"
流程:
1. 确定会议目标和议程
2. 收集项目进展数据
3. 准备演示材料
4. 预判可能的问题和答案
5. 发送会议邀请和预习材料
"""
    },
    
    "writing": {
        "description": "写作型Skill，帮助用户结构化写作输出",
        "workflows": """## 写作流程

### Step 1: 选题与定位
- 明确写作目的
- 确定目标读者
- 选择核心观点

### Step 2: 大纲构建
- 设计文章结构
- 规划内容要点
- 安排逻辑顺序

### Step 3: 内容填充
- 撰写初稿
- 添加案例和数据
- 完善论证

### Step 4: 润色优化
- 精简表达
- 增强可读性
- 检查逻辑

### Step 5: 排版发布
- 格式优化
- 图文搭配
- 多渠道发布
""",
        "examples": """## 使用示例

### 示例1: 技术博客
输入: "写一篇关于微服务架构的博客"
结构:
1. 引言：微服务的兴起背景
2. 核心概念：什么是微服务
3. 架构设计：拆分原则和模式
4. 实践案例：真实项目经验
5. 优缺点分析：适用场景
6. 总结：关键要点回顾

### 示例2: 商业计划书
输入: "写一份SaaS产品的商业计划书"
结构:
1. 执行摘要
2. 市场分析（TAM/SAM/SOM）
3. 产品解决方案
4. 商业模式
5. 竞争分析
6. 营销策略
7. 团队介绍
8. 财务预测
9. 融资需求
"""
    },
    
    "code": {
        "description": "代码型Skill，帮助用户开发自动化工具",
        "workflows": """## 开发流程

### Phase 1: 需求分析
- 明确功能需求
- 确定输入输出
- 识别技术约束

### Phase 2: 架构设计
- 设计模块结构
- 定义接口规范
- 选择技术栈

### Phase 3: 编码实现
- 编写核心逻辑
- 实现错误处理
- 添加日志记录

### Phase 4: 测试验证
- 单元测试
- 集成测试
- 边界条件测试

### Phase 5: 部署交付
- 打包发布
- 编写文档
- 配置监控
""",
        "examples": """## 使用示例

### 示例1: 数据清洗脚本
输入: "写一个CSV数据清洗脚本"
功能:
- 读取CSV文件
- 处理缺失值
- 格式标准化
- 去重处理
- 输出清洗后数据

### 示例2: API客户端
输入: "封装一个REST API客户端"
功能:
- 认证管理
- 请求封装
- 错误重试
- 响应解析
- 日志记录
"""
    }
}

def generate_skill(name: str, description: str, skill_type: str, output_dir: str = "./skills"):
    """生成Skill目录结构"""
    
    template = SKILL_TEMPLATES.get(skill_type, SKILL_TEMPLATES["analysis"])
    
    # 创建目录
    skill_dir = os.path.join(output_dir, name)
    os.makedirs(skill_dir, exist_ok=True)
    os.makedirs(os.path.join(skill_dir, "references"), exist_ok=True)
    
    # 生成SKILL.md
    skill_md = f"""---
name: {name}
description: {description}
---

# {name.replace('-', ' ').title()}

## 简介
{template['description']}

## 适用场景
- 场景1: ...
- 场景2: ...
- 场景3: ...

{template['workflows']}

{template['examples']}

## 注意事项
1. ...
2. ...
3. ...

## 相关资源
- [references/workflows.md](references/workflows.md) - 详细工作流程
- [references/examples.md](references/examples.md) - 更多示例
"""
    
    with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as f:
        f.write(skill_md)
    
    # 生成references/workflows.md
    workflows_md = f"""# {name} - 详细工作流程

## 完整流程图
```
[待补充流程图]
```

## 每个步骤详解

### Step 1
- 输入: ...
- 处理: ...
- 输出: ...

### Step 2
- 输入: ...
- 处理: ...
- 输出: ...

## 常见问题和解决方案

### 问题1: ...
**解决方案**: ...

### 问题2: ...
**解决方案**: ...

## 进阶技巧
1. ...
2. ...
3. ...
"""
    
    with open(os.path.join(skill_dir, "references", "workflows.md"), "w", encoding="utf-8") as f:
        f.write(workflows_md)
    
    # 生成references/examples.md
    examples_md = f"""# {name} - 示例库

## 基础示例

### 示例1
**输入**: ...
**输出**: ...

### 示例2
**输入**: ...
**输出**: ...

## 进阶示例

### 复杂场景1
**背景**: ...
**输入**: ...
**处理过程**: ...
**输出**: ...

### 复杂场景2
**背景**: ...
**输入**: ...
**处理过程**: ...
**输出**: ...

## 反例（常见错误）

### 错误做法1
**问题**: ...
**后果**: ...
**正确做法**: ...
"""
    
    with open(os.path.join(skill_dir, "references", "examples.md"), "w", encoding="utf-8") as f:
        f.write(examples_md)
    
    print(f"✅ Skill '{name}' 已生成!")
    print(f"📁 目录: {skill_dir}")
    print(f"📄 文件:")
    print(f"   - SKILL.md")
    print(f"   - references/workflows.md")
    print(f"   - references/examples.md")
    print(f"\n📝 下一步:")
    print(f"   1. 编辑 SKILL.md 完善内容")
    print(f"   2. 补充 references/ 中的详细文档")
    print(f"   3. 如有需要，添加 scripts/ 脚本")
    print(f"   4. 使用 skill-creator 打包分发")

def main():
    parser = argparse.ArgumentParser(description="Skill 自动生成器")
    parser.add_argument("--name", required=True, help="Skill名称 (如: swot-analysis)")
    parser.add_argument("--description", required=True, help="Skill描述")
    parser.add_argument("--type", choices=["analysis", "process", "writing", "code"], 
                       default="analysis", help="Skill类型")
    parser.add_argument("--output", default="./skills", help="输出目录")
    
    args = parser.parse_args()
    
    generate_skill(args.name, args.description, args.type, args.output)

if __name__ == "__main__":
    main()
