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

def computeFieldsAndPositions(soup, stemmer: Stemmer, tokens: list[str]) -> dict[str, dict[str, int]]:
    token_map = {}
    important_fields = ['title', 'h1', 'h2', 'h3', 'b', 'strong', 'i', 'em', 'mark', 'ins', 'li', 'ol', 'ul', 'p', 'a']

    # enumerate tokens to get the positions of each token
    for pos, token in enumerate(tokens):
        stemmed_token = stemmer.stem(token)
        # checking if token is in any imp fields
        if stemmed_token not in token_map:
            token_map[stemmed_token] = {"fields": {}, "positions": []}
        token_map[stemmed_token]["positions"].append(pos)

    # checking if token is in any imp fields 
    for field in important_fields:
        for field_text in soup.find_all(field): # find all tags of the field type
            field_tokens = [stemmer.stem(token) for token in tokenize(field_text.get_text())] # convert raw tag text into stemmed tokens 
            for token in field_tokens: 
                if token in token_map: # safe guard, shouldn't happen!
                    token_map[token]["fields"][field] = token_map[token]["fields"].get(field, 0) + 1

    # return a dictionary where the key is the token and the value is a dictionary of fields where the num of token appears and the positions where the token appears
    return token_map

"""
The function runs in O(n) time, where n is the number of key value pairs 
in the dictionary. It loops through each pair once to print out
its contents. 
"""
def print_map(map : dict[str, int]) -> None :
    for token, freq in map.items():
        print(token + "\t" + str(freq))