"""Project adoption must preserve game adapters beside reference examples."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import check_docs
import locale_policies


class BaselineRefreshTests(unittest.TestCase):
    def test_document_discovery_handles_extension_and_input_directory_case(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.MD').write_text('# Upper case\n', encoding='utf-8')
            (root / 'Guide.Md').write_text('# Mixed case\n', encoding='utf-8')
            (root / 'FUSIONFIX').mkdir()
            (root / 'FUSIONFIX' / 'private.md').write_bytes(b'\xff')
            self.assertEqual({p.name for p in check_docs.iter_markdown(root)},
                             {'README.MD', 'Guide.Md'})

    def test_current_project_docs_identify_013_and_current_atlas(self):
        formats = (ROOT / 'docs/FILE_FORMATS.md').read_text(encoding='utf-8')
        issues = (ROOT / 'docs/KNOWN_ISSUES.md').read_text(encoding='utf-8')
        technical = (ROOT / 'TECHNICAL.md').read_text(encoding='utf-8')
        self.assertIn('2048×2048', formats)
        self.assertNotIn('008 及其旧版', formats)
        self.assertIn('012/013 六张 2048×2048', issues)
        self.assertNotIn('当前完整候选已生成，身份和命令结果见[008', issues)
        self.assertNotIn('当前交付身份见[008', technical)

    def test_reference_and_game_policy_interfaces_coexist(self):
        analyzer = getattr(locale_policies, 'analyze_locale_text', None)
        self.assertTrue(callable(analyzer), 'game adapter API was lost')
        self.assertEqual(analyzer('ZH-hans', '保存完成，请继续。按键返回。'),
                         locale_policies.zh_sentence_endings.analyze('保存完成，请继续。按键返回。'))
        self.assertEqual(locale_policies.check_locale('en-US',
                         {'id': 'x', 'text_role': 'other', 'target': 'Done.'}), [])
        with self.assertRaisesRegex(ValueError, 'no sentence policy'):
            analyzer('en-US', 'Done.')

    def test_document_discovery_prunes_local_inputs_before_traversal(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.md').write_text('# Test\n', encoding='utf-8')
            for name in ('build', 'dist', 'FusionFix',
                         'ReMade With Second Sight Remastered Textures', 'NexusMods'):
                folder = root / name
                folder.mkdir()
                (folder / 'private.md').write_bytes(b'\xff')
            # A project document named like an input folder is still checked.
            (root / 'docs' / 'build').mkdir(parents=True)
            (root / 'docs' / 'build' / 'notes.md').write_text('# Notes\n', encoding='utf-8')
            scandir = os.scandir
            seen = []

            def track(path):
                seen.append(Path(path))
                return scandir(path)

            with patch('os.scandir', side_effect=track):
                paths = check_docs.iter_markdown(root)
            self.assertEqual({p.relative_to(root).as_posix() for p in paths},
                             {'README.md', 'docs/build/notes.md'})
            self.assertNotIn(root / 'build', seen)
            self.assertNotIn(root / 'FusionFix', seen)

    def test_source_control_boundaries_preserve_inputs_and_fixtures(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copyfile(ROOT / '.gitignore', root / '.gitignore')
            env = dict(os.environ, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)
            subprocess.run(['git', 'init', '-q', '--template=', str(root)], env=env, check=True)
            for name, ignored in (
                ('FusionFix/scripts/runtime.asi', True),
                ('ReMade With Second Sight Remastered Textures/textures/a.dds', True),
                ('NexusMods/input.zip', True), ('capture.DMP', True),
                ('tests/fixtures/sample.bin', False), ('tests/fixtures/sample.zip', False),
                ('assets/custom_mapping.bin', False), ('docs/README_STANDARD.md', False),
            ):
                with self.subTest(path=name):
                    result = subprocess.run(['git', '-C', str(root), '-c',
                        f'core.excludesFile={os.devnull}', 'check-ignore', '-q', '--no-index', name], env=env)
                    self.assertEqual(result.returncode, 0 if ignored else 1)

    def test_project_identity_and_historical_build_anchors_survive(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('《Second Sight》', readme)
        self.assertNotIn('no game extractor', readme)
        headings = check_docs.anchors((ROOT / 'BUILDING.md').read_text(encoding='utf-8'))
        self.assertIn('008-新增对白字幕与完整包', headings)
        self.assertIn('首轮字幕离线调查与字号候选历史', headings)
        self.assertIn('author-voice-across-project-documents',
                      (ROOT / 'AGENTS.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
