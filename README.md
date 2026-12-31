<img src=".github/icon.png" alt="飞书文档撰写图标" width="96">

# 飞书文档撰写 skill

让 AI 编程助手（如 Claude Code、Codex）用规范的简体中文书面语，写出结论清晰、依据充分、图表得当的飞书文档。

适用于汇报、讲想法、方案、需求、问题说明、审阅稿、周报、规划、调研、测试报告、SOP、复盘和交接等文档，也可以评价现有文档的质量。

## 安装

将本仓库克隆到所用工具的 skill 目录，然后重新打开工具。

Claude Code：

```bash
git clone https://github.com/YishanCoding/feishu-doc-writing.git ~/.claude/skills/feishu-doc-writing
```

Codex：

```bash
git clone https://github.com/YishanCoding/feishu-doc-writing.git ~/.agents/skills/feishu-doc-writing
```

更新时，在克隆后的目录中运行 `git pull`。

如需由 AI 直接写入飞书，请先安装并登录[飞书官方命令行工具](https://github.com/larksuite/cli)。未安装时，AI 会交付 Markdown 正文，并按需附上 HTML 文件，由您自行导入飞书。

## 使用

直接说明需要撰写的内容，并提供材料。例如：

- 「根据这份会议纪要，写一篇新协作流程，发给没有参会的设计和测试同事。」
- 「把这周的数据整理成周报，沿用上周的格式。」
- 「设计师反馈这篇需求看不出重点，请优化。」
- 「评价这篇方案的质量，指出最应当先改的 3 处。」

提供的背景越具体，结果越准确。建议说明读者是谁、读者看完后需要做什么，以及是否有需要沿用的格式。

AI 可能误读材料。发送前，请核对文档中的数字、负责人和时间。

## 文件说明

| 文件 | 内容 |
|---|---|
| [SKILL.md](SKILL.md) | 七条原则、写作步骤，以及各原则下的具体规则 |
| [references/doc-types.md](references/doc-types.md) | 各类文档的论证顺序和写作要点，以及不同读者需要的详略 |
| [references/visual.md](references/visual.md) | 表格、配图、加粗、颜色、白板、HTML 块和品牌样式要求 |
| [references/review.md](references/review.md) | 文档质量的检查项、等级和修改建议的写法 |
| [scripts/check.py](scripts/check.py) | 检查草稿的格式问题，需要 Python 3；修改后运行 `python3 -m unittest discover tests` |
| [assets/](assets/) | JuJuBit 和 Tripo 的 logo |

## 反馈

使用中遇到问题，请提交 [issue](https://github.com/YishanCoding/feishu-doc-writing/issues)，并附上原始要求和不符合预期的段落。本仓库是公开的，请先删除内部数据、客户信息和内部链接。

JuJuBit 和 Tripo 的名称与 logo 归各自权利人所有，仅用于制作对应品牌的文档。
