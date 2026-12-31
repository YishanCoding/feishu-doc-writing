#!/usr/bin/env python3
"""检查飞书文档草稿的格式问题。用法：python3 check.py <草稿> [原文]，支持 Markdown 和飞书 XML"""
import html
import re
import sys

CELL, PARA, BOLD, BOLD_LEN, DENSITY = 80, 200, 2, 20, 5
VAGUE = r"同线上|以设计稿为准|以 ?UI ?为准|待补充|待讨论|\bTBD\b|\bTODO\b|(?<![A-Za-z])[Xx]{2,}(?![A-Za-z])"
BOLDS = r"<b>.*?</b>|\*\*[^*]+\*\*"
OWNER = r"负责人|跟进人|截止|完成时间|日期"
BLOCK = r"hr|img|ul|ol|pre|checkbox|whiteboard|html5-block|sheet|bitable|callout|grid"


def plain(s):
    """去除格式标记，只保留可见文字。"""
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", re.sub(r"</?[A-Za-z][^>]*>", "", s))
    return html.unescape(s.replace("**", "").replace("~~", "")).strip()


def size(text):
    """可见字数：不计标记、空白和表格分隔行，使 Markdown 与 XML 可以比较。"""
    text = re.sub(r"(?m)^\s*\|[\s:|-]+\|\s*$|^\s*(#{1,6}|[-*+>]|\d+\.)\s+|^\s*```.*$", "", text)
    return len(re.sub(r"[\s|]", "", plain(text)))


def is_xml(text):
    return bool(re.search(r"<(title|p|h[1-6]|table)\b", re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S)))


def strip_code(text):
    text = re.sub(r"<(pre|whiteboard)\b.*?</\1>", r"<\1/>", text, flags=re.S)
    return re.sub(r"<code>.*?</code>|`[^`\n]*`", "代码", re.sub(r"```.*?```", "代码块", text, flags=re.S), flags=re.S)


def parse_xml(text):
    heads, paras, tables = [], [], []
    for t in re.findall(r"<table\b.*?</table>", text, re.S):
        rows = re.findall(r"<tr\b.*?</tr>", t, re.S)
        tables.append([[plain(c) for c in re.findall(r"<t[dh]\b.*?</t[dh]>", r, re.S)] for r in rows])
    body = re.sub(r"<table\b.*?</table>", "<hr/>", text, flags=re.S)
    for m in re.finditer(rf"<(h[1-6]|p|li)\b[^>]*>(.*?)</\1>|<({BLOCK})\b", body, re.S):
        tag = m[1] or "other"
        if re.fullmatch(r"h[1-6]", tag):
            heads.append([int(tag[1]), plain(m[2]), False])
            continue
        if heads and (tag == "other" or plain(m[2]) or "<" in m[2]):
            heads[-1][2] = True
        if tag in ("p", "li"):
            paras.append(m[2])
    return heads, paras, tables


def parse_md(text):
    heads, paras, tables, last = [], [], [], ""
    for line in text.splitlines():
        line = line.strip()
        h = re.match(r"(#{1,6})\s+(.*)", line)
        kind = "head" if h else "table" if line.startswith("|") else "text" if line else ""
        if h:
            heads.append([len(h[1]), plain(h[2]), False])
        elif kind and heads:
            heads[-1][2] = True
        if kind == "table" and not re.fullmatch(r"[|\s:-]*-[|\s:-]*", line):
            if last != "table":
                tables.append([])
            row = re.sub(r"\|$", "", line[1:])
            tables[-1].append([plain(c) for c in re.split(r"(?<!\\)\|", row)])
        elif kind == "text":
            if last == "text" and not re.match(r"([-*+>]|\d+\.)\s", line):
                paras[-1] += line
            else:
                paras.append(line)
        last = kind
    # 文档标题（第一个且唯一的一级标题）下可以直接接章节
    if heads and heads[0][0] == 1 and sum(h[0] == 1 for h in heads) == 1 and len(heads) > 1:
        heads[0][2] = True
    return heads, paras, tables


def check(text, source=""):
    out = []
    total_size, body = size(text), strip_code(text)
    heads, paras, tables = parse_xml(body) if is_xml(text) else parse_md(body)
    for i, (lv, name, filled) in enumerate(heads):
        if not filled and not (i + 1 < len(heads) and heads[i + 1][0] > lv):
            out.append(f"空标题：「{name}」下没有内容")
    for n, t in enumerate(tables, 1):
        for row in t[1:]:
            for c in row:
                if len(c) > CELL:
                    out.append(f"表格 {n} 单元格 {len(c)} 字，建议移到正文：「{c[:20]}…」")
            for name, c in zip(t[0], row):
                if re.search(OWNER, name) and c in ("", "-", "—", "待定", "＿"):
                    out.append(f"表格 {n}「{next(filter(None, row), '')[:16]}」缺少{name}")
    for x in paras:
        t = plain(x)
        if len(t) > PARA:
            out.append(f"段落 {len(t)} 字，建议拆分：「{t[:20]}…」")
        marks = [plain(b) for b in re.findall(BOLDS, x)]
        if len(marks) > BOLD:
            out.append(f"一段加粗 {len(marks)} 处，超过 {BOLD} 处：「{t[:20]}…」")
        out += [f"加粗 {len(b)} 字，建议只标关键词或数字：「{b[:20]}…」" for b in marks if len(b) > BOLD_LEN]
    total, limit = sum(len(re.findall(BOLDS, x)) for x in paras), max(3, int(sum(size(x) for x in paras) / 1000 * DENSITY))
    if total > limit:
        out.append(f"正文加粗共 {total} 处，建议不超过 {limit} 处")
    if source and total_size > size(source):
        out.append(f"篇幅为原文的 {total_size / max(1, size(source)):.0%}，请删去重复和无关内容；补充必要事实的除外")
    if re.search(r"<del\b|~~[^~]+~~", body):
        out.append("存在删除线，旧内容应直接删除")
    out += [f"含糊或占位文字：「{w}」" for w in sorted(set(re.findall(VAGUE, plain(body))))]
    return out


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    found = check(*(open(f, encoding="utf-8").read() for f in sys.argv[1:]))
    print("\n".join(f"{i}. {x}" for i, x in enumerate(found, 1)) or "没有发现格式问题")
    sys.exit(1 if found else 0)
