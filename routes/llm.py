from flask import Blueprint, jsonify, request
from services.llm_service import chat_with_model
from services.prompt_loader import load_latest_prompt

bp = Blueprint('llm', __name__, url_prefix='/llm')

@bp.route("/test/", methods=['GET'])
def llm_test():
    """测试与大模型的对话功能"""
    try:
        messages = [
            {'role': 'system', 'content': 'You are a helpful assistant.'},
            {'role': 'user', 'content': '你是谁？'}
        ]
        answer = chat_with_model(messages)
        return jsonify({"answer": answer})
    except Exception as e:
        print("LLM error:", repr(e))
        return jsonify({"error": str(e)}), 500

@bp.route("/with_prompt/", methods=['GET'])
def llm_with_prompt():
    """使用最新的Prompt与大模型对话"""
    prompt = load_latest_prompt()
    if not prompt:
        return jsonify({"error": "No prompt available"}), 500
    try:
        messages = [
            {
                'role': 'system',
                'content': prompt
            },
            {
                'role': 'user',
                'content': "请用一两句话，概括一下这个文档测试规范的核心目标。"
            }
        ]
        answer = chat_with_model(messages)
        return jsonify({"answer": answer})
    except Exception as e:
        print("LLM with prompt error:", repr(e))
        return jsonify({"error": str(e)}), 500

@bp.route("/chat/", methods=['POST'])
def chat():
    """通用对话接口"""
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        system_prompt = data.get('system_prompt', 'You are a helpful assistant.')

        if not user_message:
            return jsonify({"error": "No message provided"}), 400

        messages = [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_message}
        ]

        answer = chat_with_model(messages)
        return jsonify({"answer": answer})
    except Exception as e:
        print("Chat error:", repr(e))
        return jsonify({"error": str(e)}), 500
