#!/usr/bin/env python3
"""
AI Self-Optimizing Memory System - AI自我优化记忆系统
基于 clawdbot 记忆理念的高级实现

核心能力:
1. 长期记忆持久化 (跨会话保持)
2. 用户偏好学习 (自动识别偏好并适应)
3. 重要决策记录 (关键选择节点追踪)
4. 上下文连续性感知 (无缝衔接对话)
5. 自我改进反馈循环 (从交互中学习优化)
"""

import json
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from collections import defaultdict
import re

@dataclass
class UserPreference:
    """用户偏好条目"""
    category: str  # 类别: output_format, communication_style, technical_level, etc.
    key: str       # 具体偏好项
    value: Any     # 偏好值
    confidence: float  # 置信度 (0-1)
    first_observed: str
    last_updated: str
    evidence_count: int  # 观察次数

@dataclass
class ImportantDecision:
    """重要决策记录"""
    timestamp: str
    context: str       # 决策背景
    decision: str      # 决策内容
    reasoning: str     # 决策理由
    alternatives: List[str]  # 备选方案
    outcome: Optional[str] = None  # 后续结果
    
@dataclass
class ContextWindow:
    """上下文窗口 - 保持对话连续性"""
    session_id: str
    start_time: str
    last_active: str
    summary: str       # 会话摘要
    key_points: List[str]  # 关键点
    unfinished_tasks: List[str]  # 未完成任务
    user_emotion: Optional[str] = None  # 用户情绪状态

