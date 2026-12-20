"""Maintain the optional Russian interface without editing ok-script."""
import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from importlib.metadata import version
from pathlib import Path

import polib
from PySide6.QtCore import QDir, QFile, QTranslator
from ok.ui.qt import resources  # Registers :/i18n/*.qm

ROOT = Path(__file__).resolve().parents[1]
RU = ROOT / 'i18n/ru_RU@interface'
PO = RU / 'LC_MESSAGES/ok.po'
TS = RU / 'qt/ru_RU.ts'
BASE = RU / 'sources.json'
GLOSSARY = ROOT / 'docs/development/ru-ui-glossary.md'
TOKENS = re.compile(r'\{[^{}]*\}|%L?(?:\d+|n)|%(?:\(\w+\))?[sdif]|%|<[^>]+>|\n')


def read_po(path):
    catalog = polib.pofile(str(path), check_for_duplicates=True)
    if not catalog or any(not e.msgid for e in catalog):
        raise ValueError(f'{path}: пустой или повреждённый PO')
    if any(e.msgctxt is not None or e.msgid_plural for e in catalog if not e.obsolete):
        raise ValueError(f'{path}: новый формат gettext требует поддержки в RussianTranslator')
    return catalog


def gettext_sources():
    sources = {}
    for path in sorted((ROOT / 'i18n').glob('*/LC_MESSAGES/ok.po')):
        if path == PO:
            continue
        for entry in read_po(path):
            if not entry.obsolete:
                sources.setdefault((entry.msgid,), None)
                if path.parents[1].name == 'zh_CN':
                    sources[entry.msgid,] = entry.msgstr
    if not any(sources.values()):
        raise ValueError('Нет gettext zh_CN')
    return sources


def qm_keys(data):
    # QTranslator supports lookup only. Read the uncompressed Qt message section.
    if data[:16] != bytes.fromhex('3cb86418caef9c95cd211cbf60a1bddd'):
        raise ValueError('Unknown QM header')
    pos = 16
    while pos < len(data):
        tag = data[pos]
        end = pos + 5 + int.from_bytes(data[pos + 1:pos + 5], 'big')
        if end > len(data):
            raise ValueError('Truncated QM')
        if tag == 0x69:
            pos += 5
            while pos < end:
                fields = {}
                while data[pos] != 1:
                    field = data[pos]
                    size = int.from_bytes(data[pos + 1:pos + 5], 'big')
                    pos += 5
                    if field == 3 and size == 0xffffffff:  # Qt null QString
                        size = 0
                    if field not in (3, 6, 7, 8) or field in fields or pos + size > end:
                        raise ValueError('Unsupported QM field or plural')
                    fields[field] = None if field == 3 else data[pos:pos + size].decode()
                    pos += size
                pos += 1
                yield fields[7], fields[6], fields[8]
            return
        pos = end
    raise ValueError('Missing QM messages')


def qt_sources():
    sources = {}
    for name in QDir(':/i18n').entryList(['*.qm']):
        file = QFile(':/i18n/' + name)
        translator = QTranslator()
        if not file.open(QFile.ReadOnly) or not translator.load(file.fileName()):
            raise ValueError(name)
        for key in qm_keys(bytes(file.readAll())):
            sources.setdefault(key, None)
            if name == 'zh_CN.qm':
                sources[key] = translator.translate(*key)
    if not any(sources.values()):
        raise ValueError('Нет Qt zh_CN')
    # lrelease drops the first disambiguation comment for a source.
    key = ('QCoreApplication', 'app', '')
    if key in sources:
        sources['QCoreApplication', 'app', 'Error'] = sources.pop(key)
    # The framework's extraction misses literal calls through this wrapper.
    child = Path(resources.__file__).parent / 'child_session/child_session_tab.py'
    for node in ast.walk(ast.parse(child.read_text(encoding='utf-8-sig'))):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == '_tr'
                and node.args and isinstance(node.args[0], ast.Constant)):
            sources.setdefault(('ChildSessionTab', node.args[0].value, ''), None)
    return sources


