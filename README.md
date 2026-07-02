# 简历分析 Agent

基于 DeepSeek 的简历分析 Agent：正则结构化提取 + 多工具编排 + 可部署 API。

## 当前进度

- [x] 项目初始化
- [x] tools.py：5 个工具 + Schema
- [x] agent.py / agent_with_file.py：Agent 主循环
- [x] Day 6-7: FastAPI `main.py`
- [ ] Day 10: Streamlit `app_streamlit.py`（进行中）
- [ ] Week 2: 部署 + README 定稿

## 项目结构

```
resume-agent/
├── src/
│   ├── config.py
│   ├── tools.py
│   ├── agent.py
│   ├── agent_with_file.py
│   └── main.py            # FastAPI 入口（Day 6-7）
├── samples/
│   ├── resume_sample.txt
│   └── jd_sample.txt
├── docs/
│   └── PLAN.md
├── .env.example
└── requirements.txt
```

## 快速开始

```powershell
cd "D:\agent项目\resume-agent"

python -m venv venv

.\venv\Scripts\python.exe -m pip install -r requirements.txt

copy .env.example .env
# 编辑 .env，填入 DeepSeek API Key（可与 mini-agent 项目共用）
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
