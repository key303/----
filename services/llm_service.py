# 统一管理大模型调用，提供配置
import requests
from config import Config

def init_llm():
    """在Flask启动时调用一次，检查api_key"""
    if not Config.ALIYUN_API_KEY:
        print("[WARN] No ALIYUN_API_KEY configured")

def chat_with_model(messages: list[dict]) -> str:
    """调用大模型进行对话

    Args:
        messages (list[dict]): 消息列表，格式参考OpenAI Chat API

    Returns:
        str: 模型回复内容
    """
    if not Config.ALIYUN_API_KEY:
        raise ValueError("No ALIYUN_API_KEY configured")

    headers = {
        "Authorization": f"Bearer {Config.ALIYUN_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": Config.ALIYUN_MODEL,
        "messages": messages
    }
    
    API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
    
    # 强制不使用本地代理
    proxies = {"http": None, "https": None}
    
    response = requests.post(API_URL, headers=headers, json=data, timeout=30, proxies=proxies)
    response.raise_for_status()
    result = response.json()
    
    print(f"raw response: {result}")
    
    # 解析OpenAI标准格式响应
    try:
        answer = result["choices"][0]["message"]["content"]
        return answer
    except (KeyError, IndexError) as e:
        print(f"解析响应失败: {e}")
        return "抱歉，模型返回格式异常"
