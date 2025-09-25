Steps to extract and manage translations (Flask-Babel / pybabel)

1. Install requirements (use virtualenv / venv):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install Babel
```

2. Extract messages to a POT file:

```powershell
pybabel extract -F babel.cfg -k _ -o messages.pot .
```

3. Initialize each language (example for Tamil `ta`):

```powershell
pybabel init -i messages.pot -d translations -l ta
```

Repeat for languages: `hi`, `ta`, `bn`, `gu`, `kn`, `ml`, `mr`, `or`, `pa`, `te`, `as`.

4. Edit the `.po` files in `translations/<lang>/LC_MESSAGES/messages.po` and provide translations.

5. Compile translations:

```powershell
pybabel compile -d translations
```

6. Restart Flask and test with `?lang=ta` or by selecting language from the UI.

Notes:
- Create a `babel.cfg` with the following content to extract messages from templates and python files:

```
[python: **.py]
[jinja2: **/templates/**.html]
extensions=jinja2.ext.autoescape,jinja2.ext.with_
```

- If you don't have `pybabel` installed, run `pip install Babel`.
