# 阿里通义API配置说明

## 一、获取API Key

1. 访问阿里云百炼平台：https://bailian.console.aliyun.com/
2. 登录或注册阿里云账号
3. 进入"API-KEY管理"页面
4. 创建新的API Key并保存

## 二、配置方式

### 方式1：通过环境变量配置（推荐）

Windows系统：
```bash
set ALIYUN_API_KEY=你的API密钥
```

Linux/Mac系统：
```bash
export ALIYUN_API_KEY=你的API密钥
```

### 方式2：直接修改config.py文件

在`config.py`文件中找到以下行：
```python
ALIYUN_API_KEY = os.getenv('ALIYUN_API_KEY', '')
```

直接修改为：
```python
ALIYUN_API_KEY = '你的API密钥'
```

## 三、安装依赖

```bash
pip install dashscope
```

或使用requirements.txt：
```bash
pip install -r requirements.txt
```

## 四、测试API

启动应用后，访问以下URL测试：

1. 基础对话测试：`http://localhost:5000/llm/test/`
2. 使用Prompt的对话：`http://localhost:5000/llm/with_prompt/`
3. 通用对话接口：`http://localhost:5000/llm/chat/` (POST请求)

## 五、模型选择

在`config.py`中可以修改使用的模型：

```python
ALIYUN_MODEL = 'qwen-turbo'  # 可选: qwen-turbo, qwen-plus, qwen-max
```

- `qwen-turbo`: 快速响应，适合简单对话
- `qwen-plus`: 平衡性能，适合大多数场景
- `qwen-max`: 最强性能，适合复杂任务

## 六、自定义Prompt

编辑 `app/prompt_store/doc-llm-latest.md` 文件来修改系统提示词。

## 七、注意事项

1. API Key请妥善保管，不要泄露
2. API调用可能产生费用，请注意使用量
3. 生产环境建议使用环境变量配置API Key
4. 确保网络可以访问阿里云API服务
