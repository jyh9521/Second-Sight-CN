from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_docs import check_tree, iter_markdown


class BaselineTests(unittest.TestCase):
    def test_local_markdown_links(self):
        self.assertEqual(check_tree(ROOT)[1], [])

    def test_markdown_fences_balanced(self):
        for path in iter_markdown(ROOT):
            count = sum(line.startswith('```') for line in path.read_text(encoding='utf-8').splitlines())
            self.assertEqual(count % 2, 0, str(path))

    def test_agent_entry_point_is_compact(self):
        self.assertLessEqual(len((ROOT / 'AGENTS.md').read_text(encoding='utf-8').splitlines()), 60)

    def test_normative_documents_exist(self):
        for relative in ('docs/ACCEPTANCE.md', 'docs/DATA_CONTRACT.md', 'docs/INSTALLATION_STANDARD.md',
                         'docs/ASSET_LOCALIZATION.md', 'docs/README_STANDARD.md', 'locales/zh-CN/STYLE.md'):
            self.assertTrue((ROOT / relative).is_file(), relative)

    def test_git_ignore_preserves_shared_specs_and_synthetic_fixtures(self):
        self.assertIsNotNone(shutil.which('git'), 'Git is required for this test')
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory)
            shutil.copyfile(ROOT / '.gitignore', fixture / '.gitignore')
            env = dict(os.environ, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)
            init = subprocess.run(['git', 'init', '--quiet', '--template=', str(fixture)], capture_output=True, env=env)
            self.assertEqual(init.returncode, 0, init.stderr)
            for relative, ignored in [
                ('AGENTS.md', False), ('docs/LOCALIZATION_STANDARD.md', False),
                ('tests/fixtures/sample.bin', False), ('tests/fixtures/sample.zip', False),
                ('assets/custom_mapping.bin', False), ('locales/zh-CN/STYLE.md', False),
                ('original/game.bin', True), ('build/game.exe', True), ('work/scratch.txt', True),
                ('config.local.json', True),
            ]:
                result = subprocess.run(['git', '-C', str(fixture), '-c', f'core.excludesFile={os.devnull}',
                                         'check-ignore', '-q', '--no-index', relative], capture_output=True, env=env)
                self.assertEqual(result.returncode, 0 if ignored else 1, relative)


if __name__ == '__main__':
    unittest.main()
