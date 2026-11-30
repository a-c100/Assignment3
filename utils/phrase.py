from utils.tokenizer import tokenize
from utils.stemming import Stemmer

# phi(q, D) in the ranking formula: score * (1 + phi), phi = PHRASE_BOOST if exact phrase else 0
PHRASE_BOOST: float = 1.0

_stemmer = Stemmer()


def phrase_terms(text: str) -> list[str]:
    # like process_query but keeps order and repeats (process_query dedupes)
    return [_stemmer.stem(token) for token in tokenize(text)]


def has_phrase(positions_per_term: list[list[int]]) -> bool:
    # positions_per_term = positions of each query term in one doc, in query order
    # if any term is missing -> False
    if not positions_per_term or any(not p for p in positions_per_term):
        return False

    # phrase starts at p if term i is at position p + i for every term i
    # start with positions of the first term, then filter using each next term
    starts = set(positions_per_term[0])
    for offset, positions in enumerate(positions_per_term[1:], start=1):
        position_set = set(positions)
        starts = {p for p in starts if p + offset in position_set}
        if not starts:
            return False
    return True


def apply_phrase_weighting(results: list[tuple[int, float]], terms: list[str],
                           index: dict[str, list]) -> list[tuple[int, float]]:
    # results = (docID, score) from get_query_results
    # index = postings for the query terms (load_inverted_index_terms only loads those)
    # skip single word queries
    if len(terms) < 2 or not results:
        return results

    # for each doc in results, get the positions of each term (posting[3])
    docs = {doc_id for doc_id, _ in results}
    positions_by_term = {}
    for term in set(terms):
        positions_by_term[term] = {posting[0]: posting[3]
                                   for posting in index.get(term, ())
                                   if posting[0] in docs}

    # if has_phrase -> score *= (1 + PHRASE_BOOST)
    reweighted = []
    for doc_id, score in results:
        positions_per_term = [positions_by_term[term].get(doc_id, []) for term in terms]
        if has_phrase(positions_per_term):
            score *= 1 + PHRASE_BOOST
        reweighted.append((doc_id, score))

    # re-sort by score
    reweighted.sort(key=lambda item: item[1], reverse=True)
    return reweighted
