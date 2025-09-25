import os
from pathlib import Path
from deep_translator import GoogleTranslator
from babel.messages import pofile

LOCALES = ['hi','ta','bn','gu','kn','ml','mr','or','pa','te','as']
PO_DIR = Path('translations')

# Load messages.pot to get source msgids if needed

for lang in LOCALES:
    po_path = PO_DIR / lang / 'LC_MESSAGES' / 'messages.po'
    if not po_path.exists():
        print(f"Skipping missing {po_path}")
        continue
    print(f"Processing {po_path}")
    catalog = pofile.read_po(str(po_path))
    changed = False
    for message in catalog:
        # Only translate if msgstr is empty and msgid is present
        if message.id and (not message.string or str(message.string).strip() == ""):
            src = message.id
            try:
                translated = GoogleTranslator(source='auto', target=lang).translate(src)
            except Exception as e:
                print(f"Translate failed for {lang}: {e}")
                translated = ''
            if translated:
                message.string = translated
                changed = True
    if changed:
        with open(po_path, 'w', encoding='utf-8') as fh:
            pofile.write_po(fh, catalog)
        print(f"Updated {po_path}")
    else:
        print(f"No changes for {po_path}")
print('Done')
