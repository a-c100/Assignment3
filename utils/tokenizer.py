from pathlib import Path
import string

from utils.stemming import Stemmer 
from utils.constants import FIELD_BOOSTS

class TokenInfo():
    """
    stores a tokens field map and positions in a document 
    """
    def __init__(self):
        """ initializes the TokenInfo object with an empty field map and positions list """
        self.field_map = {} # field_name : count
        self.positions = [] # list of positions where token appears in document

    @ property 
    def count(self):
        """ returns the number of times the token appears in the document """
        return len(self.positions)

    def insert_field(self, field_name: str):
        """ insert a field name into it's field map, then increment count of token in that field. if there isn't one, returns 0 but initializes to 1. """
        self.field_map[field_name] = self.field_map.get(field_name, 0) + 1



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
    # return text.lower().translate(translator).split()
    return [word for word in text.lower().translate(translator).split() if is_clean_token(word)]


def is_clean_token(word):
    digit_count = sum(c.isdigit() for c in word)
    len_word = len(word)

    if digit_count == len_word:
        return valid_year(int(word))
    else:
        return digit_count == 0 or (digit_count < 5 and digit_count == 0.5*len_word)
    # boo = digit_count < 5 and ((len_word- digit_count==0 and valid_year(int(word))) or len_word- digit_count >= 0.5*len_word)
    # return boo

def valid_year(num):
    return num<2100 and num > 1800


def computeTokenInfo(soup, stemmer: Stemmer, tokens: list[str]) -> dict[str, TokenInfo]:
    token_map = {}

    # enumerate tokens to get the positions of each token -> for this part i am only adding the positions of the stemmed tokens
    for pos, token in enumerate(tokens):
        stemmed_token = stemmer.stem(token)

        if stemmed_token not in token_map:
            token_map[stemmed_token] = TokenInfo() # using a token info object to store field map and positions
        token_map[stemmed_token].positions.append(pos) 

    # only going through important fields where we'll add the token to the field map and set the count of the token in that field
    for field in FIELD_BOOSTS:
        for field_text in soup.find_all(field): # find all tags of the field type
            field_tokens = [stemmer.stem(token) for token in tokenize(field_text.get_text())] # convert raw tag text into stemmed tokens 

            for token in field_tokens: 
                if token in token_map: # safe guard, all tokens should be in dict!
                    token_map[token].insert_field(field) # 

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

