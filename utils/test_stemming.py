from utils import stemming
from utils.extract_json import process_page

def test_stemmer(word, expected):
    stemmer = stemming.Stemmer()
    actual = stemmer.stem(word)
    result = "PASS" if actual == expected else "FAIL"

    print(f"{result} | Input: {word:<18} Expected: {expected:<15} Actual: {actual}")

# examples from Lecture 13, slide 22
test_stemmer('stresses', 'stress')
test_stemmer('gaps', 'gap')
test_stemmer('gas', 'gas')
test_stemmer('ties', 'tie')
test_stemmer('cries', 'cri')
test_stemmer('falling', 'fall')
test_stemmer('stress', 'stress')
test_stemmer('agreed', 'agree')
test_stemmer('feed', 'feed')
test_stemmer('fished', 'fish')
test_stemmer('pirating', 'pirate')
test_stemmer('falling', 'fall')
test_stemmer('hoping', 'hope')

test_stemmer('decolonization', 'decolonize')

html = """
<html>
    <head>
        <title>Fish</title>
    </head>
    <body>
        <h1>Fish cat</h1>
        <p>Fish dog <b>cat fish</b></p>
    </body>
</html>
"""

page_name, token_map = process_page(html)

for token, info in token_map.items():
    print(f"Token: {token}")
    print(f"Count: {info.count}")
    print(f"Fields: {info.field_map}")
    print(f"Positions: {info.positions}")
    print()

print("Document length:",
      sum(info.count for info in token_map.values()))
