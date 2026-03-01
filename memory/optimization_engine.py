# 招财优化执行引擎 v3.0
# 整合双层路由、思考链、并行检索

import json
import yaml
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

class OptimizationEngine:
    """优化执行引擎 - 性能无损"""
    
    def __init__(self, workspace_path: str = "/Users/sunhongliang/.openclaw/workspace"):
        self.workspace = Path(workspace_path)
        self.config_dir = self.workspace / "memory" / "config"
        
        # 加载配置
        self.router_config = self._load_yaml("dual-router.yaml")
        self.thinking_config = self._load_yaml("thinking-chain.yaml")
        self.retrieval_config = self._load_yaml("parallel-retrieval.yaml")
        
        # 快速通道缓存
        self.fast_patterns = self._compile_patterns()
        
    def _load_yaml(self, filename: str) -> dict:
        """加载YAML配置"""
        try:
            with open(self.config_dir / filename, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Config load error: {e}")
            return {}
    
    def _compile_patterns(self) -> Dict[str, Any]:
        """编译快速通道模式"""
        patterns = {}
        fast_channel = self.router_config.get('fast_channel', {})
        
        for pattern_name, pattern_config in fast_channel.get('patterns', {}).items():
            keywords = pattern_config.get('keywords', [])
            patterns[pattern_name] = {
                'keywords': set(keywords),
                'action': pattern_config.get('action'),
                'config': pattern_config
            }
        
        return patterns
    
    def fast_route(self, query: str) -> Optional[Dict]:
        """
        快速路由检测
        返回: 路由结果 or None（走慢速通道）
        """
        query_lower = query.lower().strip()
        
        # O(1)关键词匹配
        for pattern_name, pattern in self.fast_patterns.items():
            if any(kw in query_lower for kw in pattern['keywords']):
                return {
                    'channel': 'fast',
                    'pattern': pattern_name,
                    'action': pattern['action'],
                    'config': pattern['config']
                }
        
        return None
    
    def should_show_thinking(self, query: str, complexity: str = "auto") -> bool:
        """判断是否显示思考链"""
        if complexity == "simple":
            return False
            
        thinking_config = self.thinking_config.get('thinking_chain', {})
        
        # 简单查询跳过
        if thinking_config.get('performance', {}).get('skip_for_simple', True):
            if len(query) < 20 and not any(kw in query for kw in ['分析', '对比', '设计', '方案']):
                return False
        
        return thinking_config.get('enabled', True)
    
    def get_virtual_agents(self, query: str) -> List[Dict]:
        """根据查询确定虚拟Agent分工"""
        agents_config = self.thinking_config.get('virtual_agents', {})
        roles = agents_config.get('roles', [])
        
        selected = []
        query_lower = query.lower()
        
        for role in roles:
            triggers = role.get('triggers', [])
            if any(trigger in query_lower for trigger in triggers):
                selected.append(role)
            elif role.get('always'):
                selected.append(role)
        
        # 限制最大数量
        max_agents = agents_config.get('assignment', {}).get('multi', {}).get('max_agents', 3)
        return selected[:max_agents] if len(selected) > 1 else selected[:1]
    
    def parallel_retrieve(self, query: str) -> List[Dict]:
        """
        并行记忆检索（模拟）
        实际实现需要asyncio
        """
        retrieval_config = self.retrieval_config.get('parallel_retrieval', {})
        strategies = retrieval_config.get('strategies', [])
        
        results = []
        
        # 模拟并行检索（实际应使用asyncio.gather）
        for strategy in strategies:
            try:
                # 这里简化处理，实际应调用具体检索逻辑
                result = {
                    'strategy': strategy['id'],
                    'results': [],  # 实际检索结果
                    'latency_ms': strategy.get('timeout_ms', 200)
                }
                results.append(result)
            except Exception as e:
                print(f"Retrieval error for {strategy['id']}: {e}")
        
        return results
    
    def generate_thinking_chain(self, query: str, stage: str, status: str = "进行中...") -> str:
        """生成思考链片段"""
        thinking_config = self.thinking_config.get('thinking_chain', {})
        stages = thinking_config.get('stages', [])
        templates = thinking_config.get('templates', {})
        
        stage_info = next((s for s in stages if s['id'] == stage), None)
        if not stage_info:
            return ""
        
        timestamp = datetime.now().strftime("%M:%S")[1:]  # 简化为 M:SS 格式
        icon = stage_info.get('icon', '•')
        label = stage_info.get('label', stage)
        
        # 使用compact模板
        template = templates.get('compact', '{timestamp} {icon} {stage} {status}')
        
        return template.format(
            timestamp=timestamp,
            icon=icon,
            stage=label,
            status=status
        )
    
    def get_stats(self) -> Dict:
        """获取优化统计"""
        return {
            'fast_channel_patterns': len(self.fast_patterns),
            'thinking_stages': len(self.thinking_config.get('thinking_chain', {}).get('stages', [])),
            'retrieval_strategies': len(self.retrieval_config.get('parallel_retrieval', {}).get('strategies', [])),
            'status': 'active'
        }


# 快捷接口
def quick_route(query: str) -> Optional[Dict]:
    """快速路由检测"""
    engine = OptimizationEngine()
    return engine.fast_route(query)

def get_thinking_chain(query: str) -> str:
    """获取思考链显示"""
    engine = OptimizationEngine()
    
    if not engine.should_show_thinking(query):
        return ""
    
    agents = engine.get_virtual_agents(query)
    if len(agents) <= 1:
        return ""
    
    # 生成简化的思考链
    lines = []
    for i, agent in enumerate(agents):
        icon = agent.get('icon', '•')
        name = agent.get('name', 'Agent')
        lines.append(f"{i+1}. {icon} {name} 处理中...")
    
    return "\n".join(lines)

# 使用示例
if __name__ == "__main__":
    engine = OptimizationEngine()
    
    # 测试快速路由
    test_queries = [
        "继续",
        "总结一下",
        "分析一下AI宠物市场",
        "之前那个项目怎么样了"
    ]
    
    print("=== 快速路由测试 ===")
    for query in test_queries:
        result = engine.fast_route(query)
        if result:
            print(f"✓ '{query}' -> {result['action']} (快速通道)")
        else:
            print(f"○ '{query}' -> 慢速通道")
    
    print("\n=== 统计 ===")
    print(engine.get_stats())
