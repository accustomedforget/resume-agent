"""
Streamlit 演示页：通过 FastAPI 调用简历分析 Agent。

使用前请先启动 API（另一个终端）：
  .\\venv\\Scripts\\python.exe -m uvicorn main:app --app-dir src --reload

启动本页面（项目根目录）：
  .\\venv\\Scripts\\python.exe -m streamlit run src/app_streamlit.py
"""

import hashlib
import os
import time
from datetime import datetime
from pathlib import Path

import requests  # pyright: ignore[reportMissingModuleSource]
import streamlit as st  # pyright: ignore[reportMissingImports]

from document_loader import clean_text, detect_document_swap_hint, load_document

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
SHOW_DEV_TOOLS = os.getenv("SHOW_DEV_TOOLS", "true").lower() == "true"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_RESUME = PROJECT_ROOT / "samples" / "resume_sample.txt"
SAMPLE_JD = PROJECT_ROOT / "samples" / "jd_sample.txt"
DEFAULT_QUESTION = "请分析这份简历的优缺点并给出修改建议"
UPLOAD_FLASH_SECONDS = 3


def init_session_state() -> None:
    defaults = {
        "conversations": [],
        "next_conv_id": 1,
        "selected_conv_id": None,
        "resume_text": "",
        "jd_text": "",
        "question": DEFAULT_QUESTION,
        "resume_uploader_nonce": 0,
        "jd_uploader_nonce": 0,
        "resume_file_active": False,
        "jd_file_active": False,
        "resume_processed_sigs": [],
        "jd_processed_sigs": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_conversation(conv_id: int) -> dict | None:
    for conv in st.session_state.conversations:
        if conv["id"] == conv_id:
            return conv
    return None


def make_conv_title(conv_id: int, question: str, has_jd: bool) -> str:
    q = question.strip() or "未命名问题"
    short_q = q if len(q) <= 16 else q[:16] + "..."
    tag = "JD匹配" if has_jd else "简历分析"
    return f"{conv_id}. [{tag}] {short_q}"


def clear_file_upload_widgets() -> None:
    """重置两个上传组件（新建分析时调用）。"""
    clear_upload_slot("resume", "resume_text")
    clear_upload_slot("jd", "jd_text")


def clear_upload_slot(uploader_id: str, text_key: str) -> None:
    """只清空指定栏目的文本、上传记录与上传组件。"""
    st.session_state[text_key] = ""
    st.session_state[f"{uploader_id}_processed_sigs"] = []
    st.session_state[f"{uploader_id}_file_active"] = False
    bump_uploader_nonce(uploader_id)


def bump_uploader_nonce(uploader_id: str) -> None:
    st.session_state[f"{uploader_id}_uploader_nonce"] += 1


def file_signature(uploaded_file) -> str:
    """用文件名 + 大小 + 内容哈希识别文件，避免重复上传无法识别。"""
    data = uploaded_file.getvalue()
    digest = hashlib.md5(data).hexdigest()[:12]
    return f"{uploaded_file.name}:{uploaded_file.size}:{digest}"


def show_upload_success(message: str) -> None:
    """上传成功提示：固定 3 秒后自动消失（Streamlit toast）。"""
    st.toast(message, icon="✅", duration=UPLOAD_FLASH_SECONDS)


def reset_new_analysis_form() -> None:
    """新建分析：清空表单、上传文件与当前选中记录。"""
    st.session_state.selected_conv_id = None
    st.session_state.question = DEFAULT_QUESTION
    clear_file_upload_widgets()


def apply_conversation_to_form(conv: dict) -> None:
    """选中历史记录时，把当时的输入回填到表单。"""
    st.session_state.resume_text = conv.get("resume_text", "")
    st.session_state.jd_text = conv.get("jd_text", "")
    st.session_state.question = conv.get("question", DEFAULT_QUESTION)
    st.session_state.resume_processed_sigs = []
    st.session_state.jd_processed_sigs = []
    st.session_state.resume_file_active = False
    st.session_state.jd_file_active = False
    st.session_state.resume_uploader_nonce += 1
    st.session_state.jd_uploader_nonce += 1


def delete_conversation(conv_id: int) -> None:
    st.session_state.conversations = [
        conv for conv in st.session_state.conversations if conv["id"] != conv_id
    ]
    if st.session_state.selected_conv_id == conv_id:
        st.session_state.selected_conv_id = None


def append_uploaded_text(text_key: str, filename: str, new_text: str) -> None:
    """多次上传时叠加内容，而不是覆盖。"""
    existing = st.session_state[text_key].strip()
    if existing:
        st.session_state[text_key] = f"{existing}\n\n--- 来自 {filename} ---\n\n{new_text}"
    else:
        st.session_state[text_key] = new_text


def handle_file_upload(
    uploaded_file,
    uploader_id: str,
    text_key: str,
) -> None:
    """处理上传：支持多文件叠加；不在删除上传框时自动清空文本。"""
    if uploaded_file is None:
        return

    processed_key = f"{uploader_id}_processed_sigs"
    active_key = f"{uploader_id}_file_active"
    sig = file_signature(uploaded_file)

    if sig in st.session_state.get(processed_key, []):
        return

    try:
        raw = uploaded_file.getvalue()
        text = clean_text(load_document(raw, uploaded_file.name))
    except (ValueError, ImportError) as e:
        st.error(f"文件解析失败：{e}")
        return

    if not text.strip():
        st.error("文件解析结果为空，请检查文档内容")
        return

    append_uploaded_text(text_key, uploaded_file.name, text)
    st.session_state[processed_key].append(sig)
    st.session_state[active_key] = True
    show_upload_success(f"已追加 {uploaded_file.name}（{len(text)} 字）")


def render_file_upload(
    *,
    uploader_id: str,
    text_key: str,
    help_text: str,
) -> None:
    nonce = st.session_state[f"{uploader_id}_uploader_nonce"]
    widget_key = f"{uploader_id}_file_{nonce}"
    uploaded = st.file_uploader(
        help_text,
        type=["txt", "docx"],
        key=widget_key,
        label_visibility="collapsed",
    )
    handle_file_upload(uploaded, uploader_id, text_key)


def render_section_header(title: str, uploader_id: str, text_key: str) -> None:
    """标题 + 右侧清空按钮。"""
    title_col, action_col = st.columns([6, 1.2])
    with title_col:
        st.subheader(title)
    with action_col:
        st.markdown("<div style='margin-top: 0.4rem;'></div>", unsafe_allow_html=True)
        if st.button(
            "清空本栏",
            key=f"clear_{uploader_id}",
            type="secondary",
            use_container_width=True,
            help="仅清空这一栏的内容和上传记录",
        ):
            clear_upload_slot(uploader_id, text_key)
            st.rerun()


def call_analyze_api(question: str, resume_text: str, jd_text: str | None) -> dict:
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
    response.raise_for_status()
    return response.json()


def render_dev_tools() -> None:
    """本地调试项：部署时可折叠或设 SHOW_DEV_TOOLS=false 隐藏。"""
    with st.expander("开发者工具", expanded=False):
        st.caption(f"API 地址：{API_BASE_URL}")
        try:
            health = requests.get(f"{API_BASE_URL}/health", timeout=3)
            st.success("API 在线") if health.ok else st.warning("API 异常")
        except requests.RequestException:
            st.error("API 未启动，请先运行 uvicorn")

        if st.button("加载样例", use_container_width=True, key="load_sample"):
            st.session_state.resume_text = SAMPLE_RESUME.read_text(encoding="utf-8")
            st.session_state.jd_text = SAMPLE_JD.read_text(encoding="utf-8")
            st.session_state.question = DEFAULT_QUESTION
            st.session_state.resume_processed_sigs = []
            st.session_state.jd_processed_sigs = []
            st.session_state.resume_file_active = False
            st.session_state.jd_file_active = False
            st.session_state.resume_uploader_nonce += 1
            st.session_state.jd_uploader_nonce += 1
            st.rerun()


def render_sidebar() -> None:
    conv_count = len(st.session_state.conversations)

    with st.sidebar:
        st.subheader("对话记录")
        st.caption(f"本次会话共分析 {conv_count} 次")

        if st.button("新建分析", use_container_width=True):
            reset_new_analysis_form()
            st.rerun()

        if conv_count == 0:
            st.info("暂无记录，完成一次分析后会出现在这里。")
        else:
            for conv in st.session_state.conversations:
                is_selected = conv["id"] == st.session_state.selected_conv_id
                duration = conv.get("duration_sec")
                duration_hint = f" · {duration}秒" if duration is not None else ""
                label = f"{conv['title']}{duration_hint}"
                if is_selected:
                    label = f"▶ {label}"
                if st.button(label, key=f"conv_{conv['id']}", use_container_width=True):
                    st.session_state.selected_conv_id = conv["id"]
                    apply_conversation_to_form(conv)
                    st.rerun()

        if st.session_state.selected_conv_id is not None:
            if st.button("删除当前记录", use_container_width=True, type="secondary"):
                delete_conversation(st.session_state.selected_conv_id)
                st.rerun()

        if SHOW_DEV_TOOLS:
            st.divider()
            render_dev_tools()


def render_conversation_detail(conv: dict) -> None:
    st.subheader("历史分析结果")
    meta = f"分析时间：{conv['created_at']}"
    if conv.get("duration_sec") is not None:
        meta += f" · 耗时 {conv['duration_sec']} 秒"
    st.caption(meta)
    if conv.get("swap_hint"):
        st.warning(conv["swap_hint"])
    st.markdown(f"**问题：** {conv['question']}")
    st.write(conv["answer"])
    if conv.get("tool_calls_log"):
        with st.expander("调用了哪些工具"):
            st.write(conv["tool_calls_log"])


def main() -> None:
    st.set_page_config(page_title="简历分析 Agent", page_icon="📄", layout="wide")
    init_session_state()
    render_sidebar()

    st.title("简历分析 Agent")
    st.caption("基于 DeepSeek 的多工具 Agent · FastAPI + Streamlit")

    col1, col2 = st.columns(2)

    with col1:
        render_section_header("简历内容", "resume", "resume_text")
        st.caption("支持多次上传 .txt / .docx，内容会叠加；也可直接粘贴修改")
        render_file_upload(
            uploader_id="resume",
            text_key="resume_text",
            help_text="上传简历文件（可多次）",
        )
        st.text_area(
            "简历内容",
            height=360,
            placeholder="在此粘贴简历全文...",
            key="resume_text",
            label_visibility="collapsed",
        )

    with col2:
        render_section_header("岗位 JD（可选）", "jd", "jd_text")
        st.caption("支持多次上传；粘贴 JD 后将进行岗位匹配分析")
        render_file_upload(
            uploader_id="jd",
            text_key="jd_text",
            help_text="上传岗位 JD 文件（可多次）",
        )
        st.text_area(
            "岗位 JD",
            height=360,
            placeholder="粘贴招聘 JD 后将进行岗位匹配分析...",
            key="jd_text",
            label_visibility="collapsed",
        )

    st.text_input("你的问题", key="question")

    if st.button("开始分析", type="primary"):
        resume_text = st.session_state.resume_text
        jd_text = st.session_state.jd_text
        question = st.session_state.question

        if not resume_text.strip():
            st.error("请先上传或粘贴简历内容")
            return

        with st.spinner("Agent 分析中，请稍候（约 30–60 秒）..."):
            try:
                start = time.perf_counter()
                result = call_analyze_api(question, resume_text, jd_text.strip() or None)
                duration_sec = round(time.perf_counter() - start, 1)
            except requests.RequestException as e:
                st.error(f"调用 API 失败：{e}\n请确认已启动 uvicorn 且地址为 {API_BASE_URL}")
                return

        conv_id = st.session_state.next_conv_id
        has_jd = bool(jd_text.strip())
        swap_hint = detect_document_swap_hint(resume_text, jd_text)
        conversation = {
            "id": conv_id,
            "title": make_conv_title(conv_id, question, has_jd),
            "question": question,
            "resume_text": resume_text,
            "jd_text": jd_text,
            "answer": result.get("answer", ""),
            "tool_calls_log": result.get("tool_calls_log", []),
            "has_jd": has_jd,
            "swap_hint": swap_hint,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "duration_sec": duration_sec,
        }
        st.session_state.conversations.insert(0, conversation)
        st.session_state.next_conv_id += 1
        st.session_state.selected_conv_id = conv_id
        st.rerun()

    selected = None
    if st.session_state.selected_conv_id is not None:
        selected = get_conversation(st.session_state.selected_conv_id)

    if selected:
        st.divider()
        render_conversation_detail(selected)


if __name__ == "__main__":
    main()