def read_ts():
    tree = ET.parse(TS, parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
    if tree.getroot().tag != 'TS' or tree.getroot().get('language') != 'ru_RU':
        raise ValueError(TS)
    entries = {}
    for context in tree.findall('context'):
        for msg in context.findall('message'):
            key = context.findtext('name'), msg.findtext('source'), msg.findtext('comment', '')
            if not key[0] or not key[1] or key in entries or msg.get('numerus') or len(msg.findall('translation')) != 1:
                raise ValueError(key)
            entries[key] = msg.find('translation')
    if not entries:
        raise ValueError(TS)
    return tree, entries


def save(path, data):
    if path.is_file() and path.read_bytes() == data:
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
    try:
        tmp.write_bytes(data)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def sync(sources, po, tree, qt):
    existing = {(e.msgid,) for e in po if not e.obsolete}
    missing = sorted(k for k in sources if len(k) == 1 and k not in existing)
    if missing:
        added = ''.join('\n' + str(polib.POEntry(msgid=key)) for key, in missing)
        save(PO, PO.read_bytes() + added.encode('utf8'))
    contexts = {c.findtext('name'): c for c in tree.findall('context')}
    missing = sorted(k for k in sources if len(k) == 3 and k not in qt)
    for name, source, comment in missing:
        if name not in contexts:
            contexts[name] = ET.SubElement(tree.getroot(), 'context')
            ET.SubElement(contexts[name], 'name').text = name
        msg = ET.SubElement(contexts[name], 'message')
        ET.SubElement(msg, 'source').text = source
        if comment:
            ET.SubElement(msg, 'comment').text = comment
        ET.SubElement(msg, 'translation', type='unfinished')
    if missing:
        ET.indent(tree, space='    ')
        save(TS, b'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE TS>\n'
             + ET.tostring(tree.getroot(), encoding='utf-8') + b'\n')


def review(old, sources, translations, notes):
    terms = []
    for line in GLOSSARY.read_text(encoding='utf8').splitlines():
        if line.startswith('|'):
            cells = [s.strip() for s in line.strip('|').split('|')]
            if len(cells) >= 3 and re.search('[一-鿿]', cells[0]):
                terms.append(cells[:3])
    for key in sorted(old.keys() | sources.keys() | translations.keys()):
        reasons = []
        if key in old and (key not in sources or (sources[key] is False and old[key] is not False)):
            reasons.append('removed')
        elif key in sources and key not in old:
            reasons.append('new')
        elif old.get(key) != sources.get(key):
            reasons.append('changed')
        ru = translations.get(key, '')
        source = key[0] if len(key) == 1 else key[1]
        if key in sources or key in translations:
            if not ru.strip():
                reasons.append('translate')
            elif sorted(TOKENS.findall(ru)) != sorted(TOKENS.findall(source)):
                reasons.append('placeholders')
        if key in notes:
            reasons.append('review')
        if reasons:
            zh = sources.get(key) or ''
            hints = [row for row in terms
                     if any(term in (zh or source) for term in row[0].split(' / '))
                     or (row[1] and row[1].lower() in source.lower())]
            yield dict(reasons=reasons, domain='gettext' if len(key) == 1 else 'qt', key=key,
                       zh_CN=zh or None, previous_zh_CN=old.get(key) or None, ru=ru,
                       glossary=hints, note=notes.get(key))


def verify_qm(path, qt):
    translator = QTranslator()
    if not translator.load(str(path)) or len(list(qm_keys(path.read_bytes()))) != len(qt):
        raise ValueError(path)
    for key, entry in qt.items():
        if translator.translate(*key) != entry.text:
            raise ValueError(f'QM не соответствует TS: {key}')


def compile_catalogs(po, qt):
    exe = shutil.which('lrelease')
    if not exe and (wrapper := shutil.which('pyside6-lrelease')):
        exe = Path(wrapper).parents[1] / 'Lib/site-packages/PySide6/lrelease.exe'
    if not exe or not Path(exe).is_file():
        raise SystemExit('Добавьте lrelease.exe в PATH')
    qm = TS.with_suffix('.qm')
    mo = po.to_binary()
    with tempfile.NamedTemporaryFile(dir=qm.parent, suffix='.qm', delete=False) as stream:
        tmp = Path(stream.name)
    try:
        subprocess.run([exe, '-nounfinished', TS, '-qm', tmp], check=True)
        verify_qm(tmp, qt)
        if not qm.exists() or tmp.read_bytes() != qm.read_bytes():
            tmp.replace(qm)
        save(PO.with_suffix('.mo'), mo)
    finally:
        tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['check', 'sync', 'build', 'accept'])
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    if args.report and (args.report.suffix.lower() != '.json' or args.report.resolve() == BASE.resolve()):
        parser.error('Укажите отдельный файл отчёта .json')
    installed = version('ok-script')
    requirements = (ROOT / 'requirements.txt').read_text()
    if not re.search(r'^ok-script(?:\[.*?\])?==' + re.escape(installed) + '$', requirements, re.M):
        raise SystemExit(f'ok-script {installed} не соответствует requirements.txt')
    sources = gettext_sources() | qt_sources()
    snapshot = json.loads(BASE.read_text(encoding='utf8'))
    old = {tuple(row[:-1]): row[-1] for row in snapshot}
    if not old or len(old) != len(snapshot):
        raise ValueError(BASE)
    po = read_po(PO)
    tree, qt = read_ts()
    # Track fork-only strings too, so accidental deletion from Russian PO is visible.
    for entry in po:
        if not entry.obsolete:
            sources.setdefault((entry.msgid,), False)
    translations = {(e.msgid,): e.msgstr if e.translated() else '' for e in po if not e.obsolete}
    translations.update({k: t.text if t is not None and not t.get('type') and t.text else ''
                         for k, t in qt.items()})
    notes = {(e.msgid,): e.tcomment for e in po if not e.obsolete and 'к ревью' in e.tcomment.lower()}
    rows = list(review(old, sources, translations, notes))
    blocking = [r for r in rows if r['reasons'] != ['review']]
    print(f'ok-script {installed}, gettext {len(po)}, Qt {len(qt)}, review {len(notes)}, blocking {len(blocking)}')
    report = json.dumps(rows, ensure_ascii=False, indent=2)
    if args.report:
        save(args.report, (report + '\n').encode('utf8'))
    elif rows:
        print(report)
    if args.command == 'sync':
        sync(sources, po, tree, qt)
        return
    if any({'translate', 'placeholders'} & set(row['reasons']) for row in rows):
        sys.exit('Неполные переводы или несовместимые подстановки')
    if args.command in ('build', 'accept'):
        compile_catalogs(po, qt)
    if PO.with_suffix('.mo').read_bytes() != po.to_binary():
        sys.exit('Пересоберите MO')
    verify_qm(TS.with_suffix('.qm'), qt)
    if args.command == 'accept':
        lines = [json.dumps([*k, sources[k]], ensure_ascii=False) for k in sorted(sources)]
        if old != sources:
            save(BASE, ('[\n' + ',\n'.join(lines) + '\n]\n').encode('utf8'))
    elif args.command == 'check' and blocking:
        sys.exit('Требуется ревью источников')


if __name__ == '__main__':
    main()
