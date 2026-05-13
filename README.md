# AI 视觉内容生成系统

多 Agent 协作的视觉内容生成 pipeline：Planner → Copy → Prompt → SDXL → Critic。

## 项目结构

```
.
├── backend/
│   ├── main.py          # FastAPI 入口
│   ├── routes.py        # API 路由 + 工作流编排
│   └── models.py        # Pydantic 数据模型
├── frontend/
│   ├── src/
│   │   ├── App.jsx      # React 主组件
│   │   ├── App.css      # 样式
│   │   └── main.jsx     # React 入口
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── agents/
│   ├── planner.py       # 策划 Agent - 拆解需求
│   ├── copy_agent.py    # 文案 Agent - 生成文案
│   ├── prompt_agent.py  # 提示词 Agent - 生成 SD 提示词
│   └── critic_agent.py  # 评审 Agent - 评分反馈
├── services/
│   ├── openai_service.py # OpenAI API 封装
│   └── sd_service.py     # Stable Diffusion API 封装
├── requirements.txt
├── .env.example
└── README.md
```

## Agent 工作流

```
用户输入(主题+风格)
  → Planner Agent   → 拆解视觉需求
  → Copy Agent      → 生成文案
  → Prompt Agent    → 生成 SD 提示词
  → SD Service      → 调用 SDXL API 生成图片
  → Critic Agent    → 多维评分 + 改进建议
```

支持重新生成：可重新生成提示词或仅重新生成图片。

## 快速开始

### 1. 环境准备

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 安装前端依赖
cd frontend
npm install
cd ..
```

### 2. 配置

```bash
cp .env.example .env
# 编辑 .env，填入你的 OpenAI API Key 和 SD API 地址
```

### 3. 启动

**终端 1 - 后端：**
```bash
uvicorn backend.main:app --reload --port 8000
```

**终端 2 - 前端：**
```bash
cd frontend
npm run dev
```

浏览器访问 `http://localhost:3000`。

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 健康检查 |
| POST | `/api/generate` | 完整生成流程 |
| POST | `/api/regenerate` | 重新生成（指定步骤） |

## 依赖服务

- **OpenAI API** - 驱动所有 Agent 的 LLM
- **Stable Diffusion WebUI API** - 图片生成（需要本地运行或远程 SD 服务）
