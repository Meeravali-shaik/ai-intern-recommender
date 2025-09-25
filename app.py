# empty
import argparse
import json
import os
import sys
from typing import List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DATA_FILE = os.path.join(os.path.dirname(__file__), "internships.json")


def load_internships(path: str):
	with open(path, "r", encoding="utf-8") as f:
		return json.load(f)


def build_corpus(internships: List[dict]):
	# combine title, description and skills into a single text field
	docs = []
	for i in internships:
		skills = " ".join(i.get("skills", []))
		text = "".join([i.get("title", ""), " ", i.get("description", ""), " ", skills])
		docs.append(text)
	return docs


def find_top_k(internships: List[dict], student_text: str, k: int = 5):
	corpus = build_corpus(internships)
	vectorizer = TfidfVectorizer(stop_words="english")
	tfidf = vectorizer.fit_transform(corpus + [student_text])
	# last vector is the student
	student_vec = tfidf[-1]
	intern_vecs = tfidf[:-1]
	sims = cosine_similarity(student_vec, intern_vecs).flatten()
	top_idx = sims.argsort()[::-1][:k]
	results = []
	for idx in top_idx:
		results.append({
			"internship": internships[idx],
			"score": float(sims[idx])
		})
	return results


def main():
	parser = argparse.ArgumentParser(description="Match student profile to internships using TF-IDF + cosine similarity")
	parser.add_argument("--student", "-s", type=str, help="Student profile text (skills, interests, coursework). If omitted, reads from stdin.")
	parser.add_argument("--topk", "-k", type=int, default=5, help="Number of top internships to return")
	parser.add_argument("--data", "-d", type=str, default=DATA_FILE, help="Path to internships JSON file")

	args = parser.parse_args()

	if args.student:
		student_text = args.student
	else:
		if sys.stdin.isatty():
			print("Enter student profile text (end with Ctrl+D or an empty line):")
		student_text = sys.stdin.read().strip()
		if not student_text:
			print("No student text provided. Use --student or pipe text into the program.")
			sys.exit(1)

	internships = load_internships(args.data)
	results = find_top_k(internships, student_text, args.topk)

	for i, r in enumerate(results, start=1):
		intern = r["internship"]
		score = r["score"]
		print(f"{i}. [{score:.4f}] {intern.get('title')} (id={intern.get('id')})")
		print(f"   {intern.get('description')}")
		print()


if __name__ == "__main__":
	main()

