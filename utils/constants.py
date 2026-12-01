UNKNOWN_FILE_NAME : str = 'Untitled'

# "Data Sources/ANALYST" for testing, "DEV" for actual
CORPUS_ROOT_PATH : str = 'Data Sources/ANALYST'
JSON_DIRECTORY_NAME : str = 'indexFolder'

# directory to store partial documents: partials/
PARTIAL_DIR : str = "partials"

# number of docs per partial chunk
DOCS_PER_PARTIAL : int = 50

# constants to multiply
ALPHA : float = 1.0
BETA : float = 0.7

# field weights to multiply
FIELD_BOOSTS = {
    "title": 2.0,
    "h1": 1.5,
    "h2": 1.0,
    "h3": 0.5,
    "b": 0.5,
    "strong": 0.5,
    "i": 0.25,
    "em": 0.25
}