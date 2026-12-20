import gc
import gettext
import os
import re
import shutil
import tempfile
import unittest
import weakref
import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PySide6.QtCore import QTranslator
from PySide6.QtWidgets import QApplication, QLabel
from ok import App, og
from ok.core.task_manager import TaskManager
from ok.task.TaskExecutor import TaskExecutor
from ok.ui.qt.about.AboutTab import AboutTab
from ok.ui.qt.common.config import Language, cfg
from ok.ui.qt.settings.settings_page import SettingsPage
from ok.ui.qt.shell.connection import split_label
from ok.ui.qt.util.app import install_translator
from ok.ui.qt.util.pyappify_startup import is_pyappify_disabled
from ok.util.GlobalConfig import GlobalConfig, shortcut_supported
from ok.util.config import Config

from config import config, interface_config_option
from src.globals import Globals
from src.gui.localization import RussianTranslator
from scripts.ru_i18n import qt_sources


ROOT = Path(__file__).resolve().parents[1]
RU = ROOT / 'i18n' / 'ru_RU@interface'
KEY = 'OK-WW interface language'


class TestLocalization(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = QApplication.instance() or QApplication([])

    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.addCleanup(setattr, Config, 'config_folder', Config.config_folder)
        Config.config_folder = str(self.folder)
        for key in ('config', 'global_config', 'app', 'executor'):
            self.addCleanup(setattr, og, key, getattr(og, key))
        self.addCleanup(setattr, cfg, 'language', cfg.language)
        og.config = {'about': config['about'], 'gui_title': 'OK-WW', 'version': 'dev'}
        og.app = App.__new__(App)
        og.app.app = self.qt
        og.app.to_translate = None
        og.app.po_translation = None
        og.app.locale = Language.ENGLISH.value
        self.reload_config()
        og.executor = TaskExecutor.__new__(TaskExecutor)
        og.executor.global_config = og.global_config
        og.executor.scene = None
        og.executor.text_fix = {}
        og.executor.locale = og.app.locale
        og.executor.ocr_po_translation = object()

    def reload_config(self):
        og.global_config = GlobalConfig(config['global_configs'])
        self.settings = og.global_config.get_config(interface_config_option.name)

    def page(self):
        page = SettingsPage()
        self.addCleanup(page.deleteLater)
        section = next(s for s in page.sections if s.option == interface_config_option)
        return page, section.config_widget_by_key[KEY]

    def test_saved_selection_applies_to_new_widgets_after_restart(self):
        self.assertEqual(self.settings[KEY], 'Follow ok-script')
        self.assertIsNone(Globals(None).translator)
        page, editor = self.page()
        original = page.anchors[0].text()
        editor.combo_box.setCurrentIndex(1)
        self.reload_config()
        og.executor.global_config = og.global_config
        self.assertEqual(self.settings[KEY], 'Русский')
        runtime = Globals(None)
        self.addCleanup(runtime.translator.remove)
        self.qt.processEvents()
        self.assertEqual(page.anchors[0].text(), original)
        rebuilt, editor = self.page()
        self.assertEqual(rebuilt.anchors[0].text(), 'Настройки приложения')
        self.assertEqual(editor.title_label.text(), 'Язык интерфейса OK-WW')
        self.assertEqual(editor.combo_box.currentText(), 'Русский')
        self.assertEqual(editor.combo_box.itemText(0), 'Как в ok-script')
        self.assertEqual(rebuilt.language_combo.count(), len(Language))
        editor.combo_box.setCurrentIndex(0)
        runtime.translator.remove()
        self.reload_config()
        self.assertIsNone(Globals(None).translator)
        self.assertEqual(self.qt.translate('SettingTab', 'App Config'), original)

    def test_precedence_fallback_and_cleanup(self):
        base = QTranslator()
        self.assertTrue(base.load(':/i18n/zh_CN.qm'))
        self.qt.installTranslator(base)
        self.addCleanup(self.qt.removeTranslator, base)
        translator = RussianTranslator(self.qt)
        reference = weakref.ref(translator)
        try:
            for _ in range(3):
                translator.install()
                translator.install()
                self.assertEqual(og.app.tr('Info'), 'Параметр')
                self.assertEqual(og.app.tr('No game selected!'), 'Игра не выбрана!')
                self.assertEqual(self.qt.translate('MainWindow', 'Settings'), 'Настройки')
                self.assertEqual(self.qt.translate('MainWindow', 'Tasks'), 'Задачи')
                self.assertEqual(self.qt.translate('Unknown', 'Info'), 'Info')
                translator.remove()
                translator.remove()
                self.assertEqual(og.app.tr('Info'), '信息')
                self.assertEqual(self.qt.translate('MainWindow', 'Settings'), '设置')
                self.assertEqual(self.qt.translate('MainWindow', 'Tasks'), '任务')
        finally:
            translator.remove()
        del translator
        gc.collect()
        self.assertIsNone(reference())

    def test_missing_or_invalid_qm_keeps_gettext(self):
        base = QTranslator()
        self.assertTrue(base.load(':/i18n/zh_CN.qm'))
        self.qt.installTranslator(base)
        self.addCleanup(self.qt.removeTranslator, base)
        shutil.copytree(RU / 'LC_MESSAGES', self.folder / 'LC_MESSAGES')
        qm = self.folder / 'qt' / 'ru_RU.qm'
        qm.parent.mkdir()
        for data in (None, b'invalid qm'):
            if data:
                qm.write_bytes(data)
            translator = RussianTranslator(self.qt, self.folder)
            translator.install()
            try:
                self.assertEqual(og.app.tr('Multi-account configuration'), 'Настройки нескольких аккаунтов')
                self.assertEqual(self.qt.translate('MainWindow', 'Settings'), '设置')
            finally:
                translator.remove()

    def test_framework_rebuild_keeps_russian_priority(self):
        og.app.main_window = None
        cfg.language_changed.connect(og.app._on_language_changed)
        self.addCleanup(cfg.language_changed.disconnect, og.app._on_language_changed)
        self.settings[KEY] = 'Русский'
        runtime = Globals(None)
        self.addCleanup(runtime.translator.remove)
        try:
            for language in (Language.CHINESE_SIMPLIFIED, Language.JAPANESE, Language.ENGLISH, Language.AUTO):
                cfg.language = language
                cfg.language_changed.emit()
                self.qt.processEvents()
                page, _ = self.page()
                about = AboutTab(og.config, pyappify_module=SimpleNamespace(get_version_list=lambda: []))
                self.addCleanup(about.deleteLater)
                self.assertTrue(is_pyappify_disabled())
                self.assertIsNone(about.update_card)
                self.assertNotIn('update_pyappify', config)
                runtime.on_show_main_window(SimpleNamespace(about_tab=about))
                labels = [label.text() for label in about.findChildren(QLabel)]
                self.assertEqual(page.anchors[0].text(), 'Настройки приложения')
                self.assertIn('Предупреждение', labels)
                self.assertTrue(any('блокировке аккаунта' in text for text in labels))
                self.assertEqual(og.app.locale, language.value)
        finally:
            cfg.language = Language.ENGLISH
            install_translator(self.qt)

    def test_task_filter_and_ocr_follow_original_locale(self):
        names = ['CultivationTask', 'GalGameTask', 'RahaiBlocksTask', 'ChangeEchoTask', 'EnhanceEchoTask']
        specs = [('src.task.' + name, name) for name in names]
        manager = TaskManager.__new__(TaskManager)
        manager.app = og.app
        manager.scene = None
        manager.task_executor = og.executor
        for language in (Language.CHINESE_SIMPLIFIED, Language.CHINESE_TRADITIONAL, Language.ENGLISH, Language.AUTO):
            locale = language.value
            og.app.locale = og.executor.locale = locale
            before = [type(task).__name__ for task in manager.init_tasks(specs)]
            expected = {'zh_CN': names, 'zh_TW': ['EnhanceEchoTask']}.get(locale.name(), [])
            self.assertEqual(before, expected)
            ocr = og.executor.ocr_po_translation
            fixes = dict(og.executor.text_fix)
            self.settings[KEY] = 'Русский'
            runtime = Globals(None)
            try:
                self.assertEqual(og.app.tr('Multi-account configuration'), 'Настройки нескольких аккаунтов')
                self.assertIs(og.app.locale, locale)
                self.assertIs(og.executor.locale, locale)
                self.assertIs(og.executor.ocr_po_translation, ocr)
                self.assertEqual(og.executor.text_fix, fixes)
                self.assertEqual([type(task).__name__ for task in manager.init_tasks(specs)], before)
            finally:
                runtime.translator.remove()

    def test_system_russian_does_not_enable_optional_catalog(self):
        self.assertIsNone(gettext.find('ok', str(RU.parent), languages=['ru_RU', 'ru']))

    def test_release_sync_includes_both_catalogs(self):
        self.assertFalse(shortcut_supported())
        self.assertEqual(config['gui_title'], 'OK-WW RU')
        for links in config['links'].values():
            self.assertEqual(links['github'], 'https://github.com/Encors/ok-wuthering-waves')
        entries = (ROOT / 'deploy.txt').read_text(encoding='utf-8').splitlines()
        self.assertFalse({'ok-ww.exe', 'pyappify.yml'} & set(entries))
        for resource in (RU / 'LC_MESSAGES' / 'ok.mo', RU / 'qt' / 'ru_RU.qm'):
            self.assertTrue(resource.is_file())
            self.assertTrue(any(resource.is_relative_to(ROOT / entry) for entry in entries if entry))

    def test_qm_matches_finished_ts_entries(self):
        translator = QTranslator()
        self.assertTrue(translator.load(str(RU / 'qt' / 'ru_RU.qm')))
        expected = set(qt_sources())
        root = ET.parse(RU / 'qt' / 'ru_RU.ts').getroot()
        self.assertEqual((root.tag, root.get('language')), ('TS', 'ru_RU'))
        tokens = re.compile(r'\{[^{}]*\}|%L?(?:\d+|n)|%|<[^>]+>|\n')
        seen = set()
        for context in root.findall('context'):
            for message in context.findall('message'):
                key = context.findtext('name'), message.findtext('source'), message.findtext('comment', '')
                with self.subTest(key=key):
                    self.assertNotIn(key, seen)
                    seen.add(key)
                    translation = message.find('translation')
                    self.assertIsNotNone(translation)
                    self.assertIsNone(translation.get('type'))
                    self.assertTrue((translation.text or '').strip())
                    self.assertEqual(tokens.findall(key[1]), tokens.findall(translation.text))
                    self.assertEqual(translator.translate(*key), translation.text)
        self.assertFalse(expected - seen)

    def test_capture_and_interaction_labels_keep_method_names(self):
        translator = RussianTranslator(self.qt)
        for context, key in [('SelectCaptureListView', 'WGC - Fast, support HDR (not AutoHDR)'),
                             ('SelectInteractionListView', 'PostMessage')]:
            title, description = split_label(translator.translate(context, key))
            self.assertEqual(title, key.split(' - ')[0])
            self.assertTrue(description)
