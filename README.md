# 简历分析 Agent

基于 DeepSeek 的简历分析 Agent：正则结构化提取 + 多工具编排 + 可部署 API。

## 当前进度

- [x] 项目初始化
- [x] tools.py：5 个工具 + Schema
- [x] agent.py / agent_with_file.py：Agent 主循环
- [x] Day 6-7: FastAPI `main.py`
- [x] Day 10: Streamlit `app_streamlit.py`
- [x] Week 2: Docker / Railway / Render 部署配置

## 项目结构

```
resume-agent/
├── src/
│   ├── config.py
│   ├── tools.py
│   ├── agent.py
│   ├── agent_with_file.py
│   ├── main.py            # FastAPI 入口
│   ├── app_streamlit.py   # Streamlit 演示页
│   └── document_loader.py
├── samples/
│   ├── resume_sample.txt
│   └── jd_sample.txt
├── docs/
│   ├── PLAN.md
│   └── DEPLOY.md          # 部署上线指南
├── Dockerfile             # API 镜像
├── Dockerfile.streamlit   # Streamlit 镜像
├── docker-compose.yml
├── railway.toml
├── render.yaml
├── .env.example
└── requirements.txt
```

## 快速开始

```powershell
cd "D:\agent项目\resume-agent"

python -m venv venv

.\venv\Scripts\python.exe -m pip install -r requirements.txt

copy .env.example .env
# 编辑 .env，填入 DeepSeek API Key，并设置 RESUME_AGENT_API_KEY 随机长字符串
```

详细规划见 [docs/PLAN.md](docs/PLAN.md)。

## Day 6-7：FastAPI

### 安装依赖

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 完成 `src/main.py` 的 TODO 1-6

### 启动服务

```powershell
.\venv\Scripts\python.exe -m uvicorn main:app --app-dir src --reload
```

浏览器打开 http://127.0.0.1:8000/docs ，在 `/analyze` 里测试。

### 测试 JSON 示例

```json
{
  "question": "请分析这份简历的优缺点",
  "resume_text": "（粘贴 samples/resume_sample.txt 内容）",
  "jd_text": null
}
```

## Day 10：Streamlit 演示页

### 安装依赖

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 完成 `src/app_streamlit.py` 的 TODO 1-7

### 启动（需要两个终端）

```powershell
# 终端 1：API
.\venv\Scripts\python.exe -m uvicorn main:app --app-dir src --reload

# 终端 2：页面
.\venv\Scripts\python.exe -m streamlit run src/app_streamlit.py
```

浏览器会自动打开 Streamlit 页面（通常 http://localhost:8501）。

### 侧边栏说明

- **对话记录**：本次打开页面的分析历史（刷新后清空）
- **开发者工具**：默认折叠，含 API 状态、加载样例；部署演示时可设环境变量 `SHOW_DEV_TOOLS=false` 隐藏
- 部署后若 API 不在本机，可设 `API_BASE_URL=https://你的-api-地址`

### 文件上传（B）

- 简历 / JD 支持 **`.txt`、`.docx`**
- 上传后自动解析填入文本框，仍可手动修改
- 解析逻辑见 `src/document_loader.py`
- PDF 与 OCR 为后续扩展

## 部署上线

完整步骤见 **[docs/DEPLOY.md](docs/DEPLOY.md)**。

### 本地 Docker 一键启动

先启动 Docker Desktop，然后：

```powershell
cd "D:\agent项目\resume-agent"
copy .env.example .env   # 填入 DEEPSEEK_API_KEY
docker compose up --build
```

- API 文档：http://127.0.0.1:8000/docs
- 演示页：http://127.0.0.1:8501

### 云端（推荐组合）

| 组件 | 平台 | 说明 |
|------|------|------|
| API | [Railway](https://railway.com) 或 [Render](https://render.com) | 仓库已含 `Dockerfile` / `railway.toml` / `render.yaml` |
| UI | [Streamlit Cloud](https://share.streamlit.io) | Main file: `src/app_streamlit.py`，Secrets 设 `API_BASE_URL` |

环境变量：`DEEPSEEK_API_KEY`、`RESUME_AGENT_API_KEY`、`DEEPSEEK_BASE_URL`、`DEEPSEEK_MODEL`（见 `.env.example`）。`/analyze` 需要请求头 `X-API-Key`，Streamlit 会读取同名环境变量自动发送。
