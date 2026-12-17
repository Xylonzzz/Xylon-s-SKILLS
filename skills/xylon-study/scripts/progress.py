"""Count only unique syllabus points in an xylon-study Markdown record."""
import argparse
from decimal import Decimal, ROUND_HALF_UP
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

FIELDS = ["编号", "章或模块", "可完成的动作", "状态", "依据或证据"]
ACTIVE = {"未学", "进行中", "暂缓", "完成"}
ALL_STATES = ACTIVE | {"排除", "待确认"}


def region(text, name):
    markers = ["<!-- xylon:" + name + ":" + end + " -->" for end in ("start", "end")]
    if any(text.count(m) != 1 for m in markers):
        raise ValueError(f"缺少或重复的 {name} 标记，请保留原文。")
    left, right = (text.index(m) for m in markers)
    begin = left + len(markers[0])
    if (begin >= right or text[left - 1:left] not in ("", "\n")
            or text[begin:begin+1] not in ("\r", "\n")
            or text[right - 1] != "\n"
            or text[right+len(markers[1]):right+len(markers[1])+1] not in ("", "\n", "\r")):
        raise ValueError(f"{name} 标记必须独占一行，且开头在结尾之前。")
    return begin, right


def cells(line):
    if not (line.startswith("|") and line.endswith("|")):
        raise ValueError("知识点清单须为 Markdown 表格，表头和每行首尾都需要竖线。")
    return [c.strip() for c in line[1:-1].split("|")]


def inspect(text):
    left, right = region(text, "summary")
    first, last = region(text, "points")
    if right > first or first > last:
        raise ValueError("模板的进度区应在清单区前方，两区不能交叉。")
    lines = [s.strip() for s in text[first:last].splitlines() if s.strip()]
    if len(lines) < 2 or cells(lines[0]) != FIELDS:
        raise ValueError("核对清单表头与模板的五列。")
    sep = cells(lines[1])
    if len(sep) != 5 or not all(re.fullmatch(r":?-{3,}:?", x) for x in sep):
        raise ValueError("清单表头下方缺少五列分隔行。")
    seen = set()
    chapters = {}
    for line in lines[2:]:
        row = cells(line)
        if len(row) != 5 or not all(row[:4]):
            raise ValueError(f"五列不完整或必填字段为空：{line[:45]}")
        code, chapter, _, state, note = row
        if code.casefold() in seen:
            raise ValueError(f"重复知识点编号 {code}，同一编号只保留一行。")
        seen.add(code.casefold())
        if state not in ALL_STATES:
            raise ValueError(f"{code} 的状态“{state}”不在模板中。")
        if state in {"完成", "排除"} and note in ("", "—", "-"):
            raise ValueError(f"{code} 需要简记完成或排除的依据。")
        if state in ACTIVE:
            counts = chapters.setdefault(chapter, [0, 0])
            counts[0] += int(state == "完成")
            counts[1] += 1
    table = ["| 范围 | 已完成/总数 | 剩余 | 学习进度 |", "|---|---:|---:|---:|"]
    total = [sum(x[i] for x in chapters.values()) for i in (0, 1)]
    for label, (done, n) in [*chapters.items(), ("全课程", total)]:
        pct = "—"
        if n:
            number = (Decimal(done * 100) / n).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            pct = format(number, "f").rstrip("0").rstrip(".") + "%"
        table.append(f"| {label} | {done}/{n} | {n-done} | {pct} |")
    return left, right, "\n".join(table)


def update(path, sync=False):
    if path.suffix.lower() not in {".md", ".markdown"} or not path.is_file() or path.is_symlink():
        raise ValueError("请选择课程的普通 Markdown 文件。")
    data = path.read_bytes()
    text = data.decode("utf-8")
    left, right, table = inspect(text)
    if not sync:
        return table
    eol = "\r\n" if text[left:left+2] == "\r\n" else "\n"
    changed = (text[:left] + eol * 2 + table.replace("\n", eol) + eol * 2 + text[right:]).encode("utf-8")
    if changed == data:
        return table
    tmp = None
    try:
        with tempfile.NamedTemporaryFile("wb", dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            f.write(changed)
        tmp.chmod(stat.S_IMODE(path.stat().st_mode))
        if path.read_bytes() != data:
            raise ValueError("文件已发生其他修改，请重新读取。")
        os.replace(tmp, path)
    finally:
        if tmp is not None and tmp.exists():
            tmp.unlink()
    return table


def main():
    cli = argparse.ArgumentParser(description="按知识点核对课程覆盖进度，默认只读。")
    cli.add_argument("file", type=Path, help="使用模板的 Markdown 记录文件")
    cli.add_argument("--sync", action="store_true", help="仅更新进度标记之间的表格")
    args = cli.parse_args()
    try:
        result = update(args.file, args.sync)
    except (OSError, ValueError) as err:
        cli.error(str(err))
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
