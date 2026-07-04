# 部署上线指南

## 架构

```
Streamlit 演示页 (8501)  ──HTTP──▶  FastAPI API (8000)  ──▶  DeepSeek
```

本地或云端均可：先部署 **API**，再把 Streamlit 的 `API_BASE_URL` 指向 API 公网地址。

---

## 方式 A：本地 Docker 一键跑通（推荐先测）

### 1. 准备环境变量

```powershell
cd "D:\agent项目\resume-agent"
copy .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY，并把 RESUME_AGENT_API_KEY 改成随机长字符串
```

### 2. 启动 API + Streamlit

```powershell
docker compose up --build
```

- API 文档：http://127.0.0.1:8000/docs
- 演示页：http://127.0.0.1:8501

### 3. 快速验证

```powershell
curl http://127.0.0.1:8000/health
```

---

## 方式 B：Railway 部署 API（免费额度）

1. 打开 https://railway.com 注册并登录
2. **New Project** → **Deploy from GitHub repo** → 选择 `resume-agent`
3. **Variables** 中添加：
   - `DEEPSEEK_API_KEY` = 你的 Key
   - `RESUME_AGENT_API_KEY` = 随机长字符串（Streamlit 也要配置同一个值）
   - `DEEPSEEK_BASE_URL` = `https://api.deepseek.com`
   - `DEEPSEEK_MODEL` = `deepseek-chat`
4. 等待构建完成，复制公网 URL（如 `https://xxx.up.railway.app`）
5. 浏览器打开 `https://xxx.up.railway.app/docs` 测试 `/health`

> 仓库已包含 `railway.toml` 和 `Dockerfile`，Railway 会自动识别。

---

## 方式 C：Render 部署 API

1. 打开 https://render.com → **New** → **Blueprint**
2. 连接 GitHub 仓库 `resume-agent`
3. Render 会读取根目录 `render.yaml`
4. 在 Dashboard 为 `DEEPSEEK_API_KEY` 和 `RESUME_AGENT_API_KEY` 填入密钥
5. 部署完成后访问 `/docs`

---

## 方式 D：Streamlit 演示页上线

### Streamlit Community Cloud（免费）

1. 打开 https://share.streamlit.io
2. **New app** → 选 GitHub 仓库
3. Main file path: `src/app_streamlit.py`
4. **Advanced settings → Secrets**：

```toml
API_BASE_URL = "https://你的-api-域名"
RESUME_AGENT_API_KEY = "与 API 服务相同的随机长字符串"
SHOW_DEV_TOOLS = "false"
```

5. Deploy

### 或与 API 同机 Docker（本地）

已在 `docker-compose.yml` 中配置，`API_BASE_URL=http://api:8000`。

---

## 环境变量一览

| 变量 | 必填 | 说明 |
|------|------|------|
| `DEEPSEEK_API_KEY` | 是 | DeepSeek API 密钥 |
| `RESUME_AGENT_API_KEY` | 是 | 调用 `/analyze` 的共享密钥；Streamlit 请求会通过 `X-API-Key` 发送 |
| `DEEPSEEK_BASE_URL` | 否 | 默认 `https://api.deepseek.com` |
| `DEEPSEEK_MODEL` | 否 | 默认 `deepseek-chat` |
| `PORT` | 否 | 云平台自动注入 |
| `API_BASE_URL` | Streamlit 用 | 指向已部署的 FastAPI 地址 |
| `SHOW_DEV_TOOLS` | 否 | 演示页是否显示开发者工具，默认 `true` |

---

## 简历 Demo 链接写法

部署完成后 README 可写：

> 在线 Demo：[Streamlit 演示](https://xxx.streamlit.app) · [API 文档](https://xxx.up.railway.app/docs)
