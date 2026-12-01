from time import perf_counter

from inverted_index import InvertedIndex
from utils.constants import CORPUS_ROOT_PATH, JSON_DIRECTORY_NAME
from utils.processing import process_query
from utils.phrase import apply_phrase_weighting, phrase_terms

# one shared stemmer so we don't rebuild it for every query
_indexer = InvertedIndex()

def print_help_info():
    print('Options:')
    print('q - Quit and exit program')
    print('d - Toggle display of relevance score next to each URL result')
    print('# - Configure number of displayed search results')


def get_number_from_user_input() -> int:
    """
    Returns an integer from user input, or a default value on faulty input

    Args:
        None

    Returns:
        (int): The integer from user input, or a default value on failure
    """
    print('Enter number of search results to be displayed, or \'@\' for all:')
    inp = input()
    try:
        num = abs(int(inp))
        return num
    except ValueError:
        if inp == '@': return 100000
        print('Invalid number')
        return 5


def query_user_input(num_results : int = 5) -> None:
    """
    Runs query handling and displays search results using standard input/output text stream

    Args:
        num_results (int): The number of returned search results to display

    Returns:
        None
    """
    display_score_bool = False

    while True:
        print("\nEnter your search query, (q)uit to exit, or (h)elp for more:")
        query = input()
        q_len = len(query)

        # query empty check
        if not query : continue

        if q_len==1 and query[0].lower() == 'q':
            print("Shutting down...")
            break
        elif q_len==1 and query == '#':
            num_results = get_number_from_user_input()
        elif q_len==1 and query.lower() == 'h':
            print_help_info()
        elif q_len==1 and query.lower() == 'd':
            display_score_bool = not display_score_bool
            not_str = 'NOT ' if not display_score_bool else ''
            print(f'Relevance scores will {not_str}be displayed!')
        else:
            # set up timer
            start_time = perf_counter()
            search_terms = process_query(query)


            _indexer.load_inverted_index_terms(search_terms)


            # get query results
            results = _indexer.get_query_results(search_terms)
            results = apply_phrase_weighting(results, phrase_terms(query), _indexer.get_inverted_index())
            elapsed_time = perf_counter() - start_time

            print(f'\nSearch completed in {elapsed_time:.6f} seconds.')

            num_found = len(results)
            if num_found == 0: 
                print('No results found!')
                continue
            else: 
                print(f'{num_found} results found!\n')

            for result in results[:num_results]:
                print(_indexer._docIDtoURL[result[0]], f' -> {result[1]}' if display_score_bool else '')
    
    if _indexer.f is not None:
        _indexer.f.close()


def load_and_run_query(json_load_dir: str) -> bool:
    """
    Helper that calls query handling and index creation helper functions

    Args:
        json_load_dir (str): path to the directory where the inverted index files can be found

    Returns:
        bool: Success of loading the json files and initializing the the indexer
    """
    success = _indexer.load_index_attributes_from_directory(json_load_dir)
    if success:
        query_user_input()
        return True
    return False


def run_query_from_input(json_load_dir : str) -> None:
    """
    Runs query handling and index creation using standard input/output text stream

    Args:
        json_load_dir (str): path to the directory where the inverted index files can be found

    Returns:
        None
    """
    print("Loading index from directory...")
    success = load_and_run_query(json_load_dir)
    if not success: 
        print(f'No directory {json_load_dir} was found or load was unsuccessful')
        print('y(es)/n(o) to index CORPUS_ROOT_PATH or Enter corpus path:')

        inp = input().lower()
        if inp not in {'n', 'no'}:
            index_path = CORPUS_ROOT_PATH if inp.lower() in {'y', 'yes'} else inp.lower()
            print('Indexing in progress...')
            _indexer.index_directory(index_path, JSON_DIRECTORY_NAME)
            print('Indexing complete!')
            load_and_run_query(json_load_dir)
    

if __name__ == '__main__':
    run_query_from_input(JSON_DIRECTORY_NAME)