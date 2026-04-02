"""Interactive AI Teaching Agent with PPT Generation."""

import uuid
from app.services.llm_service import LLMService
from app.services.context_service import ContextService
from app.services.ppt_generator import PPTGenerator


class TeachingAgent:
    def __init__(self):
        self.llm = LLMService()
        self.context_service = ContextService()
        self.ppt_generator = PPTGenerator()
        self.session_id = str(uuid.uuid4())
        self.user_requirement = None
        self.is_designing = False
        self.awaiting_confirmation = False
    
    def check_unsatisfied(self, user_input: str) -> bool:
        """检查用户是否表达不满意"""
        unsatisfied_keywords = [
            "不符合", "不对", "不是", "不好", "不行", 
            "重新", "再来", "修改", "改变", "换",
            "不满意", "错了", "不一样",
            "我要的是", "不是这样", "不是我要的"
        ]
        text = user_input.lower()
        return any(kw in text for kw in unsatisfied_keywords)
    
    def check_generate_request(self, user_input: str) -> bool:
        """检查用户是否想要生成PPT"""
        generate_keywords = [
            "生成ppt", "生成课件", "做一个课件", "做个课件",
            "制作ppt", "制作课件", "帮我做", "帮我生成",
            "创建ppt", "创建课件", "生成演示", "做个ppt"
        ]
        text = user_input.lower()
        return any(kw in text for kw in generate_keywords)
    
    def check_confirmation(self, user_input: str) -> bool:
        """检查用户是否确认生成"""
        confirm_keywords = ["好的", "可以", "确定", "开始", "生成", "好", "是的", "ok", "OK"]
        text = user_input.lower()
        return any(kw in text for kw in confirm_keywords)
    
    def extract_requirement_from_context(self) -> str:
        """从对话历史中提取需求"""
        context = self.context_service.get_context(self.session_id)
        
        messages = [
            {"role": "system", "content": """从对话历史中提取用户想要创建的课件需求。
只输出需求描述，不要输出其他内容。
如果用户只是随便聊天，没有明确说要创建课件，返回"无需求"。"""},
            {"role": "user", "content": f"对话历史：\n{context}"}
        ]
        
        result = self.llm.chat(messages).strip()
        if result == "无需求":
            return ""
        return result
    
    def generate_followup(self, user_feedback: str) -> str:
        """根据用户反馈生成追问"""
        messages = [
            {"role": "system", "content": """你是一个教学设计助手。用户对你之前生成的内容不满意。
请根据用户的反馈，生成一个友好的追问问题，帮助你更好地理解用户的需求。
只输出一个问题，不要输出其他内容。
用友好的语气开头，如"请问"、"能不能"等。"""},
            {"role": "user", "content": f"用户反馈: {user_feedback}"}
        ]
        return self.llm.chat(messages)
    
    def clarify_requirement(self, requirement: str) -> str:
        """询问用户确认需求"""
        messages = [
            {"role": "system", "content": """你是一个教学设计助手。根据用户的需求，总结一下需要创建的课件内容。
用友好的语气询问用户确认。
输出格式：
"好的，我来为你创建这个课件：【总结的需求】
请问这样可以吗？" """},
            {"role": "user", "content": requirement}
        ]
        return self.llm.chat(messages)
    
    def generate_ppt(self, requirement: str) -> str:
        """生成PPT并返回结果"""
        try:
            result = self.ppt_generator.generate(requirement)
            
            response = f"""✅ **课件生成成功！**

📄 文件名：{result['file_name']}
📊 页数：{result['slide_count']} 页
👥 教学对象：{result['target_audience']}
⏱️ 课时：{result['duration']}

📂 文件保存位置：
`{result['file_path']}`

你可以打开这个文件查看效果！如果需要修改，请告诉我具体要改什么。"""
            
            self.context_service.update_context(self.session_id, [
                {"role": "assistant", "content": f"[生成PPT: {result['file_name']}]"}
            ])
            
            return response
            
        except Exception as e:
            return f"❌ 生成失败：{str(e)}"
    
    def chat(self, user_input: str) -> str:
        """处理用户输入"""
        context = self.context_service.get_context(self.session_id)
        
        if self.awaiting_confirmation:
            if self.check_confirmation(user_input) and self.user_requirement:
                self.awaiting_confirmation = False
                return self.generate_ppt(self.user_requirement)
            elif self.check_unsatisfied(user_input):
                self.awaiting_confirmation = False
                followup = self.generate_followup(user_input)
                self.context_service.update_context(self.session_id, [
                    {"role": "user", "content": user_input},
                    {"role": "assistant", "content": followup}
                ])
                return f"\n💡 让我更好地了解你的需求：\n\n{followup}"
            else:
                context = self.context_service.get_context(self.session_id)
                messages = context + [{"role": "user", "content": user_input}]
                response = self.llm.chat(messages)
                self.context_service.update_context(self.session_id, [
                    {"role": "user", "content": user_input},
                    {"role": "assistant", "content": response}
                ])
                return response
        
        if self.check_unsatisfied(user_input):
            followup = self.generate_followup(user_input)
            self.context_service.update_context(self.session_id, [
                {"role": "user", "content": user_input},
                {"role": "assistant", "content": followup}
            ])
            return f"\n💡 让我更好地了解你的需求：\n\n{followup}"
        
        if self.check_generate_request(user_input):
            requirement = self.extract_requirement_from_context()
            
            if not requirement:
                requirement = user_input
            
            self.user_requirement = requirement
            confirmation = self.clarify_requirement(requirement)
            self.awaiting_confirmation = True
            
            self.context_service.update_context(self.session_id, [
                {"role": "user", "content": user_input},
                {"role": "assistant", "content": confirmation}
            ])
            return confirmation
        
        messages = context + [{"role": "user", "content": user_input}]
        response = self.llm.chat(messages)
        
        self.context_service.update_context(self.session_id, [
            {"role": "user", "content": user_input},
            {"role": "assistant", "content": response}
        ])
        return response
    
    def clear(self):
        """清除对话历史"""
        self.context_service.clear_context(self.session_id)
        self.user_requirement = None
        self.is_designing = False
        self.awaiting_confirmation = False


def main():
    agent = TeachingAgent()
    
    print("=" * 60)
    print("🎓 AI 教学智能体 - 支持PPT生成")
    print(f"模型: {agent.llm.get_provider()} / {agent.llm.get_model_name()}")
    print("=" * 60)
    print("功能说明：")
    print("  • 智能对话，回答教学相关问题")
    print("  • 支持多轮对话，上下文自动保存")
    print("  • 说「生成PPT」或「做个课件」即可创建课件")
    print("  • 生成后支持修改")
    print("  • 输入 'clear' 清除对话历史")
    print("  • 输入 'quit' 退出")
    print("-" * 60)
    print("你好！我是AI教学助手，有什么可以帮你？")
    print("例如：")
    print("  - '请帮我讲解勾股定理'")
    print("  - '我想做一个勾股定理的课件'")
    print("  - '做个PPT，关于函数的概念'")
    
    while True:
        try:
            user_input = input("\n你: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ["quit", "exit", "q"]:
                print("再见！")
                break
            
            if user_input.lower() == "clear":
                agent.clear()
                print("✅ 对话历史已清除")
                continue
            
            response = agent.chat(user_input)
            print(f"\nAI: {response}")
            
        except KeyboardInterrupt:
            print("\n\n退出")
            break
        except Exception as e:
            print(f"\n错误: {e}")


if __name__ == "__main__":
    main()