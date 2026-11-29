import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from simhash import SimHash
from utils.tokenizer import TokenInfo

def check(name, actual, expected):
    result = "PASS" if actual == expected else "FAIL"
    print(f"{result} | {name:<45} Expected: {expected!s:<6} Actual: {actual}")

base = {"cristina": 5, "lopes": 4, "professor": 3, "informatics": 3, "software": 2,
        "engineering": 2, "research": 2, "uci": 2, "ics": 1, "code": 1,
        "clone": 1, "detection": 1, "mondego": 1, "lab": 1, "students": 1}

sh = SimHash()
fp = sh.compute_simhash(base)
check("same input gives same fingerprint", sh.compute_simhash(base), fp)
check("fingerprint fits in 64 bits", fp < 2**64, True)
check("dict and list input agree",
      sh.compute_simhash([t for t, c in base.items() for _ in range(c)]), fp)

check("hamming(0b1011, 0b0010)", sh.hamming_distance(0b1011, 0b0010), 2)
check("hamming(x, x)", sh.hamming_distance(fp, fp), 0)

sh = SimHash()
check("first document is not a duplicate", sh.compare_simhash(base, doc_id=1), False)
check("exact copy is a duplicate", sh.compare_simhash(dict(base), doc_id=2), True)

page = {f"word{i}": (i % 7) + 1 for i in range(300)}
sh.compare_simhash(page, doc_id=10)
near = dict(page)
near["footer"] = 1
print(f"     near-copy distance: {sh.hamming_distance(sh.compute_simhash(page), sh.compute_simhash(near))}")
check("near copy (one extra token) is a duplicate", sh.compare_simhash(near, doc_id=3), True)

different = {"machine": 5, "learning": 4, "neural": 3, "network": 3, "dataset": 2,
             "training": 2, "model": 2, "gradient": 2, "loss": 1, "epoch": 1}
check("unrelated document is not a duplicate", sh.compare_simhash(different, doc_id=4), False)
check("unrelated document now stored", sh.compare_simhash(different, doc_id=5), True)

check("field weights change fingerprint",
      SimHash().compute_simhash(base, {"code": 50}) != SimHash().compute_simhash(base), True)

info_map = {}
for token, count in base.items():
    info_map[token] = TokenInfo()
    info_map[token].positions = list(range(count))
check("TokenInfo map matches count map",
      SimHash().compute_simhash(info_map), SimHash().compute_simhash(base))
