# ollama_integration.py
"""
Ollama本地大模型集成模块
提供与本地部署的DeepSeek/Qwen等模型的交互接口
"""

import requests
import json
from typing import List, Dict, Optional, Generator
from dataclasses import dataclass

@dataclass
class ChatMessage:
    """聊天消息"""
    role: str  # 'system', 'user', 'assistant'
    content: str

class PetAIAssistant:
    """宠物AI助手 - 基于本地Ollama部署"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "pet-health"):
        self.base_url = base_url
        self.model = model
        self.api_generate = f"{base_url}/api/generate"
        self.api_chat = f"{base_url}/api/chat"
        self.api_tags = f"{base_url}/api/tags"
        
        # 检查连接
        self._check_connection()
    
    def _check_connection(self):
        """检查Ollama服务连接"""
        try:
            response = requests.get(self.api_tags, timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                print(f"✅ 已连接到Ollama，可用模型: {len(models)}个")
                for m in models:
                    print(f"   - {m.get('name', 'unknown')}")
            else:
                print(f"⚠️  Ollama连接异常: {response.status_code}")
        except requests.exceptions.ConnectionError:
            print("❌ 无法连接到Ollama服务，请确保: ollama serve 已启动")
            print("   或运行: ollama serve &")
        except Exception as e:
            print(f"⚠️  连接检查出错: {e}")
    
    def analyze_health(self, pet_data: Dict) -> str:
        """
        分析宠物健康状况
        
        Args:
            pet_data: 包含宠物信息的字典
                {
                    'name': '宠物名字',
                    'breed': '品种',
                    'age': 年龄,
                    'weight': 体重,
                    'daily_activity': 日均活动量,
                    'sleep_hours': 睡眠时长,
                    'eating_status': '进食情况',
                    'abnormal_behaviors': '异常行为'
                }
        
        Returns:
            AI生成的健康分析报告
        """
        prompt = f"""请分析以下宠物的健康状况：

宠物信息：
- 名字：{pet_data.get('name', '未知')}
- 品种：{pet_data.get('breed', '未知')}
- 年龄：{pet_data.get('age', '未知')}岁
- 体重：{pet_data.get('weight', '未知')}kg

监测数据：
- 日均活动量：{pet_data.get('daily_activity', 0)}步
- 睡眠时长：{pet_data.get('sleep_hours', 0)}小时
- 进食情况：{pet_data.get('eating_status', '正常')}
- 异常行为：{pet_data.get('abnormal_behaviors', '无')}

请提供：
1. 整体健康状况评估（优秀/良好/一般/需关注）
2. 潜在风险提示
3. 具体养护建议（饮食、运动、作息）
4. 是否需要就医检查
"""
        return self._generate(prompt)
    
    def analyze_behavior(self, behavior_description: str, pet_type: str = "狗") -> str:
        """
        分析宠物行为
        
        Args:
            behavior_description: 行为描述
            pet_type: 宠物类型（狗/猫）
        
        Returns:
            行为分析和建议
        """
        prompt = f"""请分析这只{pet_type}的行为：

行为描述：{behavior_description}

请分析：
1. 这种行为代表什么情绪？
2. 可能的原因是什么？
3. 主人应该如何回应？
4. 是否需要关注或训练？
"""
        return self._generate(prompt, model="pet-behavior")
    
    def generate_care_plan(self, pet_profile: Dict, days: int = 7) -> Dict:
        """
        生成个性化养护计划
        
        Args:
            pet_profile: 宠物档案
            days: 计划天数
        
        Returns:
            结构化养护计划
        """
        prompt = f"""请为以下宠物生成{days}天养护计划（JSON格式）：

宠物档案：
{json.dumps(pet_profile, ensure_ascii=False, indent=2)}

