import json
from typing import NamedTuple
from utils.extract_json import extract_and_read_json
from utils.constants import UNKNOWN_FILE_NAME, DOCS_PER_PARTIAL, PARTIAL_DIR, ALPHA, BETA, FIELD_BOOSTS
from utils.simhash import SimHash
from utils.tokenizer import TokenInfo
from math import log, log10, sqrt
from collections import defaultdict

import os
import glob
import shutil

class Posting(NamedTuple): # (docID, tokenCount, fields, positions)
    ''' stores the document ID, the number of times a token appears, the field is appears in, and its positions in that document '''
    docID: int
    tokenCount: int
    field: dict[str, int] # field_name : count
    positions: list[int] 


class InvertedIndex():
    JSON_INDEX_NAME = 'invertedIndex.json'
    JSON_DOC_MAP_NAME = 'docMap.json'
    JSON_DOC_LENGTHS_NAME = 'docLengths.json'

    def __init__(self):
        self._invertedIndex = dict() # loaded map of token to its list of Postings
        self._docIDtoURL = dict() # maps doc ID's to their page name
        self._docNum = 1 # number of documents indexed - 1; current new doc ID to issue
        self._docLengths = dict() # maps doc id to token count
        self._partialIndexCount = 0 # number of partial indexes
        self._simHash = SimHash() # simhash object for near-duplicate detection
        self._docNorms = dict() # doc norms for document ranking
        self._termOffsets = {} # byte offsets for partial index loading
        self.f = None # open inverted index file object



    def assign_docID(self, doc: str) -> int:
        """
        Assigns a unique integer to each indexed document

        Args:
            doc (string): The document's name
        Returns:
            int: the docID for this specific document
        """
        docID = self._docNum # assign doc number
        if doc == UNKNOWN_FILE_NAME: # unknown -> add docid to name for distinguishing
            doc += str(docID) 

        self._docIDtoURL[self._docNum] = doc # the mapping
        self._docNum +=1 # increment for new doc
        return docID


    def add_word_to_index(self, token: str, count: int, field: dict[str, int], pos: list[int], docID: int) -> None:
        """
        Appends a Posting object to the list of documents mapped to token

        Args:
            token (string): The word to index
            count (int): The frequency of token in the document
            field (list[str]): The fields where the token appears
            pos (list[int]): The positions where the token appears
            docID (int): The unique number assigned to the document where token appears

        Returns:
            None
        """
        if not token in self._invertedIndex: # creates list for the tokens not already documented 
            self._invertedIndex[token] = list() 

        # add its docnum and its freq in doc to dict
        docInf = Posting(docID, count, field, pos) 
        self._invertedIndex[token].append(docInf)
    

    def get_inverted_index(self) -> dict[str, list[Posting]]:
        """
        Returns the inverted index 

        Args:
            None

        Returns:
            dict: a mapping of tokens to a list of their Postings
        """
        return self._invertedIndex

    
    def get_document_map(self) -> dict[int, str]:
        """
        Returns the mapping of Document IDs to their respective URLs

        Args:
            None

        Returns:
            dict: a mapping of Document IDs to URLs
        """
        return self._docIDtoURL 


    def get_num_unique_tokens(self) -> int:
        """
        Returns the number of unique tokens indexed

        Args:
            None

        Returns:
            int: the number of unique tokens indexed
        """
        return len(self._invertedIndex)
    

    def get_num_docs(self) -> int:
        """
        Returns the number of unique documents indexed

        Args:
            None

        Returns:
            int: the number of unique documents indexed
        """
        return self._docNum - 1


    def index_document(self, doc: str, tokens_map: dict[str, TokenInfo]) -> None:
        """
        Indexes a document, assigining doc an integer ID and extending the inverted index

        Args:
            doc (str): The name of the document being indexed
            tokens_map (dict[str, int]): A mapping of tokens to their frequency in doc
            fp_map (dict[str, dict[dict[str,int], int]]): A mapping of tokens to their fields and positions

        Returns:
            None
        """
        # docid to name mapping 
        docID = self.assign_docID(doc)
        doc_length = sum(info.count for info in tokens_map.values()) 
        self._docLengths[docID] = doc_length

        for token in tokens_map:
            self.add_word_to_index(token, tokens_map[token].count, tokens_map[token].field_map, tokens_map[token].positions, docID)


    def _write_partial(self, dir_path : str) -> None:
        """
        Writes the partial inverted index to disc and clears the inverted index in memory

        Args:
            dir_path (str): name of directory to save the partial index
        Returns:
            None
        """
        os.makedirs(dir_path, exist_ok=True)
        path : str = f"{dir_path}/partial_{self._partialIndexCount}.json"

        # sort index so it's easier to merge later
        sorted_index = dict(sorted(self._invertedIndex.items()))
        with open(path, "w") as f:
            json.dump(sorted_index, f, indent=2)

        self._partialIndexCount += 1

        # clear inverted index
        self._invertedIndex.clear()


    def _merge_partials(self, partial_dir, save_dir):
        """
        Merges the partial indexes into sorted indexes by letter, then one final index text file 

        Args:
            dir_path (str): name of directory to save the partial index
        Returns:
            None
        """
        # for testing purposes
        DELETE_PARTIAL_DIRECTORY = True
        SAVE_INDIVIDUAL_LETTER_INDEXES = False

        os.makedirs(save_dir, exist_ok=True)
        buckets = ['_'] + list('abcdefghijklmnopqrstuvwxyz')
        norm_sq = defaultdict(float)
        self._termOffsets = {}
        out = open(f'{save_dir}/index.txt', 'wb')

        for b in buckets:
            merged = {}
            for i in range(self._partialIndexCount):      # partial order preserved
                with open(f'{partial_dir}/partial_{i}.json') as f:
                    partial = json.load(f)
                for token, postings in partial.items():
                    if _bucket(token) == b:
                        merged.setdefault(token, []).extend(postings)
        
            # norm accumulation
            N = self.get_num_docs()
            for token, postings in merged.items():
                idf = log((N + 1) / (len(postings) + 1)) + 1     # same idf as query time
                for doc_id, count, *_ in postings:
                    w = (1 + log10(count)) * idf                 # same tf-idf weight as query time
                    norm_sq[doc_id] += w * w

            if merged and SAVE_INDIVIDUAL_LETTER_INDEXES:
                with open(f'{save_dir}/index_{b}.json', 'w') as f:
                    json.dump(merged, f)

            for token in sorted(merged):                                          # CHANGED (was: write index_{b}.json)
                self._termOffsets[token] = out.tell()
                line = token + '\t' + json.dumps(merged[token], separators=(',', ':')) + '\n'
                out.write(line.encode('utf-8'))

        out.close()                                                   # NEW
        self._docNorms = {doc_id: sqrt(v) for doc_id, v in norm_sq.items()}
        if DELETE_PARTIAL_DIRECTORY: shutil.rmtree(partial_dir)



    def index_directory(self, root_path: str, save_dir_path: str = None) -> None: #add | None bro
        """
        Given a root directory, recursively iterates through all files and builds the inverted index
        Optionally saves the created inverted index to JSON files in a specified directory

        Args:
            root_path (str): The path to the root directory to index
            save_dir_path (str): Optional path to folder where to save the inverted index class to JSON files after processing

        Returns:
            None
        """
        if os.path.exists(PARTIAL_DIR):
            shutil.rmtree(PARTIAL_DIR)

        if save_dir_path is not None:
            os.makedirs(save_dir_path, exist_ok=True)

            for old_bucket in glob.glob(
                os.path.join(save_dir_path, "index_*.json")
            ):
                os.remove(old_bucket)

        os.makedirs(PARTIAL_DIR, exist_ok=True)
        self._partialIndexCount = 0

        # creating index
        for page_name, stemmed_token_map in extract_and_read_json(root_path):
            # using the simhash to detect near-duplicate documents and skip indexing them

            if self._simHash.compare_simhash(stemmed_token_map):
                continue

            self.index_document(page_name, stemmed_token_map)

            if self.get_num_docs() % DOCS_PER_PARTIAL == 0:
                self._write_partial(PARTIAL_DIR)

        # write leftover docs
        if self._invertedIndex:
            self._write_partial(PARTIAL_DIR)

        if save_dir_path is None: save_dir_path = InvertedIndex.JSON_INDEX_NAME

        # merge partial docs
        self._merge_partials(PARTIAL_DIR, save_dir_path)
        # self._merge_partials_OLD(PARTIAL_DIR, save_dir_path)
        #@TODO: Based on get_query_results implementation, see if this sorting is neccessary 
        # sort index for quick search lookup
        # for token in self._invertedIndex:
        # self._invertedIndex[token] = sorted(self._invertedIndex[token], key = lambda posting: posting.tokenCount, reverse=True)
            

        # save directory to json
        self.download_index_to_directory(save_dir_path)


    def download_index_to_directory(self, dir_path):
        os.makedirs(dir_path, exist_ok=True)
        """
        Given a path to a directory, saves the inverted index to a JSON file, then
        saves the mapping of document IDs to URLs to another JSON file 

        Args:
            dir_path (str): Path to the folder where to save the class attributes as JSON files

        Returns:
            None
        """
        # with open(f'{dir_path}/{InvertedIndex.JSON_INDEX_NAME}', "w") as json_file:
        #     json.dump(self._invertedIndex, json_file, indent=4)
        with open(f'{dir_path}/{InvertedIndex.JSON_DOC_MAP_NAME}', "w") as json_file:
            json.dump(self._docIDtoURL, json_file, indent=4)
        with open(f'{dir_path}/{InvertedIndex.JSON_DOC_LENGTHS_NAME}', "w") as json_file:
            json.dump(self._docLengths, json_file, indent=4)
        with open(f'{dir_path}/docNorms.json', "w") as json_file:
            json.dump(self._docNorms, json_file)
        with open(f'{dir_path}/termOffsets.json', "w") as json_file:   # NEW
            json.dump(self._termOffsets, json_file)
    

    def load_index_attributes_from_directory(self, dir_path : str) -> bool:
        """
        Given a path to a directory, loads the inverted index from a JSON file, then
        loads the mapping of document IDs to URLs to another JSON file

        Args:
            dir_path (str): Path to the folder where to load the class attributes from JSON files

        Returns:
            bool: Whether or not the files were found in the directory and processed successfully 
        """
        
        try:
            # doc map: JSON keys come back as strings, so convert to int
            with open(f'{dir_path}/{InvertedIndex.JSON_DOC_MAP_NAME}', "r") as f:
                self._docIDtoURL = {int(k): v for k, v in json.load(f).items()}

            # doc lengths: load from disk
            with open(f'{dir_path}/{InvertedIndex.JSON_DOC_LENGTHS_NAME}', "r") as f:
                self._docLengths = {int(k): v for k, v in json.load(f).items()}

            # doc norms: load from disk
            with open(f'{dir_path}/docNorms.json', "r") as f:
                self._docNorms = {int(k): v for k, v in json.load(f).items()}

            # term offsets: load from disk
            with open(f'{dir_path}/termOffsets.json', "r") as f:
                self._termOffsets = json.load(f)#{k: v for k, v in json.load(f).items()}

            self._docNum = len(self._docIDtoURL) + 1


            self.f = open(f'{dir_path}/index.txt', "rb")

        except FileNotFoundError: return False
        return True


    def compute_field_scores(self, field: dict[str, int], count: int) -> float:
        # values = field 
        field_score = 0.0

        for tag, tag_count in field.items():
            weight = FIELD_BOOSTS.get(tag, 0.0)
            field_score += tag_count * weight

        return field_score / count if count > 0 else 0.0
    

    def load_inverted_index_terms(self, query_terms : list[str]) -> bool:
        """
        Clears the current inverted index and rebuilds it for the list of query terms

        Args:
            dir_path (str): Path to the folder where the inverted index text file can be found

        Returns:
            None 
        """

        self._invertedIndex.clear()

        for term in query_terms:
            off = self._termOffsets.get(term)
            if off is None: continue
            self.f.seek(off)
            _, data = self.f.readline().decode("utf-8").split("\t", 1)
            self._invertedIndex[term] = json.loads(data)
        
    
    ####### DEPRECATED: WILL BE REMOVED ########
    #   access partial index directly, where terms will be loaded by the query function, 
    #   or explicitly call get_query_results to fill it if empty
    def get_postings(self, search_terms: list[str]) -> list[list[Posting]]:
        postings = []
        if not search_terms: return []
        for term in search_terms:
            # function currently returns nothing if any search term in the list is invalid
            # potentially continue instead if we want best results in spite of a faulty query term
            if term not in self._invertedIndex:
                return []

            postings.append(self._invertedIndex[term])
        
        return postings


    #@TODO Implementation should also be changed to pointer-based merge before final 
    # submission for improved memory usage
    def get_query_results(self, search_terms: list[str]) -> list[tuple[int, float]]:
        if not search_terms:
            return []

        term_data = [] # -> [ ({doc_id, token_count}, idf)]
        for term in search_terms:
            postings = self._invertedIndex.get(term) 
            if not postings:
                continue # skip terms not in the index 

            # {doc ID: token count}
            doc_freqs = {posting[0]: posting[1] for posting in postings}

            # # {doc ID: fields map}
            doc_fields = {posting[0] : posting[2] for posting in postings}

            # calculate inverse document frequency - IDF(term, Document)
            idf = log((self.get_num_docs() + 1) / (len(postings) + 1)) + 1

            term_data.append((doc_freqs, idf, doc_fields)) 

        # none of the query terms exist in the index
        if not term_data:
            return []

        # union of every term's documents
        matching_docs = set()
        for doc_freqs, _, _ in term_data:
            matching_docs.update(doc_freqs)

        # cosine similarity: query-term tf-idf sum normalized by document vector length
        k = len(term_data) 
        q_norm = sqrt(k)


        # accounting for the weights in fields now
        weighted, cos = {}, {}

        for doc_id in matching_docs:
            s = 0.0
            ws = 0.0
            for doc_freqs, idf, fields in term_data:
                # doc may not contain this term, so it contributes nothing
                if doc_id not in doc_freqs:
                    continue

                tf = 1 + log10(doc_freqs[doc_id])
                tf_idf = tf * idf

                # original tf-idf sum
                s += tf_idf

                # weighted tf-idf sum -> self.compute_field_scores(fields[doc_id], doc_freqs[doc_id]) == P(t,D)
                ws += tf_idf * (1 + self.compute_field_scores(fields[doc_id], doc_freqs[doc_id]))

            weighted[doc_id] = ws
            cos[doc_id] = s / (self._docNorms[doc_id] * q_norm) # cos similarity -> tf-idf sum / doc_norm * q_norm

        max_weighted = max(weighted.values()) # for normalization

        # Ranking formula: S(q, D) = alpha * [ beta * sum( tfidf(t, D) * (1 + P(t, D)) ) + (1 - beta) * cos(q, D)] * (1 + phi(q, D)) + (1 - alpha) * g(D)
        scores = {}
        for doc_id in matching_docs:
            content = BETA * (weighted[doc_id] / max_weighted) + (1 - BETA) * cos[doc_id]
            scores[doc_id] = ALPHA * content

        return sorted(scores.items(), key=lambda item: item[1], reverse=True)
    
def _bucket(token: str) -> str:
    """
    Returns the first character of the token str

    Args:
        token (str): the token being processed

    Returns:
        str 
    """
    return token[0] if token[0].isalpha() else '_'   # digits/symbols together