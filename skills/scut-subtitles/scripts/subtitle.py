# From jbykkk/scut-courses-replay-extraction @ 512c67d (MIT, see LICENSE). Only parsing and serialization.
import math

def extract_subtitle_items(body) -> list[dict] | None:
    """从 JSON 响应中提取有效字幕列表，支持多层嵌套。"""
    if isinstance(body, list):
        if body and all(isinstance(item, dict) for item in body):
            if any("BeginSec" in item and "Text" in item for item in body):
                return body
        for item in body:
            if isinstance(item, (dict, list)):
                inner = extract_subtitle_items(item)
                if inner:
                    return inner
        return None
    if isinstance(body, dict):
        for key in ("all_content", "data", "result", "list", "rows"):
            value = body.get(key)
            if isinstance(value, (dict, list)):
                inner = extract_subtitle_items(value)
                if inner:
                    return inner
    return None


def format_time(seconds: float) -> str:
    seconds = float(seconds)
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError("字幕时间必须是有限的非负数")
    h = int(seconds) // 3600
    m = (int(seconds) % 3600) // 60
    s = int(seconds) % 60
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _subtitle_text(item: object) -> str:
    if not isinstance(item, dict):
        return ""
    raw_text = item.get("Text", "")
    return raw_text.strip() if isinstance(raw_text, str) else ""


def _finite_number(value: object) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, str) and not value.strip():
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _timed_subtitle(item: object) -> tuple[str, float, float] | None:
    text = _subtitle_text(item)
    if not text or not isinstance(item, dict) or "BeginSec" not in item:
        return None
    begin = _finite_number(item["BeginSec"])
    if begin is None or begin < 0:
        return None
    raw_end = item.get("EndSec")
    end = begin + 5 if raw_end is None else _finite_number(raw_end)
    if end is None or end < begin:
        return None
    return text, begin, end


def json_to_srt(subtitle_json: list[dict]) -> str:
    lines = []
    for item in subtitle_json:
        normalized = _timed_subtitle(item)
        if normalized is None:
            continue
        text, begin, end = normalized
        lines.append(str(len(lines) // 4 + 1))
        lines.append(f"{format_time(begin)} --> {format_time(end)}")
        lines.append(text)
        lines.append("")

    return "\n".join(lines).rstrip("\n")


def json_to_text(subtitle_json: list[dict]) -> str:
    return "\n".join(text for item in subtitle_json if (text := _subtitle_text(item)))


