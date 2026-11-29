import hashlib
from math import log


class SimHash():
    """
    Near-duplicate detection with 64-bit SimHash fingerprints.

    Each document becomes a 64-bit fingerprint built from its weighted tokens.
    Two documents are near duplicates when their fingerprints differ in at most
    `threshold` bits (Hamming distance).

    To avoid comparing every new document against every stored fingerprint,
    each fingerprint is split into 4 parts of 16 bits, and each part is stored
    in its own lookup table. If two fingerprints differ in at most 3 bits, at
    least one of their 4 parts must be identical (pigeonhole principle), so we
    only need to compare against fingerprints that share a part with the new one.
    """

    FINGERPRINT_BITS = 64
    NUM_PARTS = 4
    PART_BITS = FINGERPRINT_BITS // NUM_PARTS  # 16 bits per part
    PART_MASK = (1 << PART_BITS) - 1

    def __init__(self, threshold: int = 1):
        # one table per fingerprint part: {16-bit part value: [(fingerprint, doc_id), ...]}
        self._fingerprints = [{} for _ in range(SimHash.NUM_PARTS)]

        # max Hamming distance to count as a near duplicate
        # must be < NUM_PARTS for the part lookup to find every match.
        # 1 was picked by testing on the ANALYST corpus: matches at distance 0-1 were real
        # duplicates (URL variants, archive pages mirroring news pages), while matches at
        # 2-3 were mostly different articles that only shared the site's header/footer.
        if threshold >= SimHash.NUM_PARTS:
            raise ValueError(f"threshold must be less than {SimHash.NUM_PARTS}")
        self._threshold = threshold

    def compare_simhash(self, tokens, doc_id=None, field_weights=None) -> bool:
        """
        Checks whether a document is a near duplicate of one already seen.
        If it is not, its fingerprint is stored so later documents are compared against it.

        Args:
            tokens (dict[str, int | TokenInfo] | list[str]): token -> frequency (or TokenInfo) map, or a plain token list
            doc_id (int | None): optional ID stored alongside the fingerprint
            field_weights (dict[str, float] | None): optional extra weight per token (see compute_simhash)

        Returns:
            bool: True if the document is a near duplicate (skip indexing it), False otherwise
        """
        current_fingerprint = self.compute_simhash(tokens, field_weights)
        parts = self._split(current_fingerprint)

        # gather candidate fingerprints that share at least one 16-bit part
        candidates = set()
        for i, part in enumerate(parts):
            for fingerprint, _ in self._fingerprints[i].get(part, ()):
                candidates.add(fingerprint)

        # near duplicate if any candidate is within the Hamming distance threshold
        for fingerprint in candidates:
            if self.hamming_distance(current_fingerprint, fingerprint) <= self._threshold:
                return True

        # not a near duplicate -> remember this fingerprint
        for i, part in enumerate(parts):
            self._fingerprints[i].setdefault(part, []).append((current_fingerprint, doc_id))
        return False

    def compute_simhash(self, tokens, field_weights=None) -> int:
        """
        Computes the 64-bit SimHash fingerprint of a document.

        Args:
            tokens (dict[str, int | TokenInfo] | list[str]): token -> frequency (or TokenInfo) map,
                or a plain token list (each occurrence in a list counts once). A token's weight is 1 + log(frequency),
                so very frequent boilerplate words don't drown out the rest of the page.
            field_weights (dict[str, float] | None): optional multiplier per token,
                e.g. to weight title/heading words more. Tokens not in it use 1.

        Returns:
            int: the fingerprint as a 64-bit integer
        """
        # turn the input into token -> frequency
        # (values can be ints, or TokenInfo objects from tokenizer.py, which have a .count)
        if isinstance(tokens, dict):
            counts = {token: getattr(value, "count", value) for token, value in tokens.items()}
        else:
            counts = {}
            for token in tokens:
                counts[token] = counts.get(token, 0) + 1

        # log-scaled frequency as the weight
        weights = {token: 1 + log(count) for token, count in counts.items() if count > 0}

        if field_weights:
            for token in weights:
                weights[token] *= field_weights.get(token, 1)

        # for each bit position, add the token's weight if its hash has a 1 there, subtract if 0
        vector = [0] * SimHash.FINGERPRINT_BITS
        for token, weight in weights.items():
            token_hash = self._hash(token)
            for bit in range(SimHash.FINGERPRINT_BITS):
                if token_hash & (1 << bit):
                    vector[bit] += weight
                else:
                    vector[bit] -= weight

        # positive sum -> bit is 1, otherwise 0
        fingerprint = 0
        for bit in range(SimHash.FINGERPRINT_BITS):
            if vector[bit] > 0:
                fingerprint |= 1 << bit
        return fingerprint

    def hamming_distance(self, fingerprint1: int, fingerprint2: int) -> int:
        """
        Returns the number of bits that differ between two fingerprints.
        """
        return bin(fingerprint1 ^ fingerprint2).count("1")

    def _hash(self, token: str) -> int:
        """
        Hashes a token to a stable 64-bit integer.
        (Python's built-in hash() changes between runs, so it can't be used here.)
        """
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        return int.from_bytes(digest, "big")

    def _split(self, fingerprint: int) -> list[int]:
        """
        Splits a 64-bit fingerprint into 4 parts of 16 bits each.
        """
        return [(fingerprint >> (i * SimHash.PART_BITS)) & SimHash.PART_MASK
                for i in range(SimHash.NUM_PARTS)]
