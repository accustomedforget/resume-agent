# 简历分析 Agent

基于 DeepSeek 的简历分析 Agent：正则结构化提取 + 多工具编排 + 可部署 API。

## 当前进度

- [x] 项目初始化
- [ ] Day 1: `extract_contact` 正则提取
- [ ] Day 2-3: 更多工具 + Schema
- [ ] Day 4-5: Agent 主循环
- [ ] Week 2: FastAPI + Streamlit + 部署

## 项目结构

```
resume-agent/
├── src/
│   ├── config.py      # 环境变量
│   └── tools.py       # 工具函数 + Schema（你来写）
├── samples/
│   └── resume_sample.txt   # 测试用简历
├── docs/
│   └── PLAN.md        # 完整规划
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

## Day 1 任务

1. 完成 `src/tools.py` 的 TODO 1-3（正则提取手机、邮箱、GitHub）
2. 在文件底部添加测试代码，读取 `samples/resume_sample.txt` 并打印结果
3. 期望输出大致为：
   - phone: `13812345678`
   - email: `liming@example.com`
   - github: 包含 `github.com/liming-dev`

详细规划见 [docs/PLAN.md](docs/PLAN.md)。
