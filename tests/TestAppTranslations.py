import gettext
import json
import os
import re
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call, patch

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

import polib
from PySide6.QtWidgets import QApplication, QLabel, QWidget
from ok import og
from ok.ui.qt.shell.connection import device_label

from config import config
from src.globals import Globals
from src.task.BaseWWTask import BaseWWTask
from src.task.RahaiBlocksTask import RahaiBlocksTask


I18N = Path(__file__).resolve().parents[1] / 'i18n'


class TestAppTranslations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_cloud_label_and_about_follow_language_on_window_rebuild(self):
        nick = config['browser']['nick']
        source = '云游戏(需要Win11并安装Chrome或Edge)'
        warning = config['about']
        device = {'device': 'browser', 'nick': nick}
        with patch.multiple(og, config={'about': warning}, app=None):
            app = Globals(None)
            self.assertEqual(str(nick), source)
            for locale, name, phrase in [('ru_RU@interface', 'Облачная игра', 'блокировке аккаунта'),
                                         ('zh_CN', '云游戏', '账号被封')]:
                og.app = SimpleNamespace(tr=gettext.translation('ok', I18N, [locale]).gettext)
                self.assertIn(name, device_label(device))
                self.assertEqual(nick, source)
                self.assertEqual(repr(nick), repr(source))
                self.assertEqual(json.loads(json.dumps(device))['nick'], source)
                self.assertIn('成功', device_label({'device': 'browser', 'nick': '成功'}))
                window = SimpleNamespace(about_tab=QWidget())
                label = QLabel(warning, window.about_tab)
                app.on_show_main_window(window)
                self.assertIn(phrase, label.text())
                self.assertTrue(label.text().startswith(og.app.tr(warning)))
                self.assertIn('Releases русского форка', label.text())
                self.assertEqual(re.findall(r'<[^>]+>|\n', og.app.tr(warning)), re.findall(r'<[^>]+>|\n', warning))
                self.assertEqual(og.config['about'], warning)

    def test_compiled_catalogs_match_po(self):
        for path in I18N.glob('*/LC_MESSAGES/ok.po'):
            with self.subTest(locale=path.parents[1].name):
                po = polib.pofile(str(path), check_for_duplicates=True)
                self.assertEqual(path.with_suffix('.mo').read_bytes(), po.to_binary())
                for key in (config['about'], config['browser']['nick'], 'wait main esc={esc}',
                            '上次运行：{label}\n结束时间：{stamp}\n{message}'):
                    self.assertTrue(po.find(key).translated())

    def test_progress_and_completion_translate_before_formatting(self):
        task = Mock(tr=gettext.translation('ok', I18N, ['ru_RU@interface']).gettext, logged_in=True)
        BaseWWTask.ensure_main(task, esc=False)
        self.assertEqual(task.info_set.call_args_list, [
            call('current task', 'Ожидание основного экрана (Esc: False)'),
            call('current task', 'На основном экране (Esc: False)'),
        ])

        task._first_page.return_value = []
        task._scroll_stages.return_value = ([], False)
        with patch('src.task.RahaiBlocksTask.canonical_frame'), patch('src.task.RahaiBlocksTask.PynputInteraction'):
            RahaiBlocksTask.run(task)
        task.log_info.assert_called_once_with(
            'Пройдено уровней сложности: 0. Проверены все открытые этапы.', notify=True)
