## Running

### Building Index

Run
```
python query.py
```
If no directory named `indexFolder` is present in the project directory, the user will be 
prompted y/n to index `CORPUS_ROOT_PATH` (found in `constants.py`, by default `DEV`), or 
to enter an alternate path to the directory of the corpus they wish to index. 

If `indexFolder` is present, but is empty or contains an outdated build, it should be manually
deleted prior to executing  `query.py

The newly created directory `indexFolder` will contain the inverted index in `index.txt`, 
as well as other JSON files necessary for searches to run. 
New indexes precompute TF-IDF and field-weighted scores for each posting, reducing work
for every query. Existing indexes remain queryable, but must be rebuilt to use these
precomputed scores.

Upon completion of this step, the program is ready to accept user query without the need to
rerun the `query.py` file. Refer below for specific information on issuing search queries.

### Running Query

If not already running, run

```
python query.py
```

Searches can be entered in the terminal, along with commands to quit the program (q), change the 
number of displayed results (#), toggle result score visibility (d), and view commands (h). 

The number of total results found containing at least one query term will be displayed, along 
with the execution time for that search. The results are shown in decreasing order of relevancy, 
with the highest relevance score URLs shown first. 

Each search result for any query will be printed out on its own line, up to the specified number 
of results to display, configurable by the user while running.


## External Resources Used:
* accessing tags with Beatiful Soup: https://www.tutorialspoint.com/beautiful_soup/beautiful_soup_get_text_inside_tag.htm
