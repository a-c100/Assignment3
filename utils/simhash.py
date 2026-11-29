import hashlib

class SimHash():
    def __init__(self):
        self._fingerprints = [{}, {}, {}, {}] # dictionary, we're gonna have a set of fingerprints, the key is the fingerprint and the value is the document id -> key is split into 4 parts
        pass

    def compare_simhash(self, tokens):
        # current fingerprint = self.compute_simhash(tokens)
        current_fingerprint = self.compute_simhash(tokens)
        # split the fingerprint into 4 parts -> each part is 16 bits 
        # create a set of matching docs for that specific fingerprint 
        matching_docs = set()
        # split the fingerprint into 4 parts -> each part is 16 bits 
        # check if any parts have matches, if so -> append the doc id to the list of matching docs
        # calculate the hamming distance between the current fingerprint and the matching docs fingerprints
        # if under threshold, then consider it a near duplicate and skip indexing it, do return True, else return False
        # append the fingerprint to the dictionary of fingerprints if it not near duplicate
        pass

    def compute_simhash(self, tokens, field_weights = None):
        # make a set of features w/ weights -> weights off of phrases and fields
        # reference the other func that computes the word frequencies and use that as the weight 
        # each word will get a hash value -> 64 bit hash value -> use the hashing func
        # the fingerprint will be the weighted sum of the hash values of the features -> if the sum is positive, set bit to 1, else set bit to 0
        # return the fingerprint as a 64 bit integer
        pass

    def hamming_distance(self, fingerprint1, fingerprint2):
        # calculate the hamming distance between two fingerprints
        # return the hamming distance
        pass
