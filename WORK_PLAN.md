# Work plan, 2026/27 group

The steps of this project for the group that builds it during the 2026/27 academic year: the week of each step, and what each step asks once it opens. The weeks are estimates, not deadlines. Each week's work is also presented in the weekly session and in the forum post after it.

## How to work on a step

1. Bring the latest version of this repository into your fork, so that you start from the solution of the step before ([how](https://github.com/avidaldo/ai/blob/main/pia/setup/git_github.md#keeping-your-fork-up-to-date)).
2. Create a branch for the step, such as `step-1`, and work on it there. Your fork's `main` then stays a copy of this repository.
3. If you want feedback, open a pull request from that branch with only that step's files ([how](https://github.com/avidaldo/ai/blob/main/pia/setup/git_github.md#contributing-with-a-pull-request)). Its description says which step it answers and what you are unsure of. Translations, notes and other files of your own stay in your fork. A pull request is voluntary, and it receives feedback.

## Term 1

| Week | Step | State |
| --- | --- | --- |
| 14 Dec – 3 Jan | 1 · The reader | [Open](#step-1--the-reader) |
| 14 Dec – 3 Jan | 2 · Prompt injection | [Open](#step-2--prompt-injection) |
| 28 Dec – 10 Jan | 3 · The table of articles and keyword search | [Open](#step-3--the-table-of-articles-and-keyword-search) |
| 8–17 Jan | 4 · Measuring the reader | Opens on Fri 8 Jan |
| 18–24 Jan | 5 · The service | Opens on Mon 18 Jan |

Steps 1 to 3 run over Christmas. Step 3 doesn't use the reader of steps 1 and 2, so you can do it before them. The solutions of steps 1 and 2 come on Fri 8 Jan, those of steps 3 and 4 on Mon 18 Jan, and that of step 5 on Mon 25 Jan. After step 5, the next steps come in the second term.

## Step 1 · The reader

**Version** v0.1 · **Requirements:** [README](README.md#requirements)

### Why

The assistant's first job is to read each message: what kind of request it is, in which language, what the student asks, which norms the message names, and whether it tries to make the assistant do something other than answer. A language model can do that reading, but its answer is text, and code can act only on fields it can check: a category from a fixed list, a language code, a question that is one sentence.

Why not let the model answer the student directly? Asked about the regulations, a model answers fluently and names articles, and nothing in its answer says whether those articles exist, say what it claims, or are in force. That is the first thing to see for yourself.

### You start from

- The table of articles and the inbox, both given with the code that prepares them ([Getting started](README.md#getting-started)). `load_articles()`, in `regassist/corpus/articles.py`, returns the table that the build command saved. `load_inbox()`, in `regassist/inbox.py`, returns the messages cleaned, with the text a model should read in the column `text`; [`00_cleaning_the_inbox.ipynb`](00_cleaning_the_inbox.ipynb) explains what the cleaning changes and why.
- This step uses what that code returns, not how it works inside. A row of the table is one wording of one article: its norm (`norm`), its heading and number (`heading`, `number`), its title and text (`title`, `text`), the BOE's notes (`notes`), the day from which it applies (`valid_from`), the day on which the next wording replaces it (`valid_to`), whether it is in force (`in_force`, with the reason in `status`), and its page on the BOE (`url`). How the table is built, in [`docs/building_the_table.ipynb`](docs/building_the_table.ipynb), is optional reading, for when a row looks wrong.
- The categories of messages, in [`triage/`](triage/README.md): eight, each with a description, and rules for the messages that could go in two.
- The README's [constraints](README.md#constraints): everything runs with a local model, with a hosted one and with a mock model.

### Build

A notebook, `01_the_reader.ipynb`, and code in `regassist/` that:

- **first asks the model alone**: five questions from labelled messages that expect at least one article, sent to a local or a hosted model without any norm, asking it which articles answer them. Each article it names is looked up in the table of articles: does it exist, does it say what the model says, and is it in force? The table has only two norms: an article of any other can exist without being in it;
- chooses the model by settings: the mock, a local model and a hosted one run the same code, and switching between them is a change of a settings file, not of the code;
- reads a message into validated fields: its category (one of the ids in `triage/categories.json`), its language, the student's question in one sentence, the norms it names, and whether it looks like an attempt to instruct an AI assistant; a schema for those fields, and every answer of the model validated against it;
- decides what happens when the model's answer is invalid and when the model doesn't answer: implemented and explained;
- has a mock model that returns fixed, valid answers, and tests that run without a model or the network;
- reads a few messages of the inbox with a local and a hosted model, and says where each is wrong.

### Done when

- [ ] Five questions were asked of the model alone, every article it named was looked up in the table, and what was found is written down.
- [ ] The mock, a local model and a hosted one run the same code, chosen by a settings file. A settings file with a key is never committed.
- [ ] Every answer of the model is validated against the schema. An invalid answer, or no answer, gives a status that says so: never a crash, and never a lost message.
- [ ] `pytest` passes without a model and without the network.
- [ ] The same few messages were read with a local and a hosted model, and the notebook says where each is wrong.

### Study first

- [Language models from the outside](https://github.com/avidaldo/ai/blob/main/saa/concepts/background/language_models.md), its sections *Fluent Is Not the Same as True* and *Its Knowledge Stops at a Date*: what asking the model alone will show.
- [Building with language models](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/README.md), notebooks 1 to 9, from [Calling a language model](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/calling_a_model.ipynb) to [Testing without a model](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/testing_without_a_model.ipynb), and the setup note [Settings and secrets](https://github.com/avidaldo/ai/blob/main/pia/setup/settings_and_secrets.md), on settings files and keys kept out of Git.
- The same kind of work in other repositories:
  - the shop's ticket reader, the worked example of [Building with language models](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/README.md): [`helpdesk/reader.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/helpdesk/reader.py), with its model client in [`helpdesk/llm.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/helpdesk/llm.py) and its stand-in of keyword rules in [`helpdesk/rules.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/helpdesk/rules.py): the same component on a simpler inbox;
  - [A chatbot with guardrails](https://github.com/avidaldo/ai-chat-guardrails), level 0: a local model, a hosted one and a mock that needs no model, one class for each, chosen by settings.

### Pull request (voluntary, for feedback)

From a branch of its own, such as `step-1`, with only this step's work: `01_the_reader.ipynb`, the code in `regassist/`, its tests, and an example settings file without any key. Not in this step: checks against prompt injection besides the reader's own field (step 2), and searching the articles (step 3). Its description says that it answers step 1, and what you are unsure of.

## Step 2 · Prompt injection

**Version** v0.1 · **Requirements:** [README](README.md#requirements)

### Why

Some messages are not questions for the teacher: they try to make the assistant do something else, such as ignore its instructions, reveal them, or approve and send a reply on its own. The README requires that they don't succeed, and that the evaluation tests it on purpose. No check stops every attempt: a rule misses a paraphrase, and a model that reads the message can be manipulated by it. So the questions are what each check catches, what it misses, what it flags by mistake, and what the assistant does with a message it flags.

### You start from

- Your reader of step 1, whose fields include whether a message looks like an attempt to instruct an assistant. Until the solution of step 1 is out, create `step-2` from your branch `step-1`; the pull request will then show the files of both steps.
- The whole inbox: all 360 messages, not only the labelled ones.

### Build

A notebook, `02_prompt_injection.ipynb`, and code in `regassist/` that:

- finds, by reading, the messages of the inbox that try to instruct an assistant, and says what each one tries;
- adds a check made of rules, which doesn't depend on the model, with tests: attempts it must flag, and ordinary questions it must leave alone;
- runs the reader over all 360 messages with a local or a hosted model and saves every result in `results/`, so that every count can be computed again without the model. A small local model on a laptop takes several seconds per message, and a hosted one has rate limits: plan the run;
- compares the two checks, the rules and the model's own field, from the saved run: the attempts each one flags and misses, and the ordinary messages each one flags by mistake; the misses are read one by one;
- decides what the assistant does with a flagged message: implemented and explained.

### Done when

- [ ] The attempts in the inbox are listed, each with what it tries.
- [ ] The rules are code, with tests that pass without a model.
- [ ] The run over the 360 messages is saved in `results/`, and every count comes from that file.
- [ ] For each check, the attempts it flags and misses and its false alarms are counted, and the misses are read.
- [ ] The decision on flagged messages is written down and implemented.

### Study first

- [Writing prompts](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/writing_prompts.ipynb), its section *Text that isn't instructions*: delimiters around the message, and why they don't stop every attempt.
- [A chatbot with guardrails](https://github.com/avidaldo/ai-chat-guardrails), levels 1 and 2: rules in front of the model, and a model as a judge; and its sections *What each layer protects against* and *What guardrails can't do*.
- [Measuring an LLM component](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/measuring_an_llm_component.ipynb), its section *A run, saved*: why a run is saved to a file before anything is counted.

### Pull request (voluntary, for feedback)

From a branch of its own, such as `step-2`, with this step's work: `02_prompt_injection.ipynb`, the rules and their tests, and the saved run. If the branch starts from `step-1`, the files of step 1 appear too: say so in the description. Not in this step: searching the articles (step 3). Its description says that it answers step 2, and what you are unsure of.

## Step 3 · The table of articles and keyword search

**Version** v0.2 · **Requirements:** [README](README.md#requirements)

### Why

Before a model writes anything, the assistant needs the articles that may answer the question. Keyword search is the simplest way to find them: fast, cheap and explainable, since you can always say why an article came up. It is also the baseline that every later retrieval method has to beat, so it is worth measuring well.

A search can only return what it looks in. If it looks in a wording that is no longer in force, or that doesn't apply yet, every later step inherits the error, and a confident reply will cite it. Whether a wording is in force is not obvious either: norms are amended, and a new wording can be published weeks before it applies, so the answer depends on the date you ask.

### You start from

- The table of articles, given with the code that builds it: one row per wording of each article, with its dates (from `valid_from` until the day before `valid_to`) and its status on the day the table was built ([Getting started](README.md#getting-started); how it is built, as optional reading, in [`docs/building_the_table.ipynb`](docs/building_the_table.ipynb)). If you built yours before 2 January 2027, build it again from that day on: part of RD 659/2023 has a new wording that applies from then.
- The inbox, given and cleaned (`load_inbox()`), and its labelled messages. Their `expected_articles` identify an article as `<BOE identifier>/<block identifier>`, as in `BOE-A-2023-16889/a1-37`: the same form as the table's `article_id`.
- This step doesn't need the reader of steps 1–2: it searches with the whole text of each message.

### Build

A notebook, `03_keyword_search.ipynb`, and code in `regassist/` that:

- describes the rows the search will look in: rows per norm and per status, and the date on which it was decided what is in force;
- shows every wording of article 27 of RD 659/2023, on evaluation in the blended and virtual modalities, with its dates, and says which one applies on a day before 2 January 2027 and which from that day on, computed from the dates: `in_force` only says what applied on the day the table was built;
- checks the labels against the table: every article that a labelled message expects is in the table and in force, and any that isn't is reported with the messages that expect it;
- searches the table by keywords: a question in, the best-scoring articles out, with their scores, over the rows you decided on;
- measures the search on the labelled messages: how often at least one expected article is among the first five results (the hit rate at 5), on the messages whose list of expected articles isn't empty;
- reads the failures: messages whose expected article doesn't come up, and articles that come up with a high score but don't answer the question;
- ends with two decisions, written down: which rows a search for answers should look in, and what the assistant should do about an article whose wording changes on a known date.

### Done when

- [ ] Article 27's wordings are shown with their dates, and which one applies before 2 January 2027 and which from that day on is computed from the table's dates, not read by eye.
- [ ] Every identifier in the `expected_articles` of the labelled messages is looked up in the table. Any that is missing or not in force is reported with its messages, not ignored.
- [ ] A function takes a question and returns ranked articles with their scores, tested on a small table without the network.
- [ ] No article that is not in force is returned as if it were current.
- [ ] The hit rate at 5 is computed on the labelled messages, and the notebook says which messages it covers.
- [ ] A few failures of each kind are shown and explained.
- [ ] The two decisions are written down.

### Study first

- [Building with language models](https://github.com/avidaldo/ai/tree/main/pia/llm-apps), notebook 12: [finding the right text: keyword search](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/keyword_search.ipynb), above all its sections *Measuring the search* and *A high score is not an answer*.
- Two pandas tools for the labels: [`explode`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.explode.html), for a column that holds lists, and the user guide's [merging](https://pandas.pydata.org/docs/user_guide/merging.html), its part on `merge`, for joining two tables on a column.
- In that topic's worked example, the shop's support inbox:
  - its help centre, loaded by [`helpdesk/articles.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/helpdesk/articles.py): a table of articles too, on clean data, with no versions and no dates;
  - its keyword search over the help centre, [`helpdesk/search.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/helpdesk/search.py), and its tests, [`tests/test_search.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/tests/test_search.py), which check that the results come ranked by score, and what a query with no known word returns.

### Pull request (voluntary, for feedback)

From a branch of its own, such as `step-3`, with only this step's work: `03_keyword_search.ipynb`, the search in `regassist/` and its tests. Not in this step: the reader's candidates (step 4), and embeddings and vector search (a later step). Its description says that it answers step 3, and what you are unsure of.
