#!/usr/bin/env python3
"""
AI Memory 初始化与集成
将自我优化记忆系统集成到现有工作流
"""

from ai_self_optimizing_memory import AISelfOptimizingMemory
from conversation_memory import get_memory as get_conversation_memory

def init_ai_memory():
    """初始化 AI 记忆系统"""
    print("🧠 正在初始化 AI 自我优化记忆系统...")
    
    # 创建记忆系统实例
    ai_memory = AISelfOptimizingMemory()
    
    # 学习用户的基本偏好（从已有对话中推断）
    # 从 conversation_memory 迁移历史数据
    conv_memory = get_conversation_memory()
    
    if conv_memory.sessions:
        print(f"📊 发现 {len(conv_memory.sessions)} 个历史会话，正在分析...")
        
        # 分析历史会话，学习用户偏好
        for session in conv_memory.sessions:
            # 学习输出格式偏好
            for turn in session.turns:
                if isinstance(turn, dict):
                    user_msg = turn.get('user_message', '')
                    category = turn.get('category', 'general')
                else:
                    user_msg = turn.user_message
                    category = turn.category
                
                # 推断偏好
                if '报告' in user_msg or '总结' in user_msg:
                    ai_memory.learn_preference('output_format', 'style', 'structured_report')
                
                if '详细' in user_msg or '深入' in user_msg:
                    ai_memory.learn_preference('output_format', 'detail_level', 'high')
                
                if '代码' in user_msg or '脚本' in user_msg:
                    ai_memory.learn_preference('technical', 'include_code', True)
                
                if '快速' in user_msg or '简单' in user_msg:
                    ai_memory.learn_preference('communication', 'pace', 'fast')
        
        print("✅ 用户偏好学习完成")
    
    # 记录系统初始化决策
    ai_memory.record_decision(
        context="AI记忆系统初始化",
        decision="启用自我优化记忆系统，整合对话历史和用户偏好学习",
        reasoning="提升AI助手的服务质量，实现跨会话连续性和个性化",
        alternatives=["继续使用简单对话记忆", "不启用用户偏好学习"]
    )
    
    # 生成初始报告
    report = ai_memory.generate_memory_report()
    
    print("\n" + "="*50)
    print("🎯 AI 记忆系统初始化完成")
    print("="*50)
    print("\n核心能力:")
    print("  ✅ 长期记忆持久化 (跨会话)")
    print("  ✅ 用户偏好学习 (自动适应)")
    print("  ✅ 重要决策记录 (追踪关键选择)")
    print("  ✅ 上下文连续性感知 (无缝衔接)")
    print("  ✅ 自我改进反馈循环 (持续优化)")
    print("\n数据存储:")
    print(f"  📁 {ai_memory.memory_dir}")
    print("\n查看报告:")
    print("  python3 ai_self_optimizing_memory.py report")
    
    return ai_memory

def integrate_with_existing_tools():
    """与现有工具集成"""
    print("\n🔗 正在与现有工具集成...")
    
    ai_memory = AISelfOptimizingMemory()
    
    # 1. 记录 CuboxSync 决策
    ai_memory.record_decision(
        context="Cubox到Obsidian同步系统",
        decision="每天晚上21:00自动同步，精确分类到17个主题，无其他类别",
        reasoning="确保知识库自动更新，减少手动操作，保持结构清晰",
        alternatives=["手动同步", "每小时同步", "保留其他类别"]
    )
    ai_memory.learn_preference('automation', 'knowledge_sync', 'scheduled_daily')
    
    # 2. 记录 ClawNotes 能力
    ai_memory.record_decision(
        context="Apple备忘录自动化",
        decision="创建完整的备忘录CRUD能力，支持待办清单和每日日志",
        reasoning="提升日常记录效率，实现笔记自动化",
        alternatives=["仅支持读取", "使用第三方工具"]
    )
    ai_memory.learn_preference('productivity', 'note_taking', 'automated')
    
    # 3. 记录权限配置决策
    ai_memory.record_decision(
        context="系统权限配置",
        decision="授予AI最高设备权限（sudo/root、摄像头、屏幕录制、远程接入）",
        reasoning="实现全面的设备自动化能力，支持复杂任务执行",
        alternatives=["最小权限原则", "按需申请权限"]
    )
    ai_memory.learn_preference('security', 'permission_model', 'full_trust')
    
    ai_memory.save_all()
    print("✅ 历史决策和重要配置已记录到记忆系统")

if __name__ == '__main__':
    # 初始化
    memory = init_ai_memory()
    
    # 集成
    integrate_with_existing_tools()
    
    print("\n🎉 AI 自我优化记忆系统已就绪！")
    print("\n使用方式:")
    print("  查看记忆报告: python3 ai_self_optimizing_memory.py report")
    print("  查看用户偏好: python3 ai_self_optimizing_memory.py prefs")
    print("  生成自我反思: python3 ai_self_optimizing_memory.py reflect")
