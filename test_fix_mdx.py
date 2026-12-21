import importlib.util
import pathlib
import unittest


def _load_fix_mdx():
    module_path = pathlib.Path(__file__).with_name("fix-mdx.py")
    spec = importlib.util.spec_from_file_location("fix_mdx", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


fix_mdx = _load_fix_mdx()


class TestFixMdxHelpers(unittest.TestCase):
    def test_split_trailing_eol(self):
        self.assertEqual(fix_mdx._split_trailing_eol("abc\r\n"), ("abc", "\r\n"))
        self.assertEqual(fix_mdx._split_trailing_eol("abc\n"), ("abc", "\n"))
        self.assertEqual(fix_mdx._split_trailing_eol("abc"), ("abc", ""))

    def test_extract_fenced_blocks_protects_backticks_and_tildes(self):
        protected = []
        src = (
            "before\n"
            "```markdown\n"
            "> [!note] keep me\n"
            "```\n"
            "middle\n"
            "~~~~\n"
            "```\n"
            "~~~~\n"
            "after\n"
        )
        result = fix_mdx.extract_fenced_blocks(src, protected)
        self.assertEqual(len(protected), 2)
        self.assertIn("%%DOCUS_CODE_BLOCK_0%%", result)
        self.assertIn("%%DOCUS_CODE_BLOCK_1%%", result)
        self.assertNotIn("> [!note] keep me", result)
        self.assertIn("> [!note] keep me", protected[0])

    def test_convert_obsidian_callouts(self):
        src = "> [!tip] Custom Title\n> Line 1\n> Line 2\n"
        expected = ":::tip[Custom Title]\nLine 1\nLine 2\n:::\n"
        self.assertEqual(fix_mdx.convert_obsidian_callouts(src), expected)

    def test_unwrap_blockquote_admonitions(self):
        src = "> :::info\n> Translated notice\n> :::\n"
        expected = ":::info\nTranslated notice\n:::\n"
        self.assertEqual(fix_mdx.unwrap_blockquote_admonitions(src), expected)

    def test_fix_unquoted_html_attributes(self):
        src = '<img src=foo.png width=300>'
        self.assertEqual(
            fix_mdx.fix_unquoted_html_attributes(src),
            '<img src="foo.png" width="300">',
        )

    def test_fix_single_quoted_url_with_apostrophe(self):
        src = "<a href='https://example.com/it's-here' class='link'>text</a>"
        fixed = fix_mdx.fix_unquoted_html_attributes(src)
        self.assertIn('href="https://example.com/it%27s-here"', fixed)

    def test_format_last_update_yaml_escapes_quotes(self):
        out = fix_mdx._format_last_update_yaml("2026-12-21", 'Kiwi "Dev"')
        self.assertEqual(
            out,
            'last_update:\n  date: 2026-12-21\n  author: "Kiwi \\"Dev\\""',
        )


if __name__ == "__main__":
    unittest.main()
