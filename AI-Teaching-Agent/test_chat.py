#!/usr/bin/env python3
"""
测试文件：终端对话询问流程
模拟PythonProject中实现的核心AI功能
"""

import json
import requests
import sys

class ChatClient:
    """
    聊天客户端类，用于与AI服务进行交互
    """
    
    def __init__(self, base_url="http://localhost:8000"):
        """
        初始化聊天客户端
        
        Args:
            base_url: API服务的基础URL
        """
        self.base_url = base_url
        self.session_id = "test_session_" + str(hash(str(sys.time()))) if hasattr(sys, 'time') else "test_session_default"
        self.messages = []
        print(f"初始化会话: {self.session_id}")
    
    def send_message(self, message):
        """
        发送消息到AI服务
        
        Args:
            message: 用户输入的消息
        
        Returns:
            服务器返回的响应
        """
        try:
            url = f"{self.base_url}/api/send"
            data = {
                "session_id": self.session_id,
                "message": message
            }
            
            response = requests.post(url, json=data, headers={"Content-Type": "application/json"})
            response.raise_for_status()
            
            result = response.json()
            self.messages.append({"role": "user", "content": message})
            self.messages.append({"role": "assistant", "content": result["data"]["reply"]})
            
            return result
        except Exception as e:
            print(f"发送消息失败: {str(e)}")
            return None
    
    def confirm_requirements(self):
        """
        确认需求
        
        Returns:
            服务器返回的响应
        """
        try:
            url = f"{self.base_url}/api/confirm/{self.session_id}"
            response = requests.post(url)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"确认需求失败: {str(e)}")
            return None
    
    def get_chat_history(self):
        """
        获取聊天历史
        
        Returns:
            服务器返回的响应
        """
        try:
            url = f"{self.base_url}/api/history/{self.session_id}"
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"获取聊天历史失败: {str(e)}")
            return None
    
    def run_chat_flow(self):
        """
        运行聊天流程
        """
        print("=== AI教学助手对话系统 ===")
        print("请输入您的教学需求，输入 'exit' 退出，输入 'confirm' 确认需求")
        print("=" * 50)
        
        while True:
            user_input = input("您: ")
            
            if user_input.lower() == 'exit':
                print("对话结束，再见！")
                break
            
            if user_input.lower() == 'confirm':
                print("正在确认需求...")
                result = self.confirm_requirements()
                if result:
                    print("需求确认成功！")
                    print(f"确认的需求: {json.dumps(result['data']['confirmed_requirements'], ensure_ascii=False, indent=2)}")
                continue
            
            print("AI: 正在处理...")
            result = self.send_message(user_input)
            
            if result:
                print(f"AI: {result['data']['reply']}")
                
                # 显示待澄清的问题
                if result['data']['pending_questions']:
                    print("\n待澄清的问题:")
                    for i, question in enumerate(result['data']['pending_questions'], 1):
                        print(f"{i}. {question}")
                
                # 显示已确认的需求
                if result['data']['confirmed_requirements']:
                    print("\n已确认的需求:")
                    for key, value in result['data']['confirmed_requirements'].items():
                        print(f"{key}: {value}")
                
                # 显示信息是否完整
                print(f"\n信息完整性: {'完整' if result['data']['info_complete'] else '不完整'}")
            print("=" * 50)

if __name__ == "__main__":
    # 检查服务是否运行
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("服务运行正常！")
        else:
            print("服务状态异常，可能需要重启服务")
            sys.exit(1)
    except Exception as e:
        print(f"无法连接到服务: {str(e)}")
        print("请确保服务已启动并运行在 http://localhost:8000")
        sys.exit(1)
    
    # 启动聊天流程
    client = ChatClient()
    client.run_chat_flow()
