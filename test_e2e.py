import json
from app import find_top_k, load_internships

def run_sample():
    internships = load_internships('internships.json')
    sample_profile = 'Python data analysis machine learning TensorFlow AWS SQL web development product management internship'
    results = find_top_k(internships, sample_profile, k=5)
    print('Top 5 matches for sample profile:')
    for i, r in enumerate(results, start=1):
        intern = r['internship']
        print(f"{i}. [{r['score']:.4f}] {intern.get('title')} - {intern.get('sector','')}")
        print('   ', intern.get('description','')[:200])

if __name__ == '__main__':
    run_sample()
