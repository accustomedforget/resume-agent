"""
Streamlit 演示页：通过 FastAPI 调用简历分析 Agent。

使用前请先启动 API（另一个终端）：
  .\\venv\\Scripts\\python.exe -m uvicorn main:app --app-dir src --reload

启动本页面（项目根目录）：
  .\\venv\\Scripts\\python.exe -m streamlit run src/app_streamlit.py
"""

from pathlib import Path

import requests  # pyright: ignore[reportMissingModuleSource]
import streamlit as st  # pyright: ignore[reportMissingImports]

# TODO 1: 填写 FastAPI 地址（本地默认如下；部署后改成公网 URL）
API_BASE_URL = "http://127.0.0.1:8000"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_RESUME = PROJECT_ROOT / "samples" / "resume_sample.txt"
SAMPLE_JD = PROJECT_ROOT / "samples" / "jd_sample.txt"


def call_analyze_api(question: str, resume_text: str, jd_text: str | None) -> dict:
    """调用 POST /analyze，成功返回 JSON，失败抛出异常。"""
    payload = {
        "question": question,
        "resume_text": resume_text,
        "jd_text": jd_text,
    }
    response = requests.post(
        f"{API_BASE_URL}/analyze",
        json=payload,
        timeout=120,
    )
    response.raise_for_status()  # 非 2xx 时抛异常，括号里不要传参数
    return response.json()


def main():
    st.set_page_config(page_title="简历分析 Agent", page_icon="📄", layout="wide")
    st.title("简历分析 Agent")
    st.caption("基于 DeepSeek 的多工具 Agent · FastAPI + Streamlit")

    # 使用 session_state 前必须先初始化
    if "resume_text" not in st.session_state:
        st.session_state.resume_text = ""
    if "jd_text" not in st.session_state:
        st.session_state.jd_text = ""

    with st.sidebar:
        st.subheader("说明")
        st.write("1. 先启动 uvicorn API")
        st.write("2. 粘贴简历，可选填 JD")
        st.write("3. 点击「开始分析」")
        try:
            health = requests.get(f"{API_BASE_URL}/health", timeout=3)
            st.success("API 在线") if health.ok else st.warning("API 异常")
        except requests.RequestException:
            st.error("API 未启动，请先运行 uvicorn")

        if st.button("加载样例"):
            st.session_state.resume_text = SAMPLE_RESUME.read_text(encoding="utf-8")
            st.session_state.jd_text = SAMPLE_JD.read_text(encoding="utf-8")
            st.rerun()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("简历内容")
        resume_text = st.text_area(
            "简历内容",
            value=st.session_state.resume_text,
            height=400,
            key="resume_input",
        )
        st.session_state.resume_text = resume_text

    with col2:
        st.subheader("岗位 JD（可选）")
        jd_text = st.text_area(
            "岗位 JD",
            value=st.session_state.jd_text,
            height=400,
            placeholder="粘贴招聘 JD...",
            key="jd_input",
        )
        st.session_state.jd_text = jd_text

    question = st.text_input("你的问题", value="请分析这份简历的优缺点并给出修改建议")

    if st.button("开始分析", type="primary"):
        if not resume_text.strip():
            st.error("请先粘贴简历内容")
            return

        with st.spinner("Agent 分析中，请稍候（约 30–60 秒）..."):
            try:
                result = call_analyze_api(question, resume_text, jd_text.strip() or None)
            except requests.RequestException as e:
                st.error(f"调用 API 失败：{e}\n请确认已启动 uvicorn 且地址为 {API_BASE_URL}")
                return

        st.subheader("分析结果")
        st.write(result.get("answer", ""))
        tool_log = result.get("tool_calls_log")
        if tool_log:
            with st.expander("调用了哪些工具"):
                st.write(tool_log)


if __name__ == "__main__":
    main()
