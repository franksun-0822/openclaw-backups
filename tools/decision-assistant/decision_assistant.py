#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
决策助手 - Decision Assistant
基于决策矩阵的多维度决策分析工具
"""

import json
from datetime import datetime
from typing import List, Dict, Tuple

class DecisionAssistant:
    def __init__(self):
        self.options: List[str] = []
        self.criteria: List[Dict] = []  # {name: str, weight: float}
        self.scores: Dict[str, Dict[str, float]] = {}  # {option: {criterion: score}}
        
    def add_option(self, option: str):
        """添加决策选项"""
        self.options.append(option)
        self.scores[option] = {}
        print(f"✅ 已添加选项: {option}")
        
    def add_criterion(self, name: str, weight: float = 1.0):
        """添加评估标准及权重"""
        self.criteria.append({"name": name, "weight": weight})
        print(f"✅ 已添加标准: {name} (权重: {weight})")
        
    def input_scores(self):
        """交互式输入各选项在各标准下的得分"""
        print("\n📊 请输入各选项在各标准下的得分 (1-10):")
        print("-" * 50)
        
        for option in self.options:
            print(f"\n🔹 选项: {option}")
            for criterion in self.criteria:
                while True:
                    try:
                        score = float(input(f"  {criterion['name']} (1-10): "))
                        if 1 <= score <= 10:
                            self.scores[option][criterion['name']] = score
                            break
                        else:
                            print("  ⚠️  请输入1-10之间的数字")
                    except ValueError:
                        print("  ⚠️  请输入有效数字")
                        
    def calculate_weighted_scores(self) -> Dict[str, float]:
        """计算加权得分"""
        weighted_scores = {}
        
        for option in self.options:
            total_score = 0
            total_weight = 0
            
            for criterion in self.criteria:
                score = self.scores[option].get(criterion['name'], 0)
                weight = criterion['weight']
                total_score += score * weight
                total_weight += weight
                
            weighted_scores[option] = total_score / total_weight if total_weight > 0 else 0
            
        return weighted_scores
        
    def generate_decision_matrix(self) -> str:
        """生成决策矩阵表格"""
        lines = []
        lines.append("\n" + "=" * 80)
        lines.append("📊 决策矩阵分析报告")
        lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 80)
        
        # 表头
        header = "| 选项".ljust(20)
        for criterion in self.criteria:
            header += f"| {criterion['name']}({criterion['weight']})".ljust(15)
        header += "| 加权得分 |"
        lines.append(header)
        lines.append("-" * len(header))
        
        # 计算加权得分
        weighted_scores = self.calculate_weighted_scores()
        
        # 数据行
        for option in self.options:
            row = f"| {option}".ljust(20)
            for criterion in self.criteria:
                score = self.scores[option].get(criterion['name'], 0)
                row += f"| {score:.1f}".ljust(15)
            row += f"| {weighted_scores[option]:.2f}    |"
            lines.append(row)
            
        lines.append("=" * 80)
        
        # 推荐结果
        best_option = max(weighted_scores, key=weighted_scores.get)
        lines.append(f"\n🎯 推荐决策: {best_option}")
        lines.append(f"   加权得分: {weighted_scores[best_option]:.2f}")
        lines.append(f"\n📈 各选项排名:")
        
        sorted_options = sorted(weighted_scores.items(), key=lambda x: x[1], reverse=True)
        for i, (option, score) in enumerate(sorted_options, 1):
            lines.append(f"   {i}. {option}: {score:.2f}")
            
        return "\n".join(lines)
        
    def save_report(self, filename: str = None):
        """保存决策报告"""
        if filename is None:
            filename = f"decision_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
        report = self.generate_decision_matrix()
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
            
        print(f"\n💾 报告已保存: {filename}")
        return filename
        
    def quick_decision(self, options: List[str], criteria: List[Tuple[str, float]]):
        """快速决策模式 - 非交互式"""
        self.options = options
        self.criteria = [{"name": c[0], "weight": c[1]} for c in criteria]
        
        # 使用默认中等分数 (5分)
        for option in options:
            self.scores[option] = {c[0]: 5.0 for c in criteria}
            
        return self.generate_decision_matrix()


def main():
    """主程序 - 交互式决策助手"""
    print("=" * 60)
    print("🎯 决策助手 - Decision Assistant")
    print("基于多维度加权决策矩阵分析")
    print("=" * 60)
    
    assistant = DecisionAssistant()
    
    # 输入选项
    print("\n📝 请输入决策选项 (输入空行结束):")
    while True:
        option = input(f"选项{len(assistant.options)+1}: ").strip()
        if not option:
            break
        assistant.add_option(option)
        
    if len(assistant.options) < 2:
        print("⚠️ 请至少输入2个选项")
        return
        
    # 输入评估标准
    print("\n📋 请输入评估标准及权重 (输入空行结束)")
    print("格式: 标准名称 权重(如: 成本 0.3)")
    while True:
        criterion_input = input(f"标准{len(assistant.criteria)+1}: ").strip()
        if not criterion_input:
            break
            
        parts = criterion_input.split()
        name = parts[0]
        weight = float(parts[1]) if len(parts) > 1 else 1.0
        assistant.add_criterion(name, weight)
        
    if len(assistant.criteria) == 0:
        print("⚠️ 请至少输入1个评估标准")
        return
        
    # 输入得分
    assistant.input_scores()
    
    # 生成报告
    report = assistant.generate_decision_matrix()
    print(report)
    
    # 保存报告
    save = input("\n💾 是否保存报告? (y/n): ").strip().lower()
    if save == 'y':
        filename = assistant.save_report()
        
    print("\n✅ 决策分析完成!")


# 常用决策模型预设
DECISION_TEMPLATES = {
    "职业选择": {
        "criteria": [("薪资", 0.25), ("发展空间", 0.25), ("工作强度", 0.2), ("兴趣匹配", 0.2), ("稳定性", 0.1)]
    },
    "投资选择": {
        "criteria": [("收益率", 0.3), ("风险", 0.3), ("流动性", 0.2), ("门槛", 0.1), ("时间成本", 0.1)]
    },
    "产品选型": {
        "criteria": [("功能", 0.3), ("价格", 0.25), ("易用性", 0.2), ("售后", 0.15), ("口碑", 0.1)]
    }
}

if __name__ == "__main__":
    main()
