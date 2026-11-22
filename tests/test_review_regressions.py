import copy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_docs import check_tree, anchors
from validate_catalog import read_catalog, validate_catalog
from locale_policies.zh_sentence_endings import analyze, full_stop_positions


def data():
    catalog = read_catalog(ROOT / 'examples/catalog.json')
    catalog['strings'] = catalog['strings'][:1]
    return catalog


class ReviewRegressions(unittest.TestCase):
    def test_empty_draft_not_empty_release(self):
        catalog = data()
        catalog['strings'] = []
        self.assertEqual(validate_catalog(catalog), [])
        self.assertTrue(validate_catalog(catalog, release=True))

    def test_locale_syntax(self):
        for locale in ('zh_CN', ' zh-CN', 'zh-CN ', 'zh--CN', 'zh/../CN', '\ud800'):
            with self.subTest(locale=repr(locale)):
                catalog = data()
                catalog['locale'] = locale
                self.assertTrue(validate_catalog(catalog))

    def test_root_metadata_surrogate(self):
        catalog = data()
        catalog['source_revision'] = '\ud800'
        self.assertTrue(validate_catalog(catalog))

    def test_markup_is_review_not_comma_exemption(self):
        for text in ('<color=255,0,0>保存成功。</color>', '[color=1,2]保存成功。', '{a,b}保存成功。', 'HP: %d。', r'保存成功\n返回。'):
            with self.subTest(text=text):
                catalog = data()
                catalog['strings'][0]['target'] = text
                self.assertTrue(any('zh_style_review' in error for error in validate_catalog(catalog, release=True)))
                self.assertEqual(list(full_stop_positions(text)), [])

    def test_ambiguous_dot_blocks_style_pass(self):
        catalog = data()
        catalog['strings'][0]['target'] = '数值为 3.'
        self.assertTrue(any('zh_style_review' in error for error in validate_catalog(catalog, release=True)))

    def test_abbreviation_dot_is_review_not_deletion(self):
        for text in ('例如 e.g.', '名称 Mr.', 'Done. Next.'):
            self.assertTrue(any(kind == 'review' for kind, _, _ in analyze(text)))
            self.assertEqual(list(full_stop_positions(text)), [])

    def test_numeric_dot_does_not_leak_comma(self):
        findings = analyze('首次成功，请重试 3. 按键返回。')
        self.assertEqual([kind for kind, _, _ in findings], ['review', 'violation'])

    def test_adjacent_ascii_period(self):
        self.assertEqual(len(list(full_stop_positions('检查完成，请继续.返回。'))), 1)

    def test_nested_exclamation_preserves_outer_sentence(self):
        self.assertEqual(analyze('请确认，选择“成功！”按钮。'), [])

    def test_inner_sentence_independent_of_outer_comma(self):
        self.assertEqual(len(list(full_stop_positions('请确认，选择“保存成功。”按钮。'))), 1)

    def test_nested_ascii_quotes(self):
        self.assertEqual(analyze('请确认，选择"成功!"按钮。'), [])

    def test_unbalanced_quote_review(self):
        self.assertTrue(any(kind == 'review' for kind, _, _ in analyze('请确认，选择“成功。')))

    def test_apostrophe_not_quote_pair(self):
        self.assertFalse(any(kind == 'review' for kind, _, _ in analyze("don't stop")))
        self.assertFalse(any(kind == 'review' for kind, _, _ in analyze('don’t stop')))

    def test_cjk_adjacent_single_quotes(self):
        self.assertEqual(analyze("请确认，选择'成功!'按钮。"), [])

    def test_multi_sentence_after_quote(self):
        self.assertEqual(len(list(full_stop_positions('请确认，选择“成功！”按钮。按键返回。'))), 1)

    def test_other_locales_not_changed(self):
        catalog = data()
        catalog['locale'] = 'en-US'
        catalog['strings'][0]['target'] = 'Done.'
        self.assertEqual(validate_catalog(catalog, release=True), [])

    def test_policy_has_no_mutations(self):
        catalog = data()
        catalog['strings'][0]['target'] = '保存成功。'
        before = copy.deepcopy(catalog)
        validate_catalog(catalog)
        self.assertEqual(catalog, before)


class DocumentationRegressions(unittest.TestCase):
    def check(self, document, extra=None):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'README.md').write_text(document, encoding='utf-8')
            for name, text in (extra or {}).items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding='utf-8')
            return check_tree(root)[1]

    def test_exact_path_case(self):
        self.assertTrue(self.check('[Guide](guide.md)', {'Guide.md': '# Guide'}))

    def test_valid_anchor(self):
        self.assertEqual(self.check('[Go](Guide.md#test-heading)', {'Guide.md': '# Test heading'}), [])

    def test_bad_anchor(self):
        self.assertTrue(self.check('[Go](Guide.md#missing)', {'Guide.md': '# Guide'}))

    def test_self_anchor(self):
        self.assertEqual(self.check('# Start\n[Go](#start)'), [])

    def test_reference_link(self):
        self.assertEqual(self.check('[Guide][g]\n\n[g]: Guide.md', {'Guide.md': '# Guide'}), [])

    def test_collapsed_reference_link(self):
        self.assertEqual(self.check('[Guide][]\n\n[Guide]: Guide.md', {'Guide.md': '# Guide'}), [])

    def test_shortcut_reference_link(self):
        self.assertEqual(self.check('[Guide]\n\n[Guide]: Guide.md', {'Guide.md': '# Guide'}), [])

    def test_undefined_reference(self):
        self.assertTrue(self.check('[Guide][g]'))

    def test_missing_image(self):
        self.assertTrue(self.check('![Screen](missing.png)'))

    def test_fenced_example_ignored(self):
        self.assertEqual(self.check('```markdown\n[Example](not-real.md)\n```'), [])

    def test_generated_docs_ignored(self):
        self.assertEqual(self.check('# Main', {'build/generated.md': '[Broken](missing.md)'}), [])

    def test_inline_code_example_ignored(self):
        self.assertEqual(self.check('Use `[Example](not-real.md)` as syntax.'), [])

    def test_heading_slug(self):
        self.assertIn('测试-title', anchors('# 测试 Title'))
        self.assertEqual(anchors('# Same\n# Same'), {'same', 'same-1'})


if __name__ == '__main__':
    unittest.main()