class AISelfOptimizingMemory:
    """AI 自我优化记忆系统"""
    
    def __init__(self):
        self.memory_dir = Path.home() / ".openclaw" / "ai_memory"
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        
        # 数据文件
        self.preferences_file = self.memory_dir / "user_preferences.json"
        self.decisions_file = self.memory_dir / "important_decisions.json"
        self.context_file = self.memory_dir / "context_windows.json"
        self.interactions_file = self.memory_dir / "interaction_patterns.json"
        self.self_reflection_file = self.memory_dir / "self_reflection.json"
        
        # 加载数据
        self.preferences: Dict[str, UserPreference] = self._load_preferences()
        self.decisions: List[ImportantDecision] = self._load_decisions()
        self.contexts: Dict[str, ContextWindow] = self._load_contexts()
        self.patterns = self._load_patterns()
        
    # ==================== 数据持久化 ====================
    
    def _load_json(self, filepath: Path, default=None):
        """加载JSON文件"""
        if default is None:
            default = {}
        if filepath.exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        return default
    
    def _save_json(self, filepath: Path, data):
        """保存JSON文件"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def _load_preferences(self) -> Dict[str, UserPreference]:
        """加载用户偏好"""
        data = self._load_json(self.preferences_file, [])
        prefs = {}
        for item in data:
            key = f"{item['category']}:{item['key']}"
            prefs[key] = UserPreference(**item)
        return prefs
    
    def _load_decisions(self) -> List[ImportantDecision]:
        """加载决策记录"""
        data = self._load_json(self.decisions_file, [])
        return [ImportantDecision(**item) for item in data]
    
    def _load_contexts(self) -> Dict[str, ContextWindow]:
        """加载上下文窗口"""
        data = self._load_json(self.context_file, [])
        contexts = {}
        for item in data:
            contexts[item['session_id']] = ContextWindow(**item)
        return contexts
    
    def _load_patterns(self) -> Dict:
        """加载交互模式"""
        return self._load_json(self.interactions_file, {
            'command_frequency': defaultdict(int),
            'topic_interests': defaultdict(int),
            'response_time_preferences': {},
            'error_patterns': []
        })
    
    def save_all(self):
        """保存所有数据"""
        # 保存偏好
        prefs_data = [asdict(p) for p in self.preferences.values()]
        self._save_json(self.preferences_file, prefs_data)
        
        # 保存决策
        decisions_data = [asdict(d) for d in self.decisions]
        self._save_json(self.decisions_file, decisions_data)
        
        # 保存上下文
        contexts_data = [asdict(c) for c in self.contexts.values()]
        self._save_json(self.context_file, contexts_data)
        
        # 保存模式
        self._save_json(self.interactions_file, self.patterns)
    
    # ==================== 1. 用户偏好学习 ====================
    
    def learn_preference(self, category: str, key: str, value: Any, evidence: str = ""):
        """
        学习用户偏好
        
        Args:
            category: 偏好类别 (如: output_format, tech_stack, communication)
            key: 具体偏好项
            value: 偏好值
            evidence: 观察到的证据/上下文
        """
        pref_key = f"{category}:{key}"
        now = datetime.now().isoformat()
        
        if pref_key in self.preferences:
            # 更新现有偏好
            pref = self.preferences[pref_key]
            if pref.value == value:
                # 偏好一致，增加置信度
                pref.confidence = min(1.0, pref.confidence + 0.1)
                pref.evidence_count += 1
            else:
                # 偏好变化，降低旧偏好置信度，记录新偏好
                pref.confidence = max(0.0, pref.confidence - 0.2)
                if pref.confidence < 0.3:
                    # 旧偏好已不可靠，更新为新偏好
                    pref.value = value
                    pref.confidence = 0.5
            pref.last_updated = now
        else:
            # 创建新偏好
            self.preferences[pref_key] = UserPreference(
                category=category,
                key=key,
                value=value,
                confidence=0.5,  # 初始置信度
                first_observed=now,
                last_updated=now,
                evidence_count=1
            )
        
        self.save_all()
    
    def get_preference(self, category: str, key: str, default=None):
        """获取用户偏好"""
        pref_key = f"{category}:{key}"
        if pref_key in self.preferences:
            pref = self.preferences[pref_key]
            if pref.confidence > 0.5:  # 只返回高置信度偏好
                return pref.value
        return default
    
    def get_all_preferences(self, category: Optional[str] = None) -> Dict[str, Any]:
        """获取所有偏好（按类别筛选）"""
        result = {}
        for key, pref in self.preferences.items():
            if pref.confidence > 0.5:
                if category is None or pref.category == category:
                    result[pref.key] = pref.value
        return result
    
    def analyze_user_preferences(self) -> Dict[str, Any]:
        """分析用户偏好模式"""
        analysis = {
            'output_format': self.get_all_preferences('output_format'),
            'communication_style': self.get_all_preferences('communication'),
            'technical_level': self.get_all_preferences('technical'),
            'high_confidence_prefs': [],
            'recent_changes': []
        }
        
        # 高置信度偏好
        for key, pref in self.preferences.items():
            if pref.confidence > 0.8:
                analysis['high_confidence_prefs'].append({
                    'key': key,
                    'value': pref.value,
                    'confidence': pref.confidence,
                    'evidence_count': pref.evidence_count
                })
        
        # 最近变化
        one_week_ago = (datetime.now() - timedelta(days=7)).isoformat()
        for key, pref in self.preferences.items():
            if pref.last_updated > one_week_ago:
                analysis['recent_changes'].append({
                    'key': key,
                    'value': pref.value,
                    'updated': pref.last_updated
                })
        
        return analysis
    
    # ==================== 2. 重要决策记录 ====================
    
    def record_decision(self, context: str, decision: str, reasoning: str, 
                       alternatives: List[str] = None):
        """记录重要决策"""
        if alternatives is None:
            alternatives = []
        
        decision_record = ImportantDecision(
            timestamp=datetime.now().isoformat(),
            context=context,
            decision=decision,
            reasoning=reasoning,
            alternatives=alternatives,
            outcome=None
        )
        
        self.decisions.append(decision_record)
        
        # 只保留最近100个决策
        if len(self.decisions) > 100:
            self.decisions = self.decisions[-100:]
        
        self.save_all()
    
    def update_decision_outcome(self, decision_keyword: str, outcome: str):
        """更新决策结果（用于后续学习）"""
        for decision in reversed(self.decisions):
            if decision_keyword in decision.decision:
                decision.outcome = outcome
                self.save_all()
                return True
        return False
    
    def get_recent_decisions(self, count: int = 10) -> List[ImportantDecision]:
        """获取最近决策"""
        return self.decisions[-count:]
    
    # ==================== 3. 上下文连续性感知 ====================
    
    def create_context_window(self, session_id: str, summary: str = "") -> ContextWindow:
        """创建新的上下文窗口"""
        now = datetime.now().isoformat()
        context = ContextWindow(
            session_id=session_id,
            start_time=now,
            last_active=now,
            summary=summary,
            key_points=[],
            unfinished_tasks=[],
            user_emotion=None
        )
        self.contexts[session_id] = context
        self.save_all()
        return context
    
    def update_context(self, session_id: str, key_point: str = None, 
                      task: str = None, emotion: str = None):
        """更新上下文窗口"""
        if session_id not in self.contexts:
            self.create_context_window(session_id)
        
        context = self.contexts[session_id]
        context.last_active = datetime.now().isoformat()
        
        if key_point:
            context.key_points.append(key_point)
            # 只保留最近20个关键点
            context.key_points = context.key_points[-20:]
        
        if task:
            if task.startswith("完成:"):
                # 标记任务完成
                task_name = task[3:].strip()
                if task_name in context.unfinished_tasks:
                    context.unfinished_tasks.remove(task_name)
            else:
                context.unfinished_tasks.append(task)
        
        if emotion:
            context.user_emotion = emotion
        
        self.save_all()
    
    def get_context_summary(self, session_id: str) -> str:
        """获取上下文摘要"""
        if session_id not in self.contexts:
            return "无上下文记录"
        
        context = self.contexts[session_id]
        summary = f"""当前会话上下文:
