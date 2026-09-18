"""
FastAPI 入口：把简历分析 Agent 暴露为 HTTP 接口。

启动（在项目根目录）：
  .\\venv\\Scripts\\python.exe -m uvicorn main:app --app-dir src --reload

文档：
  http://127.0.0.1:8000/docs
"""

import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import config  # noqa: F401 — 触发 load_dotenv

# TODO 1: 从 agent_with_file 导入 chat_with_tools（复用已有 Agent 循环）
from agent_with_file import chat_with_tools


def _get_cors_allowed_origins() -> list[str]:
    raw_origins = os.getenv("CORS_ALLOWED_ORIGINS", "")
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]

app = FastAPI(
    title="Resume Agent API",
    description="简历分析 Agent：多工具提取 + LLM 分析 + JD 匹配",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_get_cors_allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


class AnalyzeRequest(BaseModel):
    """POST /analyze 的请求体"""
    #Field(...) 表示必填；default=None 表示可选
    question: str = Field(default="请分析这份简历", description="用户问题")
    resume_text: str = Field(..., description="简历全文")
    jd_text: str | None = Field(default=None, description="岗位 JD，可选；有则做匹配分析")


class AnalyzeResponse(BaseModel):
    """POST /analyze 的响应体"""

    answer: str = Field(..., description="Agent 最终回答")
    # TODO 2（可选）: 增加 tool_calls_log 字段，记录调用了哪些工具
    tool_calls_log: list[str] = Field(..., description="调用了哪些工具")


@app.get("/health")
def health():
    """健康检查，部署和测试用"""
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest):
    """
    分析简历（可选 JD 匹配）。

    流程：校验输入 → 拼 user_input → 调用 chat_with_tools → 返回 JSON
    """
    # TODO 3: 校验 resume_text 不能为空（去掉首尾空格后）
    if not req.resume_text.strip():
        raise HTTPException(status_code=400, detail="resume_text 不能为空")

    # TODO 4: 拼接发给 Agent 的用户消息
    user_input = f"{req.question}\n\n【简历原文】\n{req.resume_text}"
    # 如果有 jd_text，追加到 user_input 或单独说明让模型调用 match_jd
    if req.jd_text:
        user_input += f"\n\n【岗位 JD】\n{req.jd_text}"
    # TODO 5: 调用 chat_with_tools(user_input, resume_text=req.resume_text)
    answer, tool_calls_log = chat_with_tools(user_input, resume_text=req.resume_text)

    return AnalyzeResponse(answer=answer, tool_calls_log=tool_calls_log)
