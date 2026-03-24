# 校园医疗服务系统

## 系统简介

这是一个基于Flask的校园医疗服务系统，提供学生健康管理、预约挂号、在线咨询、AI智能诊断等功能。

## 功能特性

### 学生功能
- 健康档案管理
- 预约挂号
- 在线咨询
- AI智能诊断
- 历史记录查询

### 医生功能
- 预约管理
- 在线咨询回复
- 健康记录管理

### 管理员功能
- 用户管理
- 疾病知识库管理
- 数据备份与恢复
- 系统日志监控
- 数据分析统计

## 安装步骤

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

系统支持两种AI模型：ChatGPT和阿里千问。可以通过设置环境变量来选择使用哪种模型。

#### 使用ChatGPT
```bash
set AI_SERVICE_TYPE=chatgpt
set OPENAI_API_KEY=your_openai_api_key
set OPENAI_MODEL=gpt-3.5-turbo
```

#### 使用阿里千问
```bash
set AI_SERVICE_TYPE=qwen
set QWEN_API_KEY=your_qwen_api_key
set QWEN_MODEL=qwen-turbo
```

### 3. 初始化数据库
首次运行时，系统会自动创建数据库。如果需要重新创建数据库，请删除`campus_medical.db`文件后重新运行。

### 4. 运行应用
```bash
python app.py
```

应用将在 http://127.0.0.1:5000 启动。

## 数据备份与恢复

### 创建备份
1. 登录管理员账号
2. 进入"数据备份"页面
3. 输入备份描述（可选）
4. 点击"创建备份"按钮

### 恢复备份
1. 在备份列表中找到要恢复的备份
2. 点击"恢复"按钮
3. 确认恢复操作

**注意**：恢复备份会覆盖当前数据库，请谨慎操作。

### 导出数据
1. 进入"数据备份"页面
2. 点击"导出数据"按钮
3. 系统将生成JSON格式的数据文件供下载

## 系统日志

系统会自动记录以下信息：
- 用户操作日志
- 系统错误日志
- 性能指标（请求数、错误数、AI调用次数等）

日志文件存储在`logs`目录下。

## 数据分析

系统提供以下数据分析功能：
- 系统概览（用户数、预约数、咨询数等）
- 月度预约统计
- 预约状态分布
- 常见症状统计
- 风险等级分布

## AI模型配置

### ChatGPT
- 支持的模型：gpt-3.5-turbo, gpt-4等
- API文档：https://platform.openai.com/docs

### 阿里千问
- 支持的模型：qwen-turbo, qwen-plus, qwen-max等
- API文档：https://help.aliyun.com/zh/dashscope/

## 目录结构

```
毕业设计/
├── app.py                 # 应用主文件
├── config.py              # 配置文件
├── models.py              # 数据模型
├── requirements.txt       # 依赖包列表
├── routes/               # 路由模块
│   ├── auth.py           # 认证路由
│   ├── student.py        # 学生路由
│   ├── doctor.py        # 医生路由
│   ├── admin.py         # 管理员路由
│   └── ai.py           # AI诊断路由
├── services/             # 服务模块
│   ├── ai_service.py    # AI服务
│   ├── backup_service.py # 备份服务
│   ├── monitor_service.py# 监控服务
│   └── analytics_service.py # 分析服务
├── templates/            # 模板文件
├── static/              # 静态文件
├── logs/                # 日志目录
├── backups/             # 备份目录
└── data/                # 数据目录
```

## 默认账号

系统首次运行时需要创建管理员账号。建议使用以下信息：
- 用户名：admin
- 密码：admin123
- 角色：管理员

**注意**：首次登录后请立即修改默认密码。

## 注意事项

1. 本系统仅供学习使用，不能替代专业医疗诊断
2. AI诊断结果仅供参考，实际诊断请咨询专业医生
3. 请定期备份数据库
4. 建议定期清理旧日志文件
5. 生产环境请使用WSGI服务器（如Gunicorn、uWSGI等）

## 技术栈

- 后端框架：Flask
- 数据库：SQLite
- ORM：SQLAlchemy
- 认证：Flask-Login
- AI模型：ChatGPT/阿里千问
- 机器学习：scikit-learn

## 许可证

本项目仅供学习使用。
