# 统一管理大模型调用，提供配置
import dashscope
from config import Config

def init_llm():
    """在Flask启动时调用一次，设置api_key"""
    if not Config.ALIYUN_API_KEY:
        print("[WARN] No ALIYUN_API_KEY configured")
    else:
        dashscope.api_key = Config.ALIYUN_API_KEY

def chat_with_model(messages: list[dict]) -> str:
    """调用大模型进行对话

    Args:
        messages (list[dict]): 消息列表，格式参考OpenAI Chat API

    Returns:
        str: 模型回复内容
    """
    if not Config.ALIYUN_API_KEY:
        raise ValueError("No ALIYUN_API_KEY configured")

    response = dashscope.Generation.call(
        model=Config.ALIYUN_MODEL,
        messages=messages,
    )
    print(f"raw response: {response}")
    answer = response["output"]["choices"][0]["message"]["content"]
    return answer
