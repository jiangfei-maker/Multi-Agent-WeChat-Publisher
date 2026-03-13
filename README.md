# Multi-Agent WeChat Publisher (多智能体公众号自动发布系统)

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![AI-Powered](https://img.shields.io/badge/AI-Multi%20Agent-FF4B4B?style=for-the-badge)
![NVIDIA NIM](https://img.shields.io/badge/NVIDIA-NIM-76B900?style=for-the-badge&logo=nvidia&logoColor=white)
![WeChat](https://img.shields.io/badge/WeChat-Official%20Account-07C160?style=for-the-badge&logo=wechat&logoColor=white)

> **🚀 一站式公众号自动化工作流：从热点选题、文章撰写到自动排版发布。**

![Dashboard Preview](docs/images/dashboard_preview.png)

一个基于**多智能体协作 (Multi-Agent Collaboration)** 的全自动公众号内容生产与发布系统。


本项目不仅仅是一个简单的自动发文脚本，更是一个**深度集成了行业数据分析与可视化**的内容生产流水线。它展示了如何利用 AI 智能体分工协作，完成从**热点搜集、深度选题、专业写作、数据图表生成**到**自动排版发布**的全过程。

## 🌟 核心亮点

### 1. 🤖 专业级多智能体协作架构
系统内置了 5 个专职智能体，模拟真实的编辑部工作流：
*   **🕵️ 资讯搜集 Agent**：全网监控百度、知乎、微博热搜，利用 AI 评估选题价值。
*   **🧠 选题分析 Agent**：深度分析选题切入点，制定大纲。
*   **✍️ 内容创作 Agent**：负责撰写深度长文，支持科技、财经等垂直领域。
*   **🎨 视觉设计 Agent**：自动生成数据可视化图表（雷达图、柱状图、折线图），并搜索高质量配图。
*   **⚖️ 审核主编 Agent**：负责敏感词过滤、合规性检查与质量打分。

### 2. 📊 强大的数据可视化能力
内置专业的数据图表生成引擎 (`src/core/chart_generator.py`)，能够自动生成：
*   **参数对比雷达图**：直观展示产品性能优势。
*   **市场趋势折线图**：分析行业发展走势。
*   **成本/性能对比柱状图**：多维度数据对比。
*   *特别针对无人机/硬科技领域进行了深度优化（见 `scripts/publish_uav_optimized.py`）。*

### 3. 🔌 兼容主流 AI 模型接口
底层 AI 客户端经过重构，支持所有兼容 **OpenAI 接口** 的大模型服务：
*   **NVIDIA NIM** (默认推荐，免费且强大)：支持 GLM-4.7, Llama 3, Mixtral 等。
*   **DeepSeek (深度求索)**：支持 V3 和 R1 推理模型。
*   **Moonshot (Kimi)** / **ZhipuAI (智谱)** / **Qwen (通义千问)**。
*   **Local LLMs**：支持通过 Ollama 或 vLLM 部署的本地模型。

### 4. 🚀 生产级自动化特性
*   **自动排版**：内置 CSS 渲染引擎，生成符合微信公众号审美的排版。
*   **素材管理**：自动上传图片到微信永久素材库。
*   **异常重试**：网络波动自动重试，发布失败自动回滚。

## 📂 项目结构

```
WeChat-OA-Workflow/
├── src/
│   ├── agents/                # 智能体集群
│   │   ├── orchestrator.py    # 总指挥 (Orchestrator)
│   │   ├── news_agent.py      # 资讯搜集
│   │   ├── writer_agent.py    # 内容创作
│   │   ├── image_agent.py     # 视觉设计
│   │   └── ...
│   ├── ai/                    # AI 底层驱动
│   │   └── llm_client.py      # 通用 LLM 客户端
│   ├── core/                  # 核心功能组件
│   │   ├── chart_generator.py # 数据图表生成引擎 ⭐
│   │   ├── publisher.py       # 微信 API 交互
│   │   └── ...
├── scripts/                   # 垂直领域工作流脚本
│   ├── publish_uav_optimized.py # 无人机行业深度分析工作流 ⭐
│   └── ...
├── data/                      # 数据产出目录
├── main_agent.py              # 通用启动入口
└── requirements.txt           # 项目依赖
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
