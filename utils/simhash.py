import hashlib
from math import log


class SimHash():
    FINGERPRINT_BITS = 64
    NUM_PARTS = 4
    PART_BITS = FINGERPRINT_BITS // NUM_PARTS
    PART_MASK = (1 << PART_BITS) - 1

    def __init__(self, threshold: int = 1):
        self._fingerprints = [{} for _ in range(SimHash.NUM_PARTS)] # dictionary, we're gonna have a set of fingerprints, the key is the fingerprint and the value is the document id -> key is split into 4 parts

        if threshold >= SimHash.NUM_PARTS:
            raise ValueError(f"threshold must be less than {SimHash.NUM_PARTS}")
        self._threshold = threshold

    def compare_simhash(self, tokens, doc_id=None, field_weights=None) -> bool:
        current_fingerprint = self.compute_simhash(tokens, field_weights)
        # split the fingerprint into 4 parts -> each part is 16 bits
        parts = self._split(current_fingerprint)

        # create a set of matching docs for that specific fingerprint
        matching_docs = set()
        # check if any parts have matches, if so -> append the doc id to the list of matching docs
        for i, part in enumerate(parts):
            for fingerprint, _ in self._fingerprints[i].get(part, ()):
                matching_docs.add(fingerprint)

        # calculate the hamming distance between the current fingerprint and the matching docs fingerprints
        # if under threshold, then consider it a near duplicate and skip indexing it, do return True, else return False
        for fingerprint in matching_docs:
            if self.hamming_distance(current_fingerprint, fingerprint) <= self._threshold:
                return True

        # append the fingerprint to the dictionary of fingerprints if it not near duplicate
        for i, part in enumerate(parts):
            self._fingerprints[i].setdefault(part, []).append((current_fingerprint, doc_id))
        return False

    def compute_simhash(self, tokens, field_weights=None) -> int:
        # make a set of features w/ weights -> weights off of phrases and fields
        # reference the other func that computes the word frequencies and use that as the weight
        if isinstance(tokens, dict):
            counts = {token: getattr(value, "count", value) for token, value in tokens.items()}
        else:
            counts = {}
            for token in tokens:
                counts[token] = counts.get(token, 0) + 1

        weights = {token: 1 + log(count) for token, count in counts.items() if count > 0}

        if field_weights:
            for token in weights:
                weights[token] *= field_weights.get(token, 1)

        # each word will get a hash value -> 64 bit hash value -> use the hashing func
        # the fingerprint will be the weighted sum of the hash values of the features -> if the sum is positive, set bit to 1, else set bit to 0
        vector = [0] * SimHash.FINGERPRINT_BITS
        for token, weight in weights.items():
            token_hash = self._hash(token)
            for bit in range(SimHash.FINGERPRINT_BITS):
                if token_hash & (1 << bit):
                    vector[bit] += weight
                else:
                    vector[bit] -= weight

        fingerprint = 0
        for bit in range(SimHash.FINGERPRINT_BITS):
            if vector[bit] > 0:
                fingerprint |= 1 << bit
        # return the fingerprint as a 64 bit integer
        return fingerprint

    def hamming_distance(self, fingerprint1: int, fingerprint2: int) -> int:
        # calculate the hamming distance between two fingerprints
        # return the hamming distance
        return bin(fingerprint1 ^ fingerprint2).count("1")

    def _hash(self, token: str) -> int:
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        return int.from_bytes(digest, "big")

    def _split(self, fingerprint: int) -> list[int]:
        return [(fingerprint >> (i * SimHash.PART_BITS)) & SimHash.PART_MASK
                for i in range(SimHash.NUM_PARTS)]
