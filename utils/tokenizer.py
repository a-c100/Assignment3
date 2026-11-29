from pathlib import Path
import string

from utils.stemming import Stemmer 

class TokenInfo():
    """
    stores a tokens field map and positions in a document 
    """
    def __init__(self):
        self.field_map = {} # field_name : count
        self.positions = [] # list of positions where token appears in document

    def len(self):
        return len(self.positions)



def tokenize(text) -> list[str]:
    """
    tokenize(text: str) -> list[str]
    Converts text to lowercase ASCII alphanumeric tokens.
    Returns all tokens, including duplicates.

    Time complexity: O(n), where n is the number
    of characters in the input text.
    """
    # allowing only alphanumeric chars
    allowed = string.ascii_letters + string.digits

    # creates a translation table to replace disallowed characters with spaces (doesn't do the applying yet)
    translator = str.maketrans({ 
        c: ' ' for c in set(text.lower()) if c not in allowed
    })

    # translates the text to lowercase, applies the rules, removes white spaces then returns 
    return text.lower().translate(translator).split()

def computeTokenInfo(soup, stemmer: Stemmer, tokens: list[str]) -> dict[str, TokenInfo]:
    token_map = {}
    important_fields = ['title', 'h1', 'h2', 'h3', 'b', 'strong', 'i', 'em', 'mark', 'ins', 'li', 'ol', 'ul', 'a']

    # enumerate tokens to get the positions of each token -> for this part i am only adding the positions of the stemmed tokens
    for pos, token in enumerate(tokens):
        stemmed_token = stemmer.stem(token)

        if stemmed_token not in token_map:
            token_map[stemmed_token] = TokenInfo() # using a token info object to store field map and positions
        token_map[stemmed_token].positions.append(pos) 

    # only going through important fields where we'll add the token to the field map and incrementing the count of the token in that field
    for field in important_fields:
        for field_text in soup.find_all(field): # find all tags of the field type
            field_tokens = [stemmer.stem(token) for token in tokenize(field_text.get_text())] # convert raw tag text into stemmed tokens 

            for token in field_tokens: 
                if token in token_map: # safe guard, all tokens should be in dict!
                    token_map[token].fields[field] = token_map[token].fields.get(field, 0) + 1

    # return dictionary where the key is the token and the value is a dictionary of fields counting how many times token appears in said field and the positions where the token appears
    return token_map


def print_map(map : dict[str, int]) -> None :
    """
    The function runs in O(n) time, where n is the number of key value pairs 
    in the dictionary. It loops through each pair once to print out
    its contents. 
    """
    for token, freq in map.items():
        print(token + "\t" + str(freq))

# def computeWordFrequencies(tokens : list[str]) -> dict[str, int] :

#     """
#     This function, computeWordFrequencies(), runs in O(n + m log m), where
#     n is the length of tokens and k is the number of unique tokens, and k <= n.
#     The for loop runs once for each token and sorting the dictionary 
#     takes O(k log k time). 

#     The function would be in its worst case if all tokens are unique, in 
#     which case k = n and the runtime would be O(n + nlogn).

#     """
#     # resulting freq map
#     result = {}

#     # add tokens to frequency map
#     for token in tokens:
#         result[token] = result.get(token, 0) + 1

#     # sort dictionary by value desc and alphabetically
#     result = dict(sorted(result.items(), key=lambda item: (-item[1], item[0])))

#     return result