- 开始时间: {context.start_time[:16]}
- 最后活跃: {context.last_active[:16]}
- 摘要: {context.summary or '无'}
- 关键点: {', '.join(context.key_points[-5:]) or '无'}
- 未完成任务: {', '.join(context.unfinished_tasks) or '无'}
"""
        return summary
    
    def get_recent_contexts(self, count: int = 3) -> List[ContextWindow]:
        """获取最近活跃的上下文"""
        sorted_contexts = sorted(
            self.contexts.values(),
            key=lambda x: x.last_active,
            reverse=True
        )
        return sorted_contexts[:count]
    
    # ==================== 4. 交互模式学习 ====================
    
    def record_interaction(self, command_type: str, response_time: float, 
                          success: bool, error_type: str = None):
        """记录交互模式"""
        self.patterns['command_frequency'][command_type] += 1
        
        if not success and error_type:
            self.patterns['error_patterns'].append({
                'timestamp': datetime.now().isoformat(),
                'command_type': command_type,
                'error_type': error_type
            })
            # 只保留最近50个错误
            self.patterns['error_patterns'] = self.patterns['error_patterns'][-50:]
        
        self.save_all()
    
    def get_common_commands(self, count: int = 10) -> List[tuple]:
        """获取常用命令"""
        sorted_commands = sorted(
            self.patterns['command_frequency'].items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_commands[:count]
    
    # ==================== 5. 自我反思与优化 ====================
    
    def self_reflection(self) -> Dict[str, Any]:
        """生成自我反思报告"""
        reflection = {
            'timestamp': datetime.now().isoformat(),
            'user_profile': {
                'known_preferences': len(self.preferences),
                'high_confidence_prefs': sum(1 for p in self.preferences.values() if p.confidence > 0.8),
                'total_decisions': len(self.decisions),
                'active_contexts': len(self.contexts)
            },
            'interaction_patterns': {
                'most_used_commands': self.get_common_commands(5),
                'recent_errors': self.patterns['error_patterns'][-10:]
            },
            'optimization_suggestions': []
        }
        
        # 生成优化建议
        # 建议1: 如果有高频命令，建议创建快捷方式
        common_cmds = self.get_common_commands(3)
        if common_cmds and common_cmds[0][1] > 10:
            reflection['optimization_suggestions'].append(
                f"检测到高频使用 '{common_cmds[0][0]}'，建议创建快捷命令"
            )
        
        # 建议2: 如果有未完成任务，提醒跟进
        for context in self.contexts.values():
            if context.unfinished_tasks:
                reflection['optimization_suggestions'].append(
                    f"会话 {context.session_id[:8]} 有未完成任务: {', '.join(context.unfinished_tasks[:3])}"
                )
                break
        
        # 建议3: 如果有重复错误，提醒改进
        if len(self.patterns['error_patterns']) > 5:
            reflection['optimization_suggestions'].append(
                f"检测到 {len(self.patterns['error_patterns'])} 个错误模式，建议回顾并改进"
            )
        
        # 保存反思
        reflections = self._load_json(self.self_reflection_file, [])
        reflections.append(reflection)
        self._save_json(self.self_reflection_file, reflections[-50:])  # 只保留最近50次
        
        return reflection
    
    def generate_memory_report(self) -> str:
        """生成记忆系统报告"""
        report = f"""# 🤖 AI 自我优化记忆系统报告

> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 📊 记忆概况

