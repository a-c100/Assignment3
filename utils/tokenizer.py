from pathlib import Path
import string

from utils.stemming import Stemmer

"""
tokenize(text: str) -> list[str]
Converts text to lowercase ASCII alphanumeric tokens.
Returns all tokens, including duplicates.

Time complexity: O(n), where n is the number
of characters in the input text.
"""

def tokenize(text) -> list[str]:
    # allowing only alphanumeric chars
    allowed = string.ascii_letters + string.digits

    # creates a translation table to replace disallowed characters with spaces (doesn't do the applying yet)
    translator = str.maketrans({ 
        c: ' ' for c in set(text.lower()) if c not in allowed
    })

    # translates the text to lowercase, applies the rules, removes white spaces then returns 
    return text.lower().translate(translator).split()

"""
This function, computeWordFrequencies(), runs in O(n + m log m), where
n is the length of tokens and k is the number of unique tokens, and k <= n.
The for loop runs once for each token and sorting the dictionary 
takes O(k log k time). 

The function would be in its worst case if all tokens are unique, in 
which case k = n and the runtime would be O(n + nlogn).

"""
def computeWordFrequencies(tokens : list[str]) -> dict[str, int] :
    # resulting freq map
    result = {}

    # add tokens to frequency map
    for token in tokens:
        result[token] = result.get(token, 0) + 1

    # sort dictionary by value desc and alphabetically
    result = dict(sorted(result.items(), key=lambda item: (-item[1], item[0])))

    return result

def computeFieldWeights(soup, stemmer: Stemmer) -> dict[str, int]:
    pass # placeholder for the function implementation
    # use soup to extract the relevant fields (e.g., title, headings, etc.) and apply the stemmer to each field's text.

def computePositionalWeights(tokens: list[str], stemmer: Stemmer) -> dict[str, int]:
    pass # placeholder for the function implementation
    # compute positional weights based on the position of tokens in the document.

"""
The function runs in O(n) time, where n is the number of key value pairs 
in the dictionary. It loops through each pair once to print out
its contents. 
"""
def print_map(map : dict[str, int]) -> None :
    for token, freq in map.items():
        print(token + "\t" + str(freq))