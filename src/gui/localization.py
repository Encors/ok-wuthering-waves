"""Optional OK-WW interface translations, independent of the executor's locale."""

import gettext
import struct
from pathlib import Path

from PySide6.QtCore import QEvent, QTranslator

from ok import Logger, get_path_relative_to_exe
from ok.ui.qt.common.config import cfg

logger = Logger.get_logger(__name__)


class RussianTranslator(QTranslator):
    def __init__(self, application, directory=None):
        super().__init__()
        self.application = application
        self.installed = False
        if directory is None:
            # Keep ok-script's Auto locale from loading the optional MO on Russian Windows.
            directory = Path(get_path_relative_to_exe('i18n')) / 'ru_RU@interface'
        mo = directory / 'LC_MESSAGES' / 'ok.mo'
        try:
            with mo.open('rb') as stream:
                self.catalog = gettext.GNUTranslations(stream)
        except (OSError, ValueError, LookupError, struct.error) as error:
            logger.warning(f'Could not load {mo}: {error}')
            self.catalog = gettext.NullTranslations()
        qm = directory / 'qt' / 'ru_RU.qm'
        if not self.load(str(qm)):
            logger.warning(f'Could not load {qm}. Using gettext and the default Qt translations.')

    def isEmpty(self):
        # Qt must accept the gettext translator even when the optional QM is missing.
        return False

    def translate(self, context, source, disambiguation=None, n=-1):
        if context == 'app' and source:
            text = self.catalog.gettext(source)
            if text and text != source:
                return text
        # A null translation lets Qt continue looking in the framework's catalogs.
        return super().translate(context, source, disambiguation, n) or None

    def install(self):
        if self.installed:
            return
        self.installed = self.application.installTranslator(self)
        if self.installed:
            cfg.language_changed.connect(self._watch_language_change)
            self.application.aboutToQuit.connect(self.remove)

    def remove(self):
        if not self.installed:
            return
        self.application.removeEventFilter(self)
        cfg.language_changed.disconnect(self._watch_language_change)
        self.application.aboutToQuit.disconnect(self.remove)
        self.application.removeTranslator(self)
        self.installed = False

    def _watch_language_change(self):
        # ok-script replaces its translator just before constructing the new window.
        self.application.installEventFilter(self)

    def eventFilter(self, watched, event):
        if watched is self.application and event.type() == QEvent.LanguageChange:
            # Qt searches last installed first. Ignore our own LanguageChange events.
            self.application.removeEventFilter(self)
            self.application.removeTranslator(self)
            self.application.installTranslator(self)
            self.application.installEventFilter(self)
        return False

    def window_created(self):
        self.application.removeEventFilter(self)