### 用户偏好
- 已学习偏好: {len(self.preferences)} 项
- 高置信度偏好: {sum(1 for p in self.preferences.values() if p.confidence > 0.8)} 项
- 最近更新: {len([p for p in self.preferences.values() if p.last_updated > (datetime.now() - timedelta(days=7)).isoformat()])} 项 (7天内)

### 重要决策
- 记录决策: {len(self.decisions)} 个
- 最近决策: {len(self.get_recent_decisions(5))} 个

### 会话上下文
- 活跃上下文: {len(self.contexts)} 个
- 未完成任务: {sum(len(c.unfinished_tasks) for c in self.contexts.values())} 个

### 交互模式
- 已记录命令类型: {len(self.patterns['command_frequency'])} 种
- 错误模式: {len(self.patterns['error_patterns'])} 个

---

## 🎯 用户偏好分析

### 高置信度偏好 (Top 10)
"""
        
        # 添加高置信度偏好
        high_confidence = [
            (k, p) for k, p in self.preferences.items() 
            if p.confidence > 0.7
        ]
        high_confidence.sort(key=lambda x: x[1].confidence, reverse=True)
        
        for i, (key, pref) in enumerate(high_confidence[:10], 1):
            report += f"{i}. **{pref.key}**: {pref.value} (置信度: {pref.confidence:.0%}, 证据: {pref.evidence_count}次)\n"
        
        report += f"""

### 常用命令 (Top 5)
"""
        
        # 添加常用命令
        for cmd, count in self.get_common_commands(5):
            report += f"- {cmd}: {count} 次\n"
        
        report += f"""

---

## 🧠 自我反思

"""
        
        # 生成并添加反思
        reflection = self.self_reflection()
        
        if reflection['optimization_suggestions']:
            report += "### 优化建议\n"
            for suggestion in reflection['optimization_suggestions']:
                report += f"- {suggestion}\n"
        else:
            report += "当前运行良好，暂无优化建议。\n"
        
        report += """

---

## 📈 使用建议

1. **查看详细偏好**: `python3 ai_memory_cli.py prefs`
2. **查看最近决策**: `python3 ai_memory_cli.py decisions`
3. **查看活跃上下文**: `python3 ai_memory_cli.py contexts`
4. **生成反思报告**: `python3 ai_memory_cli.py reflect`

---

*本报告由 AI 自我优化记忆系统自动生成*
"""
        
        return report


# CLI 接口
if __name__ == '__main__':
    import argparse
    
    memory = AISelfOptimizingMemory()
    parser = argparse.ArgumentParser(description='AI 自我优化记忆系统')
    subparsers = parser.add_subparsers(dest='command')
    
    # prefs 命令
    prefs_parser = subparsers.add_parser('prefs', help='查看用户偏好')
    prefs_parser.add_argument('--category', '-c', help='按类别筛选')
    
    # decisions 命令
    subparsers.add_parser('decisions', help='查看重要决策')
    
    # contexts 命令
    subparsers.add_parser('contexts', help='查看活跃上下文')
    
    # reflect 命令
    subparsers.add_parser('reflect', help='生成自我反思')
    
    # report 命令
    subparsers.add_parser('report', help='生成完整报告')
    
    args = parser.parse_args()
    
    if args.command == 'prefs':
        prefs = memory.get_all_preferences(args.category)
        print(f"用户偏好 ({args.category or '全部'}):")
        for k, v in prefs.items():
            print(f"  {k}: {v}")
    
    elif args.command == 'decisions':
        decisions = memory.get_recent_decisions(10)
        print("最近决策:")
        for d in decisions:
            print(f"  [{d.timestamp[:16]}] {d.decision[:50]}...")
    
    elif args.command == 'contexts':
        contexts = memory.get_recent_contexts(5)
        print("活跃上下文:")
        for c in contexts:
            print(f"  {c.session_id[:8]}: {c.summary or '无摘要'} ({len(c.unfinished_tasks)} 个未完成任务)")
    
    elif args.command == 'reflect':
        reflection = memory.self_reflection()
        print("自我反思:")
        print(json.dumps(reflection, indent=2, ensure_ascii=False))
    
    elif args.command == 'report':
        report = memory.generate_memory_report()
        print(report)
        
        # 保存报告
        report_file = memory.memory_dir / f"memory_report_{datetime.now().strftime('%Y%m%d')}.md"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n报告已保存: {report_file}")
    
    else:
        parser.print_help()
