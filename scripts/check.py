#!/usr/bin/env python3
"""检查飞书文档草稿的格式问题。用法：python3 check.py <草稿> [原文]，支持 Markdown 和飞书 XML"""
import html
import re
import sys

CELL, PARA, BOLD, BOLD_LEN, DENSITY = 80, 200, 2, 20, 5
VAGUE = r"同线上|以设计稿为准|以 ?UI ?为准|待补充|待讨论|TBD|TODO|X{2,}|MM/DD"
BOLDS = r"<b>.*?</b>|\*\*[^*]+\*\*"
OWNER = r"负责人|跟进人|截止|完成时间|日期"


def plain(s):
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", re.sub(r"<[^>]+>", "", s))
    return html.unescape(s.replace("**", "")).strip()


def parse(text):
    """返回 (标题, 段落, 表格)；表格为二维文字列表。"""
    heads, paras, tables = [], [], []
    if re.search(r"<(p|h1|table)\b", text):
        for t in re.findall(r"<table\b.*?</table>", text, re.S):
            rows = re.findall(r"<tr\b.*?</tr>", t, re.S)
            tables.append([[plain(c) for c in re.findall(r"<t[dh]\b.*?</t[dh]>", r, re.S)] for r in rows])
        body = re.sub(r"<table\b.*?</table>", "<hr/>", text, flags=re.S)
        for m in re.finditer(r"<(h[1-6]|p|li)\b[^>]*>(.*?)</\1>|<(hr|img|ul|ol|pre|whiteboard|html5-block|sheet|bitable|callout|grid)\b", body, re.S):
            tag = m[1] or "other"
            if tag[0] == "h" and tag != "hr":
                heads.append([int(tag[1]), plain(m[2]), False])
            else:
                if heads and (tag == "other" or plain(m[2]) or "<" in m[2]):
                    heads[-1][2] = True
                if tag == "p":
                    paras.append(m[2])
    else:
        text = re.sub(r"```.*?```", "代码块", text, flags=re.S)
        for line in text.splitlines():
            line = line.strip()
            h = re.match(r"(#{1,6})\s+(.*)", line)
            if h:
                heads.append([len(h[1]), plain(h[2]), False])
                tables.append([])
            elif line.startswith("|"):
                if heads:
                    heads[-1][2] = True
                if not re.fullmatch(r"[|\s:-]+", line):
                    (tables or tables.append([]) or tables)[-1].append([plain(c) for c in line.strip("|").split("|")])
            elif line:
                if heads:
                    heads[-1][2] = True
                paras.append(line)
                tables.append([])
    return heads, paras, [t for t in tables if t]


def check(text, source=""):
    out = []
    heads, paras, tables = parse(text)
    for i, (lv, name, filled) in enumerate(heads):
        child = i + 1 < len(heads) and heads[i + 1][0] > lv
        if not filled and not child and i:
            out.append(f"空标题：「{name}」下没有内容")
    for n, t in enumerate(tables, 1):
        for row in t[1:]:
            for c in row:
                if len(c) > CELL:
                    out.append(f"表格 {n} 单元格 {len(c)} 字，建议移到正文：「{c[:20]}…」")
            for name, c in zip(t[0], row):
                if re.search(OWNER, name) and c in ("", "-", "—", "待定", "＿"):
                    out.append(f"表格 {n}「{row[0][:16]}」缺少{name}")
    for x in paras:
        t = plain(x)
        if len(t) > PARA:
            out.append(f"段落 {len(t)} 字，建议拆分：「{t[:20]}…」")
        marks = [plain(b) for b in re.findall(BOLDS, x)]
        if len(marks) > BOLD:
            out.append(f"一段加粗 {len(marks)} 处，超过 {BOLD} 处：「{t[:20]}…」")
        for b in marks:
            if len(b) > BOLD_LEN:
                out.append(f"加粗 {len(b)} 字，建议只标关键词或数字：「{b[:20]}…」")
    size, total = len(plain(text)), sum(len(re.findall(BOLDS, x)) for x in paras)
    if total > max(3, size / 1000 * DENSITY):
        out.append(f"正文加粗共 {total} 处，建议不超过 {max(3, int(size / 1000 * DENSITY))} 处")
    if source and size > len(plain(source)):
        out.append(f"篇幅为原文的 {size / max(1, len(plain(source))):.0%}，请先删减；确需补充事实的除外")
    if re.search(r"<del\b|~~[^~]+~~", text):
        out.append("存在删除线，旧内容应直接删除")
    for w in sorted(set(re.findall(VAGUE, plain(text)))):
        out.append(f"含糊或占位文字：「{w}」")
    return out


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    found = check(*(open(f, encoding="utf-8").read() for f in sys.argv[1:]))
    print("\n".join(f"{i}. {x}" for i, x in enumerate(found, 1)) or "没有发现格式问题")
    sys.exit(1 if found else 0)
