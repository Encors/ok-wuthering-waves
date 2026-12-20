import os
import runpy
import subprocess
import sys
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch

import yaml

from scripts import ru_i18n as ru


class TestRussianCatalogs(unittest.TestCase):
    def test_inherited_launcher_state_is_ignored_before_import(self):
        env = dict(os.environ, PYAPPIFY_REPO_PATH=str(ru.ROOT.parent), PYAPPIFY_APP_VERSION='foreign',
                   PYAPPIFY_PACKAGE_DIR=str(ru.ROOT.parent), PYAPPIFY_UPGRADEABLE='1')
        subprocess.run([sys.executable, '-B', '-c',
                        'import config, os, pyappify; from pathlib import Path; '
                        'assert Path(os.environ["PYAPPIFY_REPO_PATH"]) == Path.cwd(); '
                        'assert "PYAPPIFY_PACKAGE_DIR" not in os.environ; '
                        'assert pyappify.app_version != "foreign" and not pyappify.pyappify_upgradeable'],
                       cwd=ru.ROOT, env=env, check=True)

    def test_launch_from_another_install_uses_fork_directory(self):
        for entry in ('main.py', 'main_debug.py', 'main_web.py', 'main_web_debug.py'):
            with self.subTest(entry=entry), chdir(ru.ROOT.parent), patch('config.config', {}), patch('ok.OK'):
                runpy.run_path(str(ru.ROOT / entry), run_name='__main__')
                self.assertEqual(Path.cwd(), ru.ROOT)

    def test_qt_context_change_keeps_previous_translation(self):
        old = ('A', 'Start', '')
        new = ('B', 'Start', '')
        rows = list(ru.review({old: '开始'}, {new: '开始'}, {old: 'Начать'}, {}))
        self.assertEqual([r['reasons'] for r in rows], [['removed'], ['new', 'translate']])
        self.assertEqual(rows[0]['ru'], 'Начать')

    def test_dependency_mismatch_blocks_sync(self):
        with patch.object(ru, 'version', return_value='0.0.0'), patch.object(sys, 'argv', ['ru_i18n', 'sync']):
            with self.assertRaisesRegex(SystemExit, 'requirements.txt'):
                ru.main()

    def test_invalid_and_duplicate_catalogs(self):
        with tempfile.TemporaryDirectory() as folder:
            po = Path(folder) / 'ok.po'
            ts = Path(folder) / 'ru.ts'
            for text in ('broken', 'msgid "x"\nmsgstr "A"\n\nmsgid "x"\nmsgstr "B"\n'):
                po.write_text(text, encoding='utf8')
                with self.assertRaises((OSError, ValueError)):
                    ru.read_po(po)
            message = '<message><source>X</source><translation>Y</translation></message>'
            with patch.object(ru, 'TS', ts):
                for text in ('<TS', '<TS language="ru_RU"><context><name>A</name>' + message * 2 + '</context></TS>'):
                    ts.write_text(text, encoding='utf8')
                    with self.assertRaises((ValueError, ru.ET.ParseError)):
                        ru.read_ts()

    def test_compiler_failure_preserves_binaries(self):
        with tempfile.TemporaryDirectory() as folder:
            ts, po = Path(folder) / 'ru.ts', Path(folder) / 'ok.po'
            binaries = [ts.with_suffix('.qm'), po.with_suffix('.mo')]
            for path in binaries:
                path.write_bytes(b'previous')
            with patch.multiple(ru, TS=ts, PO=po), patch.object(ru.shutil, 'which', return_value=sys.executable), \
                    patch.object(subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'lrelease')):
                with self.assertRaises(subprocess.CalledProcessError):
                    ru.compile_catalogs(ru.polib.POFile(), {})
            self.assertEqual([p.read_bytes() for p in binaries], [b'previous'] * 2)

    def test_review(self):
        old = {('Echo',): '旧', ('Gone',): None}
        current = {('Echo',): '声骸', ('Widget', 'New', 'hint'): None, ('Count {n}',): None, ('Gone',): False}
        translations = {('Echo',): 'Эхо', ('Gone',): 'Было', ('Count {n}',): 'Количество'}
        rows = {r['key']: r for r in ru.review(old, current, translations, {('Echo',): 'К ревью'})}
        self.assertEqual(rows['Echo',]['reasons'], ['changed', 'review'])
        self.assertIn(['声骸', 'Echo', 'эхо'], rows['Echo',]['glossary'])
        self.assertEqual(rows['Gone',]['reasons'], ['removed'])
        self.assertEqual(rows['Widget', 'New', 'hint']['reasons'], ['new', 'translate'])
        self.assertIn('placeholders', rows['Count {n}',]['reasons'])

    def test_sync_preserves_existing_translations_and_contexts(self):
        with tempfile.TemporaryDirectory() as folder:
            po, ts = Path(folder) / 'ok.po', Path(folder) / 'ru.ts'
            po.write_text('# note\nmsgid "Old"\nmsgstr "Было"\n', encoding='utf8')
            ts.write_text('<TS language="ru_RU"><context><name>A</name><message><source>Old</source>'
                          '<translation>Было</translation></message></context></TS>', encoding='utf8')
            sources = {('New',): '新', ('B', 'Old', 'hint'): '旧'}
            with patch.multiple(ru, PO=po, TS=ts):
                ru.sync(sources, ru.read_po(po), *ru.read_ts())
                first = po.read_bytes(), ts.read_bytes()
                ru.sync(sources, ru.read_po(po), *ru.read_ts())
                self.assertEqual(first, (po.read_bytes(), ts.read_bytes()))
                entries = ru.read_po(po)
                self.assertEqual([(e.msgid, e.msgstr) for e in entries], [('Old', 'Было'), ('New', '')])
                qt = ru.read_ts()[1]
                self.assertEqual(qt['A', 'Old', ''].text, 'Было')
                self.assertEqual(qt['B', 'Old', 'hint'].get('type'), 'unfinished')

    def test_no_upstream_launcher(self):
        manifest = yaml.safe_load((ru.ROOT / 'pyappify.yml').read_text(encoding='utf8'))
        self.assertEqual(manifest, {'name': 'ok-ww-ru', 'profiles': []})
        for entry in ('main.py', 'main_updater.py'):
            self.assertNotIn('pyappify', (ru.ROOT / entry).read_text(encoding='utf8').lower())
        for name in ('build', 'mirrorchyan_release_note', 'mirrorchyan_uploading', 'sign_exe', 'docs'):
            workflow = yaml.safe_load((ru.ROOT / f'.github/workflows/{name}.yml').read_text(encoding='utf8'))
            for job in workflow['jobs'].values():
                if not job.get('needs'):
                    self.assertEqual(job.get('if'), "github.repository == 'ok-oldking/ok-wuthering-waves'")
