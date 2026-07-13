"""简历/JD 文档解析：将上传文件转为纯文本，供 Agent 使用。"""

from io import BytesIO
from pathlib import Path
import zipfile

SUPPORTED_EXTENSIONS = {".txt", ".docx"}
MAX_DOCUMENT_BYTES = 5 * 1024 * 1024
MAX_DOCX_UNCOMPRESSED_BYTES = 20 * 1024 * 1024


def validate_document_size(file_size: int | None) -> None:
    """Reject oversized uploads before parsing them into memory-heavy objects."""
    if file_size is not None and file_size > MAX_DOCUMENT_BYTES:
        max_mb = MAX_DOCUMENT_BYTES // (1024 * 1024)
        raise ValueError(f"文件过大，请上传不超过 {max_mb}MB 的文档")


def parse_txt(file_bytes: bytes) -> str:
    """解析纯文本，尝试常见中文编码。"""
    for encoding in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return file_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError("无法识别 txt 文件编码，请另存为 UTF-8 后重试")


def parse_docx(file_bytes: bytes) -> str:
    """解析 Word 文档，拼接段落文本。"""
    try:
        from docx import Document
    except ImportError as e:
        raise ImportError("请先安装 python-docx：pip install python-docx") from e

    try:
        with zipfile.ZipFile(BytesIO(file_bytes)) as archive:
            total_uncompressed = 0
            for info in archive.infolist():
                total_uncompressed += info.file_size
                if total_uncompressed > MAX_DOCX_UNCOMPRESSED_BYTES:
                    max_mb = MAX_DOCX_UNCOMPRESSED_BYTES // (1024 * 1024)
                    raise ValueError(f"docx 解压后过大，请上传不超过 {max_mb}MB 的文档")
    except zipfile.BadZipFile as e:
        raise ValueError("无法解析 docx 文件，请确认文件未损坏且格式正确") from e

    try:
        doc = Document(BytesIO(file_bytes))
    except Exception as e:
        raise ValueError("无法解析 docx 文件，请确认文件未损坏且格式正确") from e
    parts: list[str] = []

    for paragraph in doc.paragraphs:
        line = paragraph.text.strip()
        if line:
            parts.append(line)

    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))

    if not parts:
        raise ValueError("docx 中未提取到文字，可能是扫描件或空文档")

    return "\n".join(parts)


def load_document(file_bytes: bytes, filename: str) -> str:
    """根据扩展名解析文档为纯文本。"""
    validate_document_size(len(file_bytes))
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
