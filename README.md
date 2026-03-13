# 多智能体全自动公众号发布系统

基于多智能体协作的公众号内容自动化生产与发布系统，集成 NVIDIA NIM API（GLM-4.7、MiniMax M2.1 等免费模型），实现从热点搜集到文章发布的全流程自动化。

## ✨ 核心特性

### 🤖 多智能体协作
- **资讯搜集Agent**：自动爬取百度/知乎/微博热搜，AI分析选题价值
- **内容创作Agent**：AI生成大纲、撰写正文、润色优化
- **图片处理Agent**：自动搜索下载相关配图
- **审核Agent**：敏感词检测、内容合规、质量评分

### 🧠 AI能力集成
- 支持 NVIDIA NIM API 免费调用 GLM-4.7、MiniMax M2.1 等顶级模型
- 智能选题分析与推荐
- 自动生成高质量科技资讯文章

### 📤 自动发布
- 自动上传图片素材到微信服务器
- 自动创建公众号草稿
- 支持半自动发布模式（人工确认后发布）

## 📁 目录结构

```
公众号工作流/
├── src/
│   ├── ai/                    # AI服务模块
│   │   ├── llm_client.py      # LLM客户端（NVIDIA NIM）
│   │   └── prompts.py         # 提示词模板库
│   │
│   ├── agents/                # 智能体模块
│   │   ├── base_agent.py      # 智能体基类
│   │   ├── news_agent.py      # 资讯搜集智能体
│   │   ├── writer_agent.py    # 内容创作智能体
│   │   ├── image_agent.py     # 图片处理智能体
│   │   ├── review_agent.py    # 审核智能体
│   │   └── orchestrator.py    # 主控制器
│   │
│   ├── core/                  # 核心模块
│   │   ├── publisher.py       # 微信发布
│   │   ├── news_scraper.py    # 新闻爬取
│   │   ├── content_generator.py
│   │   └── ...
│   │
│   ├── config/                # 配置模块
│   └── utils/                 # 工具模块
│
├── data/                      # 数据输出目录
│   ├── charts/                # 图表
│   └── images/                # 图片
│
├── docs/                      # 文档
│   └── 多智能体公众号系统/
│       └── ALIGNMENT_多智能体公众号系统.md
│
├── main_agent.py              # 多智能体入口 ⭐
├── main.py                    # 原有入口
├── requirements.txt           # 依赖列表
├── .env                       # 环境变量
└── README.md
```

## 🚀 快速开始

### 1. 环境准备

- Python 3.8+
- NVIDIA NIM API Key（[免费获取](https://build.nvidia.com)）
- 微信公众号 AppID 和 AppSecret

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

编辑 `.env` 文件：

```ini
# 微信公众号配置
WECHAT_APP_ID=your_app_id
WECHAT_APP_SECRET=your_app_secret

# AI模型配置 (支持 OpenAI 兼容接口)
# 示例 1: NVIDIA NIM (默认)
AI_BASE_URL=https://integrate.api.nvidia.com/v1
AI_API_KEY=nvapi-your-key
AI_MODEL_NAME=glm-4-7-flash

# 示例 2: DeepSeek
# AI_BASE_URL=https://api.deepseek.com
# AI_API_KEY=sk-your-deepseek-key
# AI_MODEL_NAME=deepseek-chat

# 示例 3: Moonshot (Kimi)
# AI_BASE_URL=https://api.moonshot.cn/v1
# AI_API_KEY=sk-your-moonshot-key
# AI_MODEL_NAME=moonshot-v1-8k
```

### 4. 运行多智能体系统

```bash
# 默认运行
python main_agent.py

# 指定新闻平台
python main_agent.py --platform baidu

# 指定AI模型
python main_agent.py --model minimax-m2-1-250106

# 仅生成文章，不发布（测试用）
python main_agent.py --dry-run
```

## 🔄 工作流程

```
┌─────────────────┐
│  资讯搜集Agent  │  爬取热点 → AI分析 → 选题推荐
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  内容创作Agent  │  生成大纲 → 撰写正文 → 润色优化
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  图片处理Agent  │  提取关键词 → 搜索配图 → 下载处理
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    审核Agent    │  敏感词检测 → 合规检查 → 质量评分
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    发布模块     │  上传素材 → 创建草稿 → 人工确认
└─────────────────┘
```

## 📝 使用示例

运行成功后输出：

```
╔══════════════════════════════════════════════════════════════════╗
║        多智能体全自动公众号发布系统 v1.0                         ║
╚══════════════════════════════════════════════════════════════════╝

📋 运行配置:
   - 新闻平台: all
   - AI模型: glm-4-7-flash
   - 发布模式: 发布到公众号

============================================================
✅ 工作流执行成功!
============================================================

📝 文章信息:
   标题: AI大模型最新突破：GLM-4.7发布，性能超越GPT-4
   字数: 2345
   关键词: AI, 大模型, GLM-4.7, NVIDIA

🔍 审核结果:
   状态: passed
   评分: 85/100

📤 发布结果:
   草稿ID: xxx
   消息: 草稿创建成功，请前往公众号后台查看并发布。
```

## ⚙️ 配置说明

### NVIDIA NIM API

1. 访问 [build.nvidia.com](https://build.nvidia.com) 注册账号
2. 获取 API Key（免费额度）
3. 可用模型：
   - `glm-4-7-flash`：中文能力强，适合写作
   - `minimax-m2-1-250106`：长文本处理优秀
   - `deepseek-r1`：推理能力强

### 微信公众号

1. 登录 [微信公众平台](https://mp.weixin.qq.com)
2. 获取 AppID 和 AppSecret
3. 配置 IP 白名单

## 🛠️ 开发与扩展

### 添加新的智能体

1. 继承 `BaseAgent` 类
2. 实现 `execute` 方法
3. 在 `Orchestrator` 中注册

### 自定义提示词

编辑 `src/ai/prompts.py` 中的模板

### 调整工作流

修改 `src/agents/orchestrator.py` 中的流程

## ⚠️ 注意事项

- NVIDIA NIM API 有调用频率限制，建议合理使用
- 请确保服务器 IP 已加入微信公众号后台的白名单
- 生成的内容建议人工审核后再发布
- 敏感词检测仅供参考，请以人工审核为准

## 📄 License

MIT License
