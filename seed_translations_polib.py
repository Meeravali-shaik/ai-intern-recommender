import time
from pathlib import Path
from deep_translator import GoogleTranslator
import polib

LOCALES = ['hi','ta','bn','gu','kn','ml','mr','or','pa','te','as']
PO_DIR = Path('translations')

for lang in LOCALES:
    po_path = PO_DIR / lang / 'LC_MESSAGES' / 'messages.po'
    if not po_path.exists():
        print(f"Skipping missing {po_path}")
        continue
    print(f"Processing {po_path}")
    po = polib.pofile(str(po_path))
    updated = False
    for entry in po:
        if entry.msgid and not entry.msgstr:
            src = entry.msgid
            try:
                translated = GoogleTranslator(source='auto', target=lang).translate(src)
            except Exception as e:
                print(f"Translate failed for {lang} msgid={src[:40]}..: {e}")
                translated = ''
            if translated:
                entry.msgstr = translated
                updated = True
                time.sleep(0.2)
    if updated:
        po.save()
        print(f"Saved translations for {lang}")
    else:
        print(f"No new translations for {lang}")
print('Seeding complete')