要求输出JSON格式：
{{
    "daily_routine": ["每日活动安排"],
    "diet_plan": {{"饮食建议": "..."}},
    "exercise_plan": {{"运动计划": "..."}},
    "health_monitoring": ["监测要点"],
    "weekend_special": "周末特别活动"
}}
"""
        response = self._generate(prompt)
        
        try:
            # 尝试解析JSON
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "raw_response": response,
                "parsed": False
            }
    
    def chat(self, messages: List[ChatMessage], stream: bool = False) -> str:
        """
        多轮对话
        
        Args:
            messages: 消息列表
            stream: 是否流式输出
        
        Returns:
            AI回复
        """
        payload = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": stream
        }
        
        try:
            response = requests.post(self.api_chat, json=payload, timeout=60)
            response.raise_for_status()
            
            if stream:
                # 流式输出处理
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        data = json.loads(line)
                        if 'message' in data:
                            full_response += data['message'].get('content', '')
                return full_response
            else:
                return response.json()['message']['content']
                
        except requests.exceptions.RequestException as e:
            return f"请求出错: {e}"
    
    def _generate(self, prompt: str, model: Optional[str] = None) -> str:
        """
        调用Ollama生成文本
        
        Args:
            prompt: 提示词
            model: 模型名称（默认使用self.model）
        
        Returns:
            生成的文本
        """
        payload = {
            "model": model or self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "top_k": 40
            }
        }
        
        try:
            response = requests.post(self.api_generate, json=payload, timeout=60)
            response.raise_for_status()
            return response.json()['response']
            
        except requests.exceptions.ConnectionError:
            return "❌ 无法连接到Ollama服务，请确保服务已启动 (ollama serve)"
        except requests.exceptions.Timeout:
            return "⏱️ 请求超时，请检查模型是否已下载或网络状态"
        except requests.exceptions.RequestException as e:
            return f"❌ 请求出错: {e}"
    
    def list_models(self) -> List[str]:
        """列出所有可用模型"""
        try:
            response = requests.get(self.api_tags, timeout=5)
            response.raise_for_status()
            models = response.json().get('models', [])
            return [m.get('name', 'unknown') for m in models]
        except:
            return []
    
    def switch_model(self, model_name: str):
        """切换模型"""
        available_models = self.list_models()
        if model_name in available_models:
            self.model = model_name
            print(f"✅ 已切换到模型: {model_name}")
        else:
            print(f"❌ 模型 {model_name} 不可用")
            print(f"可用模型: {', '.join(available_models)}")


# 快速测试
def demo():
    """演示使用"""
    print("🐾 Pet AI Assistant 演示")
    print("=" * 50)
    
    # 初始化助手
    assistant = PetAIAssistant()
    
    # 示例1：健康分析
    print("\n📊 示例1：健康分析")
    print("-" * 50)
    
    pet_data = {
        'name': '小白',
        'breed': '金毛寻回犬',
        'age': 3,
        'weight': 28,
        'daily_activity': 4500,
        'sleep_hours': 13,
        'eating_status': '正常，每日两餐',
        'abnormal_behaviors': '无'
    }
    
    print(f"分析宠物: {pet_data['name']} ({pet_data['breed']})")
    result = assistant.analyze_health(pet_data)
    print(f"\nAI分析结果:\n{result}")
    
    # 示例2：行为分析
    print("\n🐕 示例2：行为分析")
    print("-" * 50)
    
    behavior = "最近经常在家来回走动，鼻子到处嗅，偶尔还抓门"
    print(f"行为描述: {behavior}")
    result = assistant.analyze_behavior(behavior, "狗")
    print(f"\nAI分析结果:\n{result}")
    
    print("\n" + "=" * 50)
    print("演示完成！")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo()
    else:
        # 交互式对话
        assistant = PetAIAssistant()
        print("🐾 Pet AI 助手已启动 (输入 'quit' 退出)")
        print("=" * 50)
        
        while True:
            user_input = input("\n👤 你: ")
            if user_input.lower() in ['quit', 'exit', '退出']:
                break
            
            response = assistant._generate(user_input)
            print(f"🤖 AI: {response}")
