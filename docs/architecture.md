# Architecture

What each file of the repository is for, and how the parts connect; the docstrings and the tests of each module say more.

## What the assistant starts from

Before the assistant can read a message or cite an article, two inputs must be ready: the table of articles and the clean inbox. Preparing them is an *ETL* job (*extract, transform, load*: take data from where it is published, reshape it, and save it where the rest of the code reads it), done by the code in `regassist/corpus/` and `regassist/inbox.py`.

- **The table of articles** is extracted from the BOE's API, transformed into one row per wording of each article, and loaded into `data/articles.parquet` by one command, `python -m regassist.corpus.build`, run once after cloning and again to bring the table up to date. It is saved because building it needs the network, and because which wording is in force depends on the day it is built.
- **The inbox** is read from `inbox/inbox.jsonl` and cleaned by `load_inbox()` each time it is called: it is a small local file, so nothing is saved.

Everything else starts from their results, `load_articles()` and `load_inbox()`. [`00_cleaning_the_inbox.ipynb`](../00_cleaning_the_inbox.ipynb) shows the messages and explains their cleaning. [`building_the_table.ipynb`](building_the_table.ipynb), in this folder, is optional reading: it runs the command's functions one step at a time and explains each, and using the table doesn't require it.

## The folders

```text
regassist/           the project's Python package; the name is short for "regulations assistant"
    corpus/          the table of articles: download the norms, split them into articles, decide what is in force
    inbox.py         the inbox, loaded and cleaned
    paths.py         where the repository's files are
tests/               tests of regassist/, which run without the network
*.ipynb              the notebooks, numbered in reading order; 00_ shows the inbox and its cleaning
norms.toml           the norms of the corpus
inbox/               the messages, as exported from a mailbox
triage/              the categories of messages, and the category of each labelled message
docs/                this page, and how the table of articles is built (optional reading)
data/                created by the code, not in the repository: the downloaded norms and the table of articles
```

Notebooks explain and measure. Code that more than one notebook needs, or that runs without a notebook, such as a command, goes in `regassist/`, with its tests in `tests/`.

## What each file is for

| Path | What it is |
| --- | --- |
| [`norms.toml`](../norms.toml) | The norms of the corpus: for each one, its BOE identifier, its short name, where it is downloaded from, and the version of the repository in which it joins the corpus |
| [`regassist/corpus/boe.py`](../regassist/corpus/boe.py) | The BOE consolidated-legislation API: a norm's metadata, its XML saved under `data/raw/`, and the XML split into one record per version of each rule block, with the BOE's notes kept apart from the text |
| [`regassist/corpus/articles.py`](../regassist/corpus/articles.py) | The table of articles: one row per version, which version applies on a given date and whether it is in force, and `validate`, with the guarantees the rest of the code relies on |
| [`regassist/corpus/build.py`](../regassist/corpus/build.py) | The command that builds `data/articles.parquet` from the norms of `norms.toml`: `python -m regassist.corpus.build` |
| [`docs/building_the_table.ipynb`](building_the_table.ipynb) | Optional reading: how the command builds the table of articles, one step at a time, what in the API's data is not what it seems, and the decisions |
| [`inbox/`](../inbox/README.md) | The synthetic inbox, `inbox.jsonl`, and the description of its fields |
| [`regassist/inbox.py`](../regassist/inbox.py) | `load_inbox`: the inbox as a table, each field with its type, the text a model reads, the cleaning steps that changed it, and the message that each duplicate repeats |
| [`regassist/paths.py`](../regassist/paths.py) | The repository's folder and `data/`, found from the file's own location, so that the code works whatever folder it runs from |
| [`triage/`](../triage/README.md) | The eight categories of messages, with the rules for borderline cases, and the category of each labelled message |
| [`00_cleaning_the_inbox.ipynb`](../00_cleaning_the_inbox.ipynb) | The inbox's problems, the decision on each, the kinds of messages that arrive, and the categories |
| [`tests/test_corpus.py`](../tests/test_corpus.py) | Tests of the table's code, on samples saved in `tests/fixtures/`, without the network |
| [`tests/test_inbox.py`](../tests/test_inbox.py) | Tests of the inbox's loading and cleaning, on messages written in the tests |
| [`requirements.txt`](../requirements.txt), [`pyproject.toml`](../pyproject.toml) | The libraries the code imports, with minimum versions |
| `data/` | Not in the repository: the code creates it, with the downloaded norms and the table of articles |

## How the parts fit together

```text
norms.toml
    │  regassist/corpus/build.py
    │  (boe.py reads the API, articles.py turns versions into rows)
    ▼
data/articles.parquet
```

The inbox has a path of its own:

```text
inbox/inbox.jsonl
    │  regassist/inbox.py: load_inbox
    ▼
the clean inbox: a table, rebuilt on each call
    │  with_category_labels
    ▼
the same table, with the category of each labelled message, from triage/
```
