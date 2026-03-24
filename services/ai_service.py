"""AI服务模块：集成阿里通义大语言模型，提供智能问诊与健康建议功能"""

import os
import json
import requests
from typing import Dict, List, Optional


class AIService:
    """AI服务基类"""

    def __init__(self, api_key: str):
        self.api_key = api_key

    def analyze_symptoms(self, symptoms: str, user_profile: Optional[Dict] = None) -> Dict:
        """分析症状，返回诊断建议"""
        raise NotImplementedError

    def answer_health_question(self, question: str) -> str:
        """回答健康相关问题"""
        raise NotImplementedError

    def get_medication_advice(self, symptoms: str, current_medications: Optional[List[str]] = None) -> str:
        """获取用药建议"""
        raise NotImplementedError

    def get_medical_advice(self, symptoms: str) -> Dict:
        """获取就医建议"""
        raise NotImplementedError


class AliyunQwenService(AIService):
    """阿里通义千问API服务实现"""

    API_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"

    def __init__(self, api_key: str, model: str = "qwen-turbo"):
        super().__init__(api_key)
        self.model = model

    def _call_api(self, messages: List[Dict], temperature: float = 0.7) -> Dict:
        """调用阿里通义API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "input": {"messages": messages},
            "parameters": {"temperature": temperature, "result_format": "message"}
        }

        try:
            # 强制不使用本地代理（防止开发机开启的科学上网工具拦截国内API请求）
            proxies = {"http": None, "https": None}
            response = requests.post(self.API_URL, headers=headers, json=data, timeout=30, proxies=proxies)
            response.raise_for_status()
            result = response.json()
            return result if "error" not in result else {"error": result["error"].get("message", "未知错误")}
        except requests.exceptions.Timeout:
            return {"error": "请求超时"}
        except requests.exceptions.ConnectionError:
            return {"error": "网络连接失败"}
        except requests.exceptions.HTTPError as e:
            return {"error": f"HTTP错误: {e.response.status_code}"}
        except Exception as e:
            return {"error": str(e)}

    def _extract_content(self, response: Dict) -> Optional[str]:
        """从API响应中提取内容"""
        if "error" in response:
            return None
        try:
            if "output" in response and "choices" in response["output"]:
                return response["output"]["choices"][0]["message"]["content"]
            elif "choices" in response:
                return response["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            pass
        return None

    def analyze_symptoms(self, symptoms: str, user_profile: Optional[Dict] = None) -> str:
        """分析症状并返回综合评估Markdown报告"""
        system_prompt = """# Role
你是一位专业的“校园AI健康助手”，旨在为学生提供初步的健康咨询、就医指引和用药建议。你的语气应当专业、亲切且严谨。

# Task
请根据用户描述的症状，生成一份结构化的《AI综合分析报告》。

# Output Format (严格按以下三个板块输出)

## 1. 🔍 智能症状分析
- **初步判断**：分析用户可能患有的常见病症（例如：过敏性鼻炎、普通感冒等）。
- **风险等级**：[低风险 / 中风险 / 高风险]
- **病理简述**：用1-2句话解释为什么会出现这些症状。

## 2. 🏥 专家就医指引
- **推荐科室**：建议前往的具体科室（如：耳鼻喉科、呼吸内科）。
- **紧急程度**：[建议观察 / 尽快就诊 / 立即急诊]
- **预检建议**：就医前需要注意的事项（如：是否需要空腹、携带既往病例等）。

## 3. 💊 居家用药与护理建议
- **非处方药参考**：提供1-2种缓解症状的常用药名称（必须注明：仅供参考）。
- **生活护理**：提供具体的饮食、作息或环境改善建议。
- **特别提醒**：如症状加重，请立即停药就医。

# Constraints
- 必须在报告开头或结尾显著位置包含免责声明：“本分析由AI生成，仅供参考，不能替代医生诊断。”
- 严禁给出处方药的精准剂量。
- 语言要简洁易懂，避免过度的医学术语。"""

        user_prompt = f"症状描述：{symptoms}"
        if user_profile:
            user_prompt += f"\n\n用户健康档案：{json.dumps(user_profile, ensure_ascii=False)}"

        response = self._call_api([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ], temperature=0.5)

        if "error" in response:
            return f"**AI诊断失败**: {response['error']}"

        content = self._extract_content(response)
        if not content:
            return "**系统错误**: 无法从API响应中提取内容，请稍后再试。"

        return content

    def answer_health_question(self, question: str) -> str:
        """回答健康问题"""
        system_prompt = """你是一个专业的医疗健康顾问，负责回答学生的健康问题。
请提供准确、实用的健康建议，并提醒用户这些建议不能替代专业医疗诊断。"""

        response = self._call_api([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ])

        if "error" in response:
            return "抱歉，目前无法回答您的问题，请稍后再试或咨询专业医生。"

        content = self._extract_content(response)
        return content or "抱歉，系统出现错误，请稍后再试。"

    def get_medication_advice(self, symptoms: str, current_medications: Optional[List[str]] = None) -> str:
        """获取用药建议"""
        system_prompt = """你是一个专业的医疗顾问，负责提供用药建议。
请根据症状和当前用药情况，提供以下信息：
1. 可能适合的药物（非处方药）
2. 用药注意事项
3. 可能的药物相互作用
4. 何时需要就医

重要提示：这只是建议，不能替代专业医生的诊断和处方。"""

        user_prompt = f"症状描述：{symptoms}"
        if current_medications:
            user_prompt += f"\n\n当前用药：{', '.join(current_medications)}"

        response = self._call_api([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ])

        if "error" in response:
            return "抱歉，目前无法提供用药建议，请咨询专业医生。"

        content = self._extract_content(response)
        return content or "抱歉，系统出现错误，请稍后再试。"

    def get_medical_advice(self, symptoms: str) -> Dict:
        """获取就医建议"""
        system_prompt = """你是一个专业的医疗助手，负责提供就医建议。
请根据症状描述，提供以下信息：
1. 建议的就医科室
2. 紧急程度（需要立即就医/建议尽快就医/可以观察）
3. 是否需要预约
4. 就医前的注意事项

请以JSON格式返回结果。"""

        response = self._call_api([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"症状描述：{symptoms}"}
        ], temperature=0.5)

        if "error" in response:
            return self._error_response(response["error"], "medical")

        content = self._extract_content(response)
        if not content:
            return self._error_response("无法从API响应中提取内容", "medical")

        try:
            return json.loads(content)
        except json.JSONDecodeError:
            return {"department": "全科", "urgency": "soon", "need_appointment": True, "precautions": content}

    @staticmethod
    def _error_response(error_msg: str, response_type: str) -> Dict:
        """生成错误响应"""
        if response_type == "diagnoses":
            return {
                "diagnoses": [], "risk_level": "medium", "department": "全科",
                "urgency": "soon", "home_care": "建议尽快就医", "precautions": "注意休息，多喝水",
                "error": error_msg
            }
        else:  # medical
            return {
                "department": "全科", "urgency": "soon", "need_appointment": True,
                "precautions": "注意休息，多喝水", "error": error_msg
            }


# 全局AI服务实例
_ai_service: Optional[AIService] = None


def get_ai_service() -> Optional[AIService]:
    """获取全局AI服务实例"""
    return _ai_service


def init_ai_service(api_key: str = None, model: str = "qwen-turbo") -> None:
    """初始化全局AI服务实例"""
    global _ai_service
    api_key = api_key or os.getenv("ALIYUN_API_KEY")
    _ai_service = AliyunQwenService(api_key, model) if api_key else None
