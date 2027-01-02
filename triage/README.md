# The triage

Reading the inbox shows what kinds of messages arrive ([Cleaning the inbox](../00_cleaning_the_inbox.ipynb), *The categories*). Eight kinds cover them, and the assistant sorts every message into one: the category decides what happens next (a question about the regulations goes on to the search for articles; anything else goes to a person), and, once a model sorts the messages, its category is the answer that can be checked most simply.

## Files

| File | Content |
| --- | --- |
| `categories.json` | The eight categories, each with an id, a name, a description and examples; and the rules for borderline cases |
| `category_labels.jsonl` | The category of each of the 120 labelled messages of the inbox, one JSON object per line: `id`, `category` |

The messages are synthetic, and so are their labels: each message was written to ask one kind of question, and its category is the one that the descriptions and the rules give to that question. The labels are the reference that a model's category is compared with ([what the labels are for](../inbox/README.md#expected-output)). `with_category_labels`, in `regassist/inbox.py`, adds them to the inbox as the column `expected_category`.

## The categories

| Id | What it covers |
| --- | --- |
| `sittings` | How many times a module can be assessed, renouncing a sitting, extraordinary sittings |
| `assessment` | How modules are assessed and graded |
| `company_training` | The period of training in a company |
| `recognition` | Having modules recognised from other studies or from accredited competences |
| `access` | Requirements to enter a cycle or a specialisation course, admission, enrolling in single modules, how many years one can stay enrolled |
| `certificates` | Which title a course leads to, certificates, free exams for a title, what a title gives access to |
| `organisation` | Duration and structure of the studies, modalities, ratios, tutoring |
| `other` | Anything that is not a question about the regulations |

A question about the studies keeps its category even when no article of the corpus answers it: the date of an exam is `assessment`, and the hours of a module are `organisation`.

`categories.json` holds the full descriptions and the borderline rules, which the instructions given to a model that sorts the messages can quote.

## Corrected labels

Until January 2027, 14 of the 120 labelled messages had one wrong label. The errors had been put there on purpose, for whoever used the repository to find them. This page warned that labels can be wrong, but not that these were, and when the assistant and a label disagreed, it wasn't clear which of the two was wrong. These are the corrections, each decided by reading the message next to the descriptions above or next to the articles. The labels of the other 106 messages were checked too, one kind of question at a time, and none changed. If your copy still has the old labels, update it.

The three messages with a wrong article also expect another one, which was right and stays.

| Message | Label | It said | It says | Why |
| --- | --- | --- | --- | --- |
| `m0020` | category | `assessment` | `sittings` | It asks whether there is a limit of sittings |
| `m0029` | category | `recognition` | `company_training` | The exemption from company training: first borderline rule |
| `m0043` | category | `certificates` | `access` | It asks which title gives access to the course |
| `m0078` | category | `assessment` | `sittings` | It asks about renouncing a sitting |
| `m0082` | article | RD 659/2023, art. 123 | RD 659/2023, art. 125 | It asks for an extraordinary sitting: article 125 says who can have one, and article 123 doesn't mention them |
| `m0091` | category | `recognition` | `company_training` | It repeats `m0090`, about repeating the company training |
| `m0100` | article | LO 3/2022, art. 26 | RD 659/2023, art. 18 | It asks whether an online student's final exams are in person: article 18 says so in its paragraph 12, and article 26 doesn't mention it |
| `m0119` | category | `access` | `certificates` | It asks for a certificate of the modules passed |
| `m0125` | category | `sittings` | `assessment` | It asks whether the final exam is in person |
| `m0170` | article | RD 659/2023, art. 159 | RD 659/2023, art. 161 | It asks how much work experience exempts from company training: article 161 sets it, and article 159 is about how long the training lasts |
| `m0283` | category | `recognition` | `company_training` | It asks about the paid regime of company training |
| `m0339` | category | `sittings` | `assessment` | It asks whether a 4.5 is rounded up |
| `m0341` | category | `access` | `certificates` | Its first question is the name of the title |
| `m0356` | category | `sittings` | `assessment` | It asks whether a distance student's exams are in person |
