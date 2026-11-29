from utils.tokenizer import tokenize
from utils.stemming import Stemmer

# score multiplier for docs that contain the exact phrase (tune later)
PHRASE_BOOST: float = 2.0

_stemmer = Stemmer()


def phrase_terms(text: str) -> list[str]:
    # like process_query but keeps order and repeats (process_query dedupes)
    return [_stemmer.stem(token) for token in tokenize(text)]


def has_phrase(positions_per_term: list[list[int]]) -> bool:
    # positions_per_term = positions of each query term in one doc, in query order
    # if any term is missing -> False
    # phrase starts at p if term i is at position p + i for every term i
    # start with positions of the first term, then filter using each next term
    # TODO
    return False


def apply_phrase_weighting(results: list[tuple[int, float]], terms: list[str],
                           index: dict[str, list]) -> list[tuple[int, float]]:
    # results = (docID, score) from get_query_results
    # skip single word queries
    # for each doc in results, get the positions of each term (posting[3])
    # if has_phrase -> score *= PHRASE_BOOST
    # re-sort by score
    # TODO: index won't be fully in memory after alex's change, get postings for the terms instead
    return results
