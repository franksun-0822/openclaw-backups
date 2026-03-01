"""
Workflow Engine - SOP化工作流引擎
严格6步工作流 + 检查点验证 + Fallback策略
设计：招财 🐾
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import time
import json
from datetime import datetime


class StepStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    FALLBACK = "fallback"


@dataclass
class CheckpointResult:
    """检查点结果"""
    status: StepStatus
    failed_rules: List[str] = field(default_factory=list)
    fallback_action: Optional[str] = None
    execution_time_ms: int = 0
    details: Dict = field(default_factory=dict)


@dataclass
class StepTrace:
    """步骤执行轨迹"""
    step_name: str
    step_number: int
    status: StepStatus
    execution_time_ms: int
    input_data: Dict
    output_data: Dict
    checkpoint_result: CheckpointResult
    fallback_triggered: bool = False
    error_message: Optional[str] = None


@dataclass
class WorkflowResult:
    """工作流执行结果"""
    success: bool
    final_output: Any
    trace: List[StepTrace]
    total_time_ms: int
    fallback_count: int
    metrics: Dict


class WorkflowEngine:
    """工作流引擎"""
    
    # 标准6步工作流定义
    STANDARD_WORKFLOW = {
        "1_analyze": {
            "name": "意图分析",
            "action": "intent_recognition",
            "timeout_ms": 50,
            "checks": [
                {"rule": "confidence > 0.7", "weight": 0.5},
                {"rule": "entities_extracted", "weight": 0.3},
                {"rule": "intent_type_valid", "weight": 0.2}
            ],
            "fallback": "ask_clarification"
        },
        "2_retrieve": {
            "name": "上下文检索",
            "action": "context_retrieval",
            "timeout_ms": 200,
            "checks": [
                {"rule": "top5_retrieved", "weight": 0.4},
                {"rule": "retrieval_time < 200ms", "weight": 0.3},
                {"rule": "gaps_identified", "weight": 0.3}
            ],
            "fallback": "broaden_search"
        },
        "3_select": {
            "name": "模式选择",
            "action": "pattern_selection",
            "timeout_ms": 20,
            "checks": [
                {"rule": "mode_matched", "weight": 0.5},
                {"rule": "template_loaded", "weight": 0.5}
            ],
            "fallback": "use_default_mode"
        },
        "4_generate": {
            "name": "内容生成",
            "action": "response_generation",
            "timeout_ms": 3000,
            "checks": [
                {"rule": "quality_score > 0.6", "weight": 0.4},
                {"rule": "sources_cited", "weight": 0.3},
                {"rule": "format_compliant", "weight": 0.3}
            ],
            "fallback": "simplify_output"
        },
        "5_validate": {
            "name": "质量验证",
            "action": "quality_check",
            "timeout_ms": 100,
            "checks": [
                {"rule": "format_compliant", "weight": 0.3},
                {"rule": "constraints_met", "weight": 0.4},
                {"rule": "safety_check_passed", "weight": 0.3}
            ],
            "fallback": "regenerate_with_constraints"
        },
        "6_deliver": {
            "name": "输出交付",
            "action": "output_formatting",
            "timeout_ms": 50,
            "checks": [
                {"rule": "latency < 5000ms", "weight": 0.5},
                {"rule": "metrics_logged", "weight": 0.5}
            ],
            "fallback": "deliver_raw_output"
        }
    }
    
    def __init__(self):
        self.step_handlers: Dict[str, Callable] = {}
        self.fallback_handlers: Dict[str, Callable] = {}
        self.metrics: List[Dict] = []
    
    def register_step_handler(self, step_name: str, handler: Callable):
        """注册步骤处理器"""
        self.step_handlers[step_name] = handler
    
    def register_fallback_handler(self, fallback_name: str, handler: Callable):
        """注册Fallback处理器"""
        self.fallback_handlers[fallback_name] = handler
    
    def execute(self, query: str, context: Dict = None, 
                strict_mode: bool = True) -> WorkflowResult:
        """
        执行工作流
        
        Args:
            query: 用户查询
            context: 上下文信息
            strict_mode: 是否启用严格检查
            
        Returns:
            WorkflowResult: 执行结果
        """
        start_time = time.time()
        trace = []
        current_data = {
            "query": query,
            "context": context or {},
            "intermediate_results": {}
        }
        fallback_count = 0
        
        for step_key, step_config in self.STANDARD_WORKFLOW.items():
            step_start = time.time()
            step_number = int(step_key.split("_")[0])
            
            # 执行步骤
            try:
                step_result = self._execute_step(
                    step_key, 
                    step_config, 
                    current_data,
                    strict_mode
                )
                
                execution_time_ms = int((time.time() - step_start) * 1000)
                
                # 更新当前数据
                if step_result.status == StepStatus.PASSED:
                    current_data["intermediate_results"][step_key] = step_result.output_data
                
                # 记录轨迹
                trace.append(StepTrace(
                    step_name=step_config["name"],
                    step_number=step_number,
                    status=step_result.status,
                    execution_time_ms=execution_time_ms,
                    input_data=step_result.input_data,
                    output_data=step_result.output_data,
                    checkpoint_result=step_result.checkpoint_result,
                    fallback_triggered=step_result.status == StepStatus.FALLBACK
                ))
                
                if step_result.status == StepStatus.FALLBACK:
                    fallback_count += 1
                
            except Exception as e:
                execution_time_ms = int((time.time() - step_start) * 1000)
                trace.append(StepTrace(
                    step_name=step_config["name"],
                    step_number=step_number,
                    status=StepStatus.FAILED,
                    execution_time_ms=execution_time_ms,
                    input_data=current_data,
                    output_data={},
                    checkpoint_result=CheckpointResult(
                        status=StepStatus.FAILED,
                        error_message=str(e)
                    ),
                    error_message=str(e)
                ))
                
                # 错误时尝试fallback
                fallback_result = self._execute_fallback(
                    step_config.get("fallback"), 
                    current_data
                )
                if fallback_result:
                    current_data["intermediate_results"][step_key] = fallback_result
                    fallback_count += 1
        
        total_time_ms = int((time.time() - start_time) * 1000)
        
        # 收集指标
        metrics = self._collect_metrics(trace, total_time_ms, fallback_count)
        
        return WorkflowResult(
            success=all(t.status in [StepStatus.PASSED, StepStatus.FALLBACK] 
                       for t in trace),
            final_output=current_data.get("intermediate_results", {}).get("6_deliver", {}),
            trace=trace,
            total_time_ms=total_time_ms,
            fallback_count=fallback_count,
            metrics=metrics
        )
    
    def _execute_step(self, step_key: str, step_config: Dict, 
                      current_data: Dict, strict_mode: bool) -> 'StepExecutionResult':
        """执行单个步骤"""
        from dataclasses import dataclass
        
        @dataclass
        class StepExecutionResult:
            status: StepStatus
            input_data: Dict
            output_data: Dict
            checkpoint_result: CheckpointResult
        
        action = step_config["action"]
        handler = self.step_handlers.get(action)
        
        if not handler:
            raise ValueError(f"No handler registered for action: {action}")
        
        # 执行主逻辑
        output = handler(current_data)
        
        # 检查点验证
        checkpoint_result = self._run_checkpoints(
            output, 
            step_config.get("checks", []),
            step_config.get("fallback") if strict_mode else None
        )
        
        if checkpoint_result.status == StepStatus.FAILED and strict_mode:
            # 执行fallback
            fallback_output = self._execute_fallback(
                step_config.get("fallback"),
                current_data
            )
            
            return StepExecutionResult(
                status=StepStatus.FALLBACK,
                input_data=current_data,
                output_data=fallback_output or {},
                checkpoint_result=checkpoint_result
            )
        
        return StepExecutionResult(
            status=StepStatus.PASSED,
            input_data=current_data,
            output_data=output,
            checkpoint_result=checkpoint_result
        )
    
    def _run_checkpoints(self, data: Dict, checks: List[Dict], 
                         fallback_action: Optional[str]) -> CheckpointResult:
        """运行检查点"""
        failed_rules = []
        start_time = time.time()
        
        for check in checks:
            rule = check.get("rule", "")
            if not self._evaluate_rule(data, rule):
                failed_rules.append(rule)
        
        execution_time_ms = int((time.time() - start_time) * 1000)
        
        if failed_rules:
            return CheckpointResult(
                status=StepStatus.FAILED,
                failed_rules=failed_rules,
                fallback_action=fallback_action,
                execution_time_ms=execution_time_ms
            )
        
        return CheckpointResult(
            status=StepStatus.PASSED,
            execution_time_ms=execution_time_ms
        )
    
    def _evaluate_rule(self, data: Dict, rule: str) -> bool:
        """评估规则"""
        # 简化的规则评估，实际可扩展为完整的规则引擎
        
        if "confidence >" in rule:
            threshold = float(rule.split(">")[1].strip())
            return data.get("confidence", 0) > threshold
        
        if "quality_score >" in rule:
            threshold = float(rule.split(">")[1].strip())
            return data.get("quality_score", 0) > threshold
        
        if "entities_extracted" in rule:
            return len(data.get("entities", [])) > 0
        
        if "top5_retrieved" in rule:
            return len(data.get("memories", [])) >= 5
        
        if "latency <" in rule:
            threshold = float(rule.split("<")[1].strip().replace("ms", ""))
            return data.get("latency_ms", 0) < threshold
        
        # 默认通过
        return True
    
    def _execute_fallback(self, fallback_name: Optional[str], 
                          data: Dict) -> Optional[Dict]:
        """执行Fallback策略"""
        if not fallback_name:
            return None
        
        handler = self.fallback_handlers.get(fallback_name)
        if handler:
            return handler(data)
        
        # 默认fallback行为
        fallbacks = {
            "ask_clarification": {"action": "ask_user", "message": "请详细说明您的需求"},
            "broaden_search": {"action": "search", "scope": "broad"},
            "use_default_mode": {"mode": "default", "template": "general"},
            "simplify_output": {"simplified": True, "max_length": 500},
            "regenerate_with_constraints": {"regenerate": True, "strict": True},
            "deliver_raw_output": {"formatted": False}
        }
        
        return fallbacks.get(fallback_name, {})
    
    def _collect_metrics(self, trace: List[StepTrace], 
                        total_time_ms: int, fallback_count: int) -> Dict:
        """收集性能指标"""
        metrics = {
            "total_time_ms": total_time_ms,
            "fallback_count": fallback_count,
            "fallback_rate": fallback_count / len(trace) if trace else 0,
            "step_metrics": []
        }
        
        for t in trace:
            metrics["step_metrics"].append({
                "step": t.step_name,
                "time_ms": t.execution_time_ms,
                "status": t.status.value,
                "fallback": t.fallback_triggered
            })
        
        return metrics
    
    def format_trace(self, result: WorkflowResult) -> str:
        """格式化执行轨迹为可读字符串"""
        lines = ["## Workflow执行轨迹", ""]
        
        for t in result.trace:
            status_icon = {
                StepStatus.PASSED: "✅",
                StepStatus.FAILED: "❌",
                StepStatus.FALLBACK: "⚠️"
            }.get(t.status, "⏳")
            
            lines.append(f"{status_icon} **{t.step_number}. {t.step_name}** ({t.execution_time_ms}ms)")
            
            if t.checkpoint_result.failed_rules:
                lines.append(f"   检查失败: {', '.join(t.checkpoint_result.failed_rules)}")
            
            if t.fallback_triggered:
                lines.append(f"   → Fallback: {t.checkpoint_result.fallback_action}")
            
            lines.append("")
        
        lines.append(f"**总计**: {result.total_time_ms}ms | Fallback: {result.fallback_count}次")
        
        return "\n".join(lines)


# 使用示例
if __name__ == "__main__":
    engine = WorkflowEngine()
    
    # 注册处理器示例
    def mock_intent_recognition(data):
        return {
            "intent_type": "analysis",
            "confidence": 0.92,
            "entities": ["AI宠物", "市场"]
        }
    
    engine.register_step_handler("intent_recognition", mock_intent_recognition)
    
    # 执行工作流
    result = engine.execute("分析一下AI宠物市场")
    print(engine.format_trace(result))
