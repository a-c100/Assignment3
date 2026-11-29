UNKNOWN_FILE_NAME : str = 'Untitled'

# "Data Sources/ANALYST" for testing, "DEV" for actual
CORPUS_ROOT_PATH : str = 'Data Sources/DEV'
JSON_DIRECTORY_NAME : str = 'indexFolder'

# directory to store partial documents: partials/
PARTIAL_DIR : str = "partials"

# number of docs per partial chunk
DOCS_PER_PARTIAL : int = 50

# constants to multiply
ALPHA : float = 1.0
BETA : float = 0.7

# field weights to multiply
FIELD_WEIGHTS = {
    "title": 3.0,
    "h1": 2.5,
    "h2": 2.0,
    "h3": 1.5,
    "strong": 1.5,
    "b": 1.5,
    "em": 1.0,
    "a": 0.5
}