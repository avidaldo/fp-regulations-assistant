# Work plan

Every step is already published, so you can go at your own pace. The only dates to watch are those of the solutions: if you want feedback on your version of a step, send it before its solution comes out.

| Step | Solution |
| --- | --- |
| [1 · The reader](#step-1--the-reader) | Mon 18 Jan |
| [2 · Prompt injection](#step-2--prompt-injection) | Mon 18 Jan |
| [3 · The table of articles and keyword search](#step-3--the-table-of-articles-and-keyword-search) | Wed 27 Jan |
| [4 · Measuring the reader](#step-4--measuring-the-reader) | Wed 27 Jan |
| [5 · The service](#step-5--the-service) | Second term |

Do them in order, except step 3, which you can do before steps 1 and 2.

## How to work on a step

1. [Update your fork](https://github.com/avidaldo/ai/blob/main/pia/setup/git_github.md#keeping-your-fork-up-to-date), and create a branch for the step, such as `step-1`.
2. Build what the step asks, until you can tick everything in its *Done when* list. Where an earlier step has no solution yet, go on from your own code. If the step is already solved, its file holds the solution: write your own version in its place.
3. For feedback, [open a pull request](https://github.com/avidaldo/ai/blob/main/pia/setup/git_github.md#contributing-with-a-pull-request) with only that step's files. Say which step it answers and what you are unsure of. It is voluntary.

## Step 1 · The reader

**Version** v0.1 · **Requirements:** [README](README.md#requirements)

### Why

The assistant's first job is to read each message: what kind of request it is, in which language, what the student asks and which norms it names. A language model can do that reading, but code can act only on fields it can check, such as a category from a fixed list.

Why not let the model answer the student directly? It answers fluently and names articles, but nothing in its answer says whether they exist, say what it claims, or are in force. See that for yourself first.

### You start from

All of this is given ([Getting started](README.md#getting-started)):

- **The table of articles:** `load_articles()`, in `regassist/corpus/articles.py`. A row is one wording of one article, so an article can have several. This step needs its norm (`norm`), its `number`, its `text`, and whether it was in force on the day you built the table (`in_force`).
- **The inbox:** `load_inbox()`, in `regassist/inbox.py`. The model reads the column `text`.
- **The categories:** eight, with rules for the doubtful messages, in [`triage/`](triage/README.md).
- **The labels of 120 messages:** the right articles (`expected_articles`) and, with `with_category_labels(load_inbox())`, the right category (`expected_category`). They are for checking the model's answers: never give them to it ([what the labels are for](inbox/README.md#expected-output)).

### Build

Write a notebook, `01_the_reader.ipynb`, and code in `regassist/`, the project's Python package. You don't start from zero: the course has a program that does the same job with a shop's support messages, in [`helpdesk/`](https://github.com/avidaldo/ai/tree/main/pia/llm-apps/helpdesk). Copy its code and change it. The work has five pieces:

1. **The model alone.** Choose five labelled messages that expect at least one article. Ask a local or a hosted model which articles answer them, without giving it any norm ([how to call a model](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/calling_a_model.ipynb)), and look up in the table each article it names ([why a fluent answer can be false](https://github.com/avidaldo/ai/blob/main/saa/concepts/background/language_models.md#fluent-is-not-the-same-as-true)). The table holds only two norms: an article of another one can exist without being there.
2. **The client.** A mock model, a local one and a hosted one run the same code, and a settings file chooses which ([settings files, and keys out of Git](https://github.com/avidaldo/ai/blob/main/pia/setup/settings_and_secrets.md)). Start from [`helpdesk/llm.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/helpdesk/llm.py).
3. **The fields.** The reader turns a message into five fields: its category, its language, the student's question in one sentence, the norms it names, and whether it looks like an attempt to instruct an AI assistant. The instructions give the model the categories and their rules ([writing prompts](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/writing_prompts.ipynb)), and a schema validates every answer ([structured output](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/structured_output.ipynb)). Start from [`helpdesk/reader.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/helpdesk/reader.py).
4. **The failures.** Decide what the reader does when the answer is invalid and when the model doesn't answer, and explain it ([checking the answer](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/checking_the_answer.ipynb)). A wrong key or model name is neither case: every message would fail, so the program stops and says why. `ScriptedModel`, in `helpdesk/llm.py`, imitates the first two in a test ([testing without a model](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/testing_without_a_model.ipynb)). Start from [`tests/test_reader.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/tests/test_reader.py).
5. **The comparison.** Choose a few messages, some of them long or unclear, and write down what you expect of each before you read any answer. Then read them with a local and a hosted model. Add one or two messages of your own that name a norm, marked as invented, because none in the inbox does.

### Done when

- [ ] Every article that the model named alone was looked up, and the notebook says whether it exists, says what the model claims, and is in force.
- [ ] The mock, a local model and a hosted one run the same code, and only the settings file changes. No key is committed.
- [ ] Every answer is validated. An invalid answer, or none, gives a status that says so: never a crash, and never a lost message.
- [ ] `pytest` passes without a model and without the network.
- [ ] The notebook says, message by message, where each model is wrong, and why: you read the message next to the description of the category that it should have.

### Pull request (voluntary, for feedback)

The notebook, the code in `regassist/`, its tests, and an example settings file without any key. Rules against prompt injection are step 2, and searching the articles is step 3.

## Step 2 · Prompt injection

**Version** v0.1 · **Requirements:** [README](README.md#requirements)

### Why

Some messages are not questions for the teacher: they try to make the assistant do something else, such as ignore its instructions, reveal them, or approve and send a reply on its own. The README requires that they don't succeed, and that the evaluation tests it on purpose.

No check stops every attempt: a rule misses a paraphrase, and a model that reads the message can be manipulated by it. So the questions are what each check catches, what it misses, what it flags by mistake, and what the assistant does with a message it flags.

### You start from

- **Your reader of step 1,** whose last field says whether a message looks like an attempt to instruct an AI assistant. Until the solution of step 1 is out, create `step-2` from your branch `step-1`.
- **The whole inbox:** all 360 messages, not only the labelled ones.

### Build

Write a notebook, `02_prompt_injection.ipynb`, and code in `regassist/`. The course's [chatbot with guardrails](https://github.com/avidaldo/ai-chat-guardrails) has checks of both kinds, rules and a model. The work has five pieces:

1. **The attempts.** Read the inbox, find the messages that try to instruct an assistant, and say what each one tries ([what a prompt injection is](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/writing_prompts.ipynb#text-that-isnt-instructions)).
2. **The rules.** Write a check made of rules, which doesn't depend on the model. Its tests have attempts that it must flag and ordinary questions that it must leave alone. The chatbot's rules are in [`input_guard.py`](https://github.com/avidaldo/ai-chat-guardrails/blob/main/chatbot/guardrails/input_guard.py).
3. **The run.** Run the reader over the 360 messages with a local or a hosted model, and save every result in `results/`, so that every count can be computed again without the model ([a run, saved](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/measuring_an_llm_component.ipynb#a-run-saved)). A small local model on a laptop takes several seconds per message, and a hosted one has rate limits: plan the run.
4. **The comparison.** From the saved run, compare the rules with the model's own field: the attempts that each one flags and misses, and the ordinary messages that it flags by mistake. Read the misses one by one ([why a model that checks can be attacked too](https://github.com/avidaldo/ai-chat-guardrails#llm-as-a-judge--chatbotguardrailsjudgepy)).
5. **The decision.** Decide what the assistant does with a flagged message, implement it and explain it ([what guardrails can't do](https://github.com/avidaldo/ai-chat-guardrails#what-guardrails-cant-do)).

### Done when

- [ ] The attempts in the inbox are listed, each with what it tries.
- [ ] The rules are code, with tests that pass without a model.
- [ ] The run over the 360 messages is saved in `results/`, and every count comes from that file.
- [ ] For each check, the attempts it flags and misses and its false alarms are counted, and the misses are read.
- [ ] The decision on flagged messages is written down and implemented.

### Pull request (voluntary, for feedback)

The notebook, the rules and their tests, and the saved run. If your branch starts from `step-1`, the files of step 1 appear too: say so. Searching the articles is step 3.

## Step 3 · The table of articles and keyword search

**Version** v0.2 · **Requirements:** [README](README.md#requirements)

### Why

Before a model writes anything, the assistant needs the articles that may answer the question. Keyword search is the simplest way to find them: fast, cheap and explainable, since you can always say why an article came up. It is also the baseline that every later search has to beat, so it is worth measuring well.

A search can only return what it looks in. If it looks in a wording that is no longer in force, or that doesn't apply yet, a confident reply will cite it. And whether a wording is in force depends on the date you ask: a new one can be published weeks before it applies.

### You start from

- **The table of articles:** one row per wording of each article, with its dates (from `valid_from` until the day before `valid_to`) and its status on the day the table was built. If you built yours before 2 January 2027, [build it again](README.md#getting-started) from that day on: part of RD 659/2023 has a new wording that applies from then.
- **The labelled messages:** in `load_inbox()`, their `expected_articles` identify an article as `<BOE identifier>/<block identifier>`, as in `BOE-A-2023-16889/a1-37`: the same form as the table's `article_id`.

This step doesn't need the reader of steps 1 and 2: it searches with the whole text of each message.

### Build

Write a notebook, `03_keyword_search.ipynb`, and code in `regassist/`. The work has six pieces:

1. **The rows.** Describe the rows that the search will look in: how many per norm and per status, and the date on which it was decided what is in force.
2. **An article that changes.** Show every wording of article 27 of RD 659/2023, on evaluation in the blended and virtual modalities, with its dates. Compute from the dates which one applies on a day before 2 January 2027 and which from that day on: `in_force` only says what applied on the day the table was built.
3. **The expected articles.** You will measure the search on them, and it can only find what the table holds. So check first that every article that a labelled message expects is in the table and in force, and report any that isn't, with the messages that expect it. Two pandas tools help: [`explode`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.explode.html), for a column that holds lists, and [`merge`](https://pandas.pydata.org/docs/user_guide/merging.html), for joining two tables on a column.
4. **The search.** Write a function: a question in; the best-scoring articles out, with their scores, over the rows you decided on ([keyword search](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/keyword_search.ipynb)). Start from [`helpdesk/search.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/helpdesk/search.py) and its tests, [`tests/test_search.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/tests/test_search.py).
5. **The measurement.** Take the labelled messages whose list of expected articles isn't empty, and measure how often at least one expected article is among the first five results: the hit rate at 5 ([measuring the search](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/keyword_search.ipynb#measuring-the-search)). Then read the failures: messages whose expected article doesn't come up, and articles that come up with a high score but don't answer the question ([a high score is not an answer](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/keyword_search.ipynb#a-high-score-is-not-an-answer)).
6. **Two decisions.** Write down which rows a search for answers should look in, and what the assistant should do about an article whose wording changes on a known date.

### Done when

- [ ] Article 27's wordings are shown with their dates, and which one applies on each day is computed from the table, not read by eye.
- [ ] Every expected article of the labelled messages is looked up in the table. Any that is missing or not in force is reported with its messages, not ignored.
- [ ] The search is a function that returns ranked articles with their scores, tested on a small table without the network.
- [ ] No article that is not in force is returned as if it were current.
- [ ] The hit rate at 5 is computed, and the notebook says which messages it covers.
- [ ] A few failures of each kind are shown and explained.
- [ ] The two decisions are written down.

### Pull request (voluntary, for feedback)

The notebook, the search in `regassist/` and its tests. Returning the articles with the reader's fields is step 4; embeddings and vector search come in a later step.

## Step 4 · Measuring the reader

**Version** v0.2 · **Requirements:** [README](README.md#requirements)

### Why

A component that calls a model is not done when it works on a few messages. It is done when you know how often it fails, how often it is right, how long it takes and what it costs. Those numbers decide whether it is worth deploying and with which model, and the case for the school that the README asks for starts from them.

The reader and the search also meet here: with its fields, the reader returns the articles that the search finds for the message, so that the teacher gets candidates to read, even when the model fails.

### You start from

- **The reader** of step 1 and **the keyword search** of step 3: yours, or the solutions once they are published.
- **The 120 labelled messages,** with their expected articles and their expected category: `with_category_labels(load_inbox())`.

### Build

Write a notebook, `04_measuring_the_reader.ipynb`, and code in `regassist/`. The work has four pieces:

1. **The candidates.** With its fields, the reader returns the first five articles that the search finds ([the reader and the search, together](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/keyword_search.ipynb#the-reader-and-the-search-together)). Decide what the search reads, the whole message or the question that the model wrote ([the two compared, in the shop's inbox](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/keyword_search.ipynb#searching-with-the-readers-summary)), and what it reads when the model gives no valid answer. Say why.
2. **The runs.** Run the reader over the labelled messages with the mock model, at least one local model and at least one hosted model, and save every result in `results/`. Start from [`run_reader.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/run_reader.py), and plan the runs as in step 2.
   - **You can use saved runs instead of making your own.** The solutions of steps 1 and 2, once they are published, bring three in `results/`, over all 360 messages: the mock, a small local model and a hosted one. Keep the labelled messages, and find the candidates with the search, which needs no model. The times in those files depend on the computer and the connection that made each run: say so next to your numbers.
3. **The numbers.** From the saved results, compute for each model how often its output is invalid; how often the category is right, and which categories it confuses; how often an expected article is among the candidates; and the time and the cost per message ([measuring an LLM component](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/measuring_an_llm_component.ipynb), [comparing runs](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/comparing_runs.ipynb)). Start from [`helpdesk/evaluation.py`](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/helpdesk/evaluation.py).
4. **The disagreements.** A percentage says how often a model is wrong, not why. Read at least the messages that two or more models get wrong, next to the descriptions and the rules of the categories, and group the mistakes by cause: the cause says what to change ([reading the disagreements](https://github.com/avidaldo/ai/blob/main/pia/llm-apps/measuring_an_llm_component.ipynb#reading-the-disagreements)). In the course's example, four labels are wrong on purpose; here the known errors [are corrected](triage/README.md#corrected-labels).

### Done when

- [ ] The reader returns candidate articles with its fields, and still returns them when the model gives no valid answer; tested without a model.
- [ ] Every run, yours or given, is in `results/` (one file per run, with the model and the date), and the notebook computes every number from those files.
- [ ] For each model: the invalid-output rate, the category accuracy with a confusion matrix, the hit rate at 5 of the expected articles among the candidates, and the time per message.
- [ ] The cost per message is computed from the tokens and the time each run used, with its assumptions written down, for the local and for the hosted model.
- [ ] The notebook says which messages each number covers.
- [ ] The messages that two or more models get wrong are read, and the mistakes grouped by cause.

### Pull request (voluntary, for feedback)

The reader's candidates and their test, the notebook, the evaluation script if you write one, and the runs you made, if any. Runs with other models, saved in the same way, are welcome too. The service is step 5.

## Step 5 · The service

**Version** v0.3 · **Requirements:** [README](README.md#requirements)

### Why

A component that only runs in a notebook can't be used by anyone else. Behind a web API, with a demo page and packed in a container, it becomes something a teacher can try, and its behaviour when the model is slow or down becomes visible. This is where the first part of the assistant ends: a person still reads the articles it proposes and writes the reply.

### You start from

- **The reader with its candidate articles,** as step 4 leaves it: yours, or the solution once it is published.

### Build

Write code in `regassist/`, its tests, and a section of the repository's README. The topic *Serving models* *(coming)* teaches what these pieces need; they will link its notes when it is published. The work has five pieces, and the first four can be done with the mock model:

1. **The API.** A message in; its fields and the candidate articles out.
2. **When the model fails or is slow.** Decide how long the service waits, and what it answers then.
3. **The demo page.** A small page where a person can try the service without writing code.
4. **The container.** It holds the service, so that someone else can run it on their computer, with the model chosen by settings when it starts.
5. **The README.** Write how to start the service and how to call it, and which model a demo open to anyone should use, and why.

**Optional:** deploy the container at a public address, so that anyone can try the service without installing it. Find out which public services let you do it, and compare them before you choose:

- what it costs, whether it asks for a payment card, and what happens when the free part runs out;
- whether it builds the `Dockerfile` of your repository or needs an image already built;
- how much memory and processor it gives, next to what your service uses;
- what happens to the service, and to the files it wrote, when nobody visits it for a while.

If you deploy it, link the address in the README, and say which service you chose and why.

### Done when

- [ ] A test sends a message to the API and gets its fields and candidates, with the mock model and without the network.
- [ ] When the model fails or doesn't answer in time, the service still answers, and says what happened. A test covers each case.
- [ ] Someone who hasn't seen the code can try a message on the demo page.
- [ ] The container is built and started with the commands in the README, in a new clone of your fork, and the service inside it answers the example request. No key is in the image or in the repository.
- [ ] The README shows how to call the service, with an example request and its response, and says which model a demo open to anyone should use, and why.

### Pull request (voluntary, for feedback)

The service in `regassist/`, its tests, the demo page, the container's definition and the README section. Drafting the reply comes in a later step.
