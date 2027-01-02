# The inbox

`inbox.jsonl` holds 360 synthetic messages that students of vocational training (FP) in Galicia might send to a teacher about the regulations, in Spanish and Galician, with a few in other languages. They were invented for this repository: no message comes from a real person, and the names and contact details in them are made up.

The file imitates an export from a real mailbox, problems included, with one field that no mailbox has: `expected_articles`, a label ([what the labels are for](#expected-output)).

## Fields

One JSON object per line:

| Field | Content |
| --- | --- |
| `id` | the message identifier, `m0001` to `m0360` |
| `received_at` | when it arrived |
| `sender` | a pseudonymous identifier of the student, `s001` to `s140` |
| `subject` | the subject line, possibly empty |
| `body` | the text of the message |
| `expected_articles` | for labelled messages: the articles that answer the message; otherwise `null` |

## Expected output

A real mailbox has no labels: the assistant receives only the message. The labels of 120 messages imitate what a school would do before using the assistant: take past messages and write down the right answer to each. The messages here are synthetic, and each was written to ask one kind of question: its labels are the answer to that question. They don't train the model. They are the answer key that the assistant's output is compared with, to know how often it is right.

When the assistant and a label disagree, read the message next to the articles, or next to the descriptions of the categories: that shows what the assistant misunderstood. If you still think that the label is wrong, open an issue that says which one and why. The labels had some errors until January 2027: [what was corrected](../triage/README.md#corrected-labels).

Here, the label of a message is the list of articles that answer it: what the assistant should find. The list isn't exhaustive, because another article sometimes repeats the same rule. Some messages ask two unrelated questions, the second introduced by "Y otra cosa:" or "E outra cousa:". For those, `expected_articles` lists only the articles that answer the first question. The second still needs an answer, but the label says nothing about it. The same 120 messages have a second label, their category, in [`triage/`](../triage/README.md).

`expected_articles` covers only the two state norms of the first version of the corpus, Ley Orgánica 3/2022 and Real Decreto 659/2023: a question answered only by a Galician norm, or by no norm at all, has an empty list.

An article is identified by the norm's BOE identifier and the identifier the BOE consolidated-legislation API gives the block: `BOE-A-2023-16889/a1-37` is article 125 of Real Decreto 659/2023. Block identifiers are not article numbers.
