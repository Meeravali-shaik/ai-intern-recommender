# Internship Matcher (TF-IDF + Cosine Similarity)

This small Python script matches a student's profile text (skills, coursework, interests) to internship postings using a vector space model: TF-IDF vectorization and cosine similarity.

# Internship Matcher (TF-IDF + Cosine Similarity)

This small project matches a student's profile text (skills, coursework, interests) to internship postings using a vector space model: TF-IDF vectorization and cosine similarity.

Usage (CLI):

- Install dependencies:

```powershell
pip install -r requirements.txt
```

- Run with student text via argument:

```powershell
python app.py --student "Python, machine learning, pandas, scikit-learn" --topk 5
```

- Or pipe text into the program:

```powershell
echo "I have experience with React, TypeScript, CSS" | python app.py -k 3
```

Web UI (PM Internship Portal):

- Start the Flask web app:

```powershell
python web.py
```

- Open the portal at `http://127.0.0.1:5000` in your browser.
- Paste resume text or upload a `.txt` resume and optionally check "Only Product Management roles" to filter results.

Data:
- `internships.json` contains sample internship postings. Replace or extend it with your real postings.

Next steps:
- Preprocess student/resume fields more carefully (skills extraction, lemmatization).
- Replace TF-IDF with semantic embeddings (SBERT, OpenAI) for better semantic matching.
- Add persistence (DB) and authentication for a production portal.
