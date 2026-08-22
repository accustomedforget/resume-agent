"""简历/JD 文档解析：将上传文件转为纯文本，供 Agent 使用。"""

from io import BytesIO
from pathlib import Path

SUPPORTED_EXTENSIONS = {".txt", ".docx"}


def parse_txt(file_bytes: bytes) -> str:
    """解析纯文本，尝试常见中文编码。"""
    for encoding in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return file_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError("无法识别 txt 文件编码，请另存为 UTF-8 后重试")


def _append_container_text(container, parts: list[str]) -> None:
    """Append paragraphs and tables from a python-docx document-like container."""
    for paragraph in container.paragraphs:
        line = paragraph.text.strip()
        if line:
            parts.append(line)

    for table in container.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))


def parse_docx(file_bytes: bytes) -> str:
    """解析 Word 文档，拼接页眉、正文、表格与页脚文本。"""
    try:
        from docx import Document
    except ImportError as e:
        raise ImportError("请先安装 python-docx：pip install python-docx") from e

    doc = Document(BytesIO(file_bytes))
    parts: list[str] = []

    for section in doc.sections:
        _append_container_text(section.first_page_header, parts)
        _append_container_text(section.header, parts)
        _append_container_text(section.even_page_header, parts)

    _append_container_text(doc, parts)

    for section in doc.sections:
        _append_container_text(section.first_page_footer, parts)
        _append_container_text(section.footer, parts)
        _append_container_text(section.even_page_footer, parts)

    if not parts:
        raise ValueError("docx 中未提取到文字，可能是扫描件或空文档")

    return "\n".join(parts)


def load_document(file_bytes: bytes, filename: str) -> str:
    """根据扩展名解析文档为纯文本。"""
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        return parse_txt(file_bytes)
    if suffix == ".docx":
        return parse_docx(file_bytes)
    raise ValueError(f"不支持的格式「{suffix}」，目前支持：.txt / .docx")


def clean_text(text: str) -> str:
    """简单清洗：统一换行、去掉首尾空白、合并过多空行。"""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    lines = [line.rstrip() for line in normalized.split("\n")]

    cleaned: list[str] = []
    blank_count = 0
    for line in lines:
        if line.strip():
            cleaned.append(line)
            blank_count = 0
        else:
            blank_count += 1
            if blank_count <= 1:
                cleaned.append("")

    return "\n".join(cleaned).strip()


JD_KEYWORDS = (
    "岗位职责",
    "任职要求",
    "岗位描述",
    "工作职责",
    "任职资格",
    "职位描述",
    "招聘",
    "职责：",
    "要求：",
)

RESUME_KEYWORDS = (
    "项目经历",
    "教育背景",
    "自我评价",
    "求职意向",
    "工作经历",
    "实习经历",
    "技能",
    "手机",
    "邮箱",
    "GitHub",
    "本科",
    "项目经验",
)


def _keyword_score(text: str, keywords: tuple[str, ...]) -> int:
    return sum(1 for keyword in keywords if keyword in text)


def detect_document_swap_hint(resume_text: str, jd_text: str) -> str | None:
    """
    检测简历/JD 是否可能上传反了。
    仅在两边都有内容时判断；返回提醒文案，无需提醒则返回 None。
    """
    resume = resume_text.strip()
    jd = jd_text.strip()
    if not resume or not jd:
        return None

    resume_jd_score = _keyword_score(resume, JD_KEYWORDS)
    resume_resume_score = _keyword_score(resume, RESUME_KEYWORDS)
    jd_jd_score = _keyword_score(jd, JD_KEYWORDS)
    jd_resume_score = _keyword_score(jd, RESUME_KEYWORDS)

    hints: list[str] = []
    if resume_jd_score >= 2 and resume_jd_score > resume_resume_score:
        hints.append("「简历内容」栏更像岗位 JD")
    if jd_resume_score >= 2 and jd_resume_score > jd_jd_score:
        hints.append("「岗位 JD」栏更像简历")

    if not hints:
        return None

    return (
        "提醒：检测到文档可能上传反了（"
        + "；".join(hints)
        + "）。分析仍会继续，但请核对输入后再参考结论。"
    )
