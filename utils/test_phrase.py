import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.phrase import has_phrase, apply_phrase_weighting, phrase_terms


def check(name, actual, expected):
    result = "PASS" if actual == expected else "FAIL"
    print(f"{result} | {name:<45} Expected: {expected!s:<8} Actual: {actual}")


def positions_of(words, terms):
    return [[i for i, w in enumerate(words) if w == t] for t in terms]


doc = "the master of software engineering program at uci offers a master degree".split()

check("phrase found", has_phrase(positions_of(doc, ["master", "of", "software"])), True)
check("wrong order is not a phrase", has_phrase(positions_of(doc, ["software", "master"])), False)
check("words apart is not a phrase", has_phrase(positions_of(doc, ["uci", "degree"])), False)
check("missing term", has_phrase(positions_of(doc, ["master", "banana"])), False)
check("repeated term in phrase",
      has_phrase(positions_of("new york new york".split(), ["new", "york", "new"])), True)

doc1 = "machine learning is a field of study".split()
doc2 = "learning about every machine in the lab".split()
index = {}
for doc_id, words in ((1, doc1), (2, doc2)):
    for term in set(words):
        pos = [i for i, w in enumerate(words) if w == term]
        index.setdefault(term, []).append([doc_id, len(pos), {}, pos])

ranked = apply_phrase_weighting([(2, 1.1), (1, 1.0)], ["machine", "learning"], index)
check("phrase match moves doc 1 to the top", ranked[0][0], 1)
check("phrase match doubles the score", ranked[0][1], 2.0)
check("no phrase keeps the score", ranked[1][1], 1.1)
check("single-word query unchanged",
      apply_phrase_weighting([(2, 1.1), (1, 1.0)], ["machine"], index), [(2, 1.1), (1, 1.0)])

check("phrase_terms keeps order and repeats", phrase_terms("New York new"), ["new", "york", "new"])
