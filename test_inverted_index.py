import json
import os
import tempfile
import unittest

from inverted_index import InvertedIndex
from utils.tokenizer import TokenInfo


def make_token(count, fields):
    info = TokenInfo()
    info.positions = list(range(count))
    info.field_map = fields
    return info


class PrecomputedPostingTests(unittest.TestCase):
    def test_precomputed_postings_match_legacy_query_scores(self):
        indexer = InvertedIndex()
        indexer.index_document(
            "doc-one",
            {
                "apple": make_token(2, {"title": 1, "h2": 1}),
                "banana": make_token(1, {}),
            },
        )
        indexer.index_document("doc-two", {"apple": make_token(1, {})})

        with tempfile.TemporaryDirectory() as temp_dir:
            partial_dir = os.path.join(temp_dir, "partials")
            index_dir = os.path.join(temp_dir, "index")
            indexer._write_partial(partial_dir)
            indexer._merge_partials(partial_dir, index_dir)
            indexer.download_index_to_directory(index_dir)

            with open(os.path.join(index_dir, "index.txt"), "r", encoding="utf-8") as file:
                lines = [line.rstrip("\n").split("\t", 1) for line in file]
            apple_postings = json.loads(
                next(data for term, data in lines if term == "apple")
            )
            self.assertEqual(len(apple_postings[0]), 4)
            self.assertIsInstance(apple_postings[0][1], float)
            self.assertIsInstance(apple_postings[0][2], float)

            loaded = InvertedIndex()
            self.assertTrue(loaded.load_index_attributes_from_directory(index_dir))
            loaded.load_inverted_index_terms(["apple", "banana"])
            actual = loaded.get_query_results(["apple", "banana"])

            legacy = InvertedIndex()
            legacy._docNum = 3
            legacy._docNorms = loaded._docNorms
            legacy._invertedIndex = {
                "apple": [
                    [1, 2, {"title": 1, "h2": 1}, [0, 1]],
                    [2, 1, {}, [0]],
                ],
                "banana": [[1, 1, {}, [0]]],
            }
            expected = legacy.get_query_results(["apple", "banana"])
            self.assertEqual([doc for doc, _ in actual], [doc for doc, _ in expected])
            for (_, actual_score), (_, expected_score) in zip(actual, expected):
                self.assertAlmostEqual(actual_score, expected_score)

            loaded.f.close()


if __name__ == "__main__":
    unittest.main()
