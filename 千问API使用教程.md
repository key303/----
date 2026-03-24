# 阿里千问API使用教程

## 1. 注册阿里云账号

如果您还没有阿里云账号，需要先注册：

1. 访问阿里云官网：https://www.aliyun.com
2. 点击右上角的"免费注册"按钮
3. 填写注册信息并完成注册
4. 登录阿里云控制台

## 2. 开通灵积（DashScope）服务

千问API需要使用阿里云的灵积（DashScope）服务：

1. 登录阿里云控制台后，在搜索框中搜索"灵积"或"DashScope"
2. 点击进入灵积控制台：https://dashscope.console.aliyun.com/
3. 首次使用需要开通服务，按照提示完成开通（部分服务可能需要实名认证）

## 3. 创建API-KEY

1. 在灵积控制台左侧菜单中，找到"API-KEY管理"
2. 点击"创建我的API-KEY"按钮
3. 填写以下信息：
   - API-KEY名称：自定义一个名称，如"校园医疗系统"
   - 权限：选择"仅限当前应用"或"全部应用"
4. 点击"确定"创建API-KEY
5. **重要提示**：创建成功后，请立即复制并保存API-KEY，因为页面关闭后将无法再次查看完整密钥

## 4. 选择合适的千问模型

灵积平台提供多个千问模型，根据需求选择：

### 推荐模型

| 模型名称 | 说明 | 适用场景 | 价格 |
|---------|------|---------|------|
| qwen-turbo | 速度快，成本低 | 日常对话、简单问答 | 较低 |
| qwen-plus | 能力均衡 | 通用场景、中等复杂度任务 | 中等 |
| qwen-max | 能力最强 | 复杂推理、专业领域任务 | 较高 |

### 其他模型

- qwen-long：支持长文本处理
- qwen-7b-chat：轻量级模型
- qwen-14b-chat：中等规模模型
- qwen-72b-chat：大规模模型

**建议**：校园医疗系统推荐使用`qwen-turbo`或`qwen-plus`，性价比高且响应速度快。

## 5. 配置系统环境变量

### Windows系统

打开命令提示符（CMD），使用以下命令设置环境变量：

```cmd
# 设置AI服务类型为千问
set AI_SERVICE_TYPE=qwen

# 设置千问API密钥（替换YOUR_API_KEY为您的实际密钥）
set QWEN_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx

# 设置千问模型（可选，默认为qwen-turbo）
set QWEN_MODEL=qwen-turbo
```

### Linux/Mac系统

打开终端，使用以下命令设置环境变量：

```bash
# 设置AI服务类型为千问
export AI_SERVICE_TYPE=qwen

# 设置千问API密钥（替换YOUR_API_KEY为您的实际密钥）
export QWEN_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx

# 设置千问模型（可选，默认为qwen-turbo）
export QWEN_MODEL=qwen-turbo
```

### 临时设置（仅当前会话有效）

如果不想永久设置环境变量，可以在启动应用前临时设置：

**Windows CMD:**
```cmd
set AI_SERVICE_TYPE=qwen&& set QWEN_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx&& python app.py
```

**Windows PowerShell:**
```powershell
$env:AI_SERVICE_TYPE="qwen"; $env:QWEN_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxx"; python app.py
```

**Linux/Mac:**
```bash
AI_SERVICE_TYPE=qwen QWEN_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx python app.py
```

## 6. 验证配置

启动应用后，查看控制台输出：

- 如果看到 `AI服务初始化成功 (类型: qwen)`，说明配置成功
- 如果看到 `警告: 未设置QWEN_API_KEY环境变量，AI服务将不可用`，说明API密钥未正确设置

## 7. 测试AI功能

1. 登录学生账号
2. 进入"健康自查（AI）"页面
3. 输入症状描述，点击"AI症状分析"按钮
4. 查看AI返回的诊断结果

## 8. 常见问题

### Q1: API密钥格式是什么样的？

A: 千问API密钥格式为：`sk-xxxxxxxxxxxxxxxxxxxxxxxx`（以sk-开头，后面跟着一串字符）

### Q2: 如何查看API调用次数和费用？

A: 在灵积控制台的"用量管理"中可以查看API调用次数和费用详情。

### Q3: API调用失败怎么办？

A: 可能的原因：
1. API密钥未正确设置或已失效
2. 账户余额不足
3. 网络连接问题
4. API服务暂时不可用

解决方法：
- 检查环境变量是否正确设置
- 查看灵积控制台的账户余额
- 检查网络连接
- 稍后重试

### Q4: 可以同时使用ChatGPT和千问吗？

A: 可以，但需要通过环境变量切换：
- 使用ChatGPT：设置`AI_SERVICE_TYPE=chatgpt`和`OPENAI_API_KEY=xxx`
- 使用千问：设置`AI_SERVICE_TYPE=qwen`和`QWEN_API_KEY=xxx`

### Q5: 如何提高AI诊断的准确性？

A: 建议：
1. 完善个人健康档案，包括血型、过敏史、用药史等
2. 在症状描述中尽可能详细，包括：
   - 症状开始时间
   - 症状持续时间
   - 症状严重程度
   - 伴随症状
   - 是否有发热及体温
   - 是否有疼痛及疼痛部位
3. 定期更新健康档案

## 9. 安全注意事项

1. **保护API密钥**：
   - 不要将API密钥提交到代码仓库
   - 不要在公开场合分享API密钥
   - 定期更换API密钥

2. **数据隐私**：
   - 系统会记录AI诊断日志
   - 建议定期清理敏感数据
   - 注意遵守相关法律法规

3. **使用限制**：
   - 注意API调用频率限制
   - 关注账户余额，避免服务中断
   - 合理使用，避免不必要的费用

## 10. 参考资源

- 灵积官方文档：https://help.aliyun.com/zh/dashscope/
- 千问模型介绍：https://help.aliyun.com/zh/dashscope/developer-reference/qwen
- 定价说明：https://help.aliyun.com/zh/dashscope/developer-reference/price

## 11. 快速开始示例

### 示例1：使用qwen-turbo模型

```cmd
set AI_SERVICE_TYPE=qwen
set QWEN_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
set QWEN_MODEL=qwen-turbo
python app.py
```

### 示例2：使用qwen-plus模型

```cmd
set AI_SERVICE_TYPE=qwen
set QWEN_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
set QWEN_MODEL=qwen-plus
python app.py
```

## 12. 故障排除

### 问题：启动时提示"AI服务初始化失败"

**可能原因**：
1. API密钥格式不正确
2. 网络连接问题
3. 灵积服务未开通

**解决方法**：
1. 检查API密钥是否完整复制
2. 测试网络连接
3. 确认灵积服务已开通
4. 查看控制台错误日志

### 问题：AI诊断返回错误

**可能原因**：
1. API密钥已失效
2. 账户余额不足
3. 请求频率超限

**解决方法**：
1. 重新生成API密钥
2. 充值账户
3. 降低请求频率

---

**注意**：本教程基于阿里云灵积（DashScope）服务的当前版本编写，如服务有更新，请以官方文档为准。
