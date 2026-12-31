"""运行：python3 -m unittest discover tests"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "scripts"))
from check import check  # noqa: E402

T = "|{}|\n|---|---|\n"


class CheckTest(unittest.TestCase):
    def has(self, word, *args):
        self.assertTrue(any(word in x for x in check(*args)), check(*args))

    def clean(self, *args):
        self.assertEqual(check(*args), [])

    def test_empty_owner(self):
        self.has("缺少负责人", T.format("任务|负责人") + "|验收||")
        self.has("缺少负责人", T.format("负责人|任务") + "||验收|")
        self.clean(T.format("任务|负责人") + "|验收|测试|")

    def test_empty_heading(self):
        self.has("空标题", "<title>方案</title><h1>背景</h1><h1>目标</h1><p>内容</p>")
        self.has("空标题", "# 方案\n\n## 背景\n\n## 目标\n内容")
        self.has("空标题", "# 方案\n\n## 示例\n```html\n<p>a</p>\n```\n\n## 背景\n\n## 目标\n内容")
        self.clean("<title>方案</title><h1>待办</h1><checkbox done=\"false\">验收</checkbox>")
        self.clean("# 方案\n\n## 背景\n内容")

    def test_bold(self):
        self.has("一段加粗 3 处", "<ul><li><b>一</b>、<b>二</b>、<b>三</b></li></ul>")
        self.has("一段加粗 3 处", "**一**和\n**二**和\n**三**")
        self.clean("- **一**\n- **二**")

    def test_bold_density_ignores_table(self):
        body = "**一**和**二**\n\n**三**和**四**\n\n"
        table = T.format("项|值") + "".join(f"|{'甲' * 40}|{'乙' * 40}|\n" for _ in range(12))
        self.has("正文加粗共 4 处", body)
        self.has("正文加粗共 4 处", body + table)

    def test_vague(self):
        self.has("占位", "负责人为 XX")
        self.has("占位", "交互同线上")
        self.clean("提供 XXL 码，日期格式为 MM/DD。")
        self.clean("说明\n```\nTODO\n```")

    def test_size(self):
        md = "# 方案\n\n## 背景\n**内容**说明\n\n|项|值|\n|---|---|\n|甲|1|"
        xml = "<title>方案</title><h1>背景</h1><p><b>内容</b>说明</p><table><tr><th>项</th><th>值</th></tr><tr><td>甲</td><td>1</td></tr></table>"
        self.clean(xml, md)
        self.clean(md, xml)
        self.has("篇幅为原文", md + "\n\n补充一段新内容", md)


if __name__ == "__main__":
    unittest.main()
