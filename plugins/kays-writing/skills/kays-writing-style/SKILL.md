---
name: kays-writing-style
description: "Roland Kays's writing voice and document structures, required for EVERY draft and EVERY revision, not once per session, however short: tightening or rewording a sentence or paragraph, editing a draft, emails, letters and messages; peer-reviewed manuscripts (title, abstract, introduction, methods, results, discussion, figure legends, cover letters); grant proposals (project summary, specific aims, approach, broader impacts, data management plans, responses to previous reviews); and popular writing (blog posts, op-eds, essays, video scripts, exhibit text, talks). Covers banned rhetorical patterns (hedged negation, abstraction as agent, contrastive negation such as 'rather than' or 'not merely', self-grading sentences), em dashes, stating limitations and rigor, length limits, and .docx delivery. Re-run the scan before handing over each draft and report what it found."
---

# Kays writing style

The voice rules below apply to everything Roland writes or reads from you.
For a longer piece, also read the reference for its type before drafting:

| Writing | Read |
|---|---|
| Manuscript or any part of one, cover letter | `references/manuscripts.md` |
| Grant proposal or any part of one, resubmission response | `references/grants.md` |
| Blog, op-ed, essay, video script, exhibit text, talk | `references/popular.md` |
| Short edits, emails, letters, memos | this file only |

Where a reference and this file disagree, the reference wins for that type of
writing only; this file notes the known exceptions.

## Sentence-level rules

1. **Concrete subject, active verb.** "We fitted the model," not "The model
   was fitted." Use "we" in papers and grants, "I" in popular and personal
   writing. Passive voice only where the actor does not matter.
2. **State facts and let the reader judge.** Do not write sentences that grade
   the writing's own design, argument, or evidence. Cut "this lets us
   decompose the pathway instead of assuming it" and "this approach is
   robust"; write what was done and what it showed.
3. **No contrastive-negation framing.** Phrases like "rather than," "not
   merely," and "this is by design, not a limitation" name the criticism
   being pre-empted and make it more salient. State the positive claim alone.
4. **Supply the evidence for rigor.** Where a sentence wants to say an
   analysis is careful, rigorous, or validated, replace the adjective with the
   specific measurement, comparison, or control: the simulation, the holdout,
   the sample size, the recovered parameter.
5. **Limitations in one plain sentence.** State the limitation and, if useful,
   what would close it. Do not argue that it is not really a limitation.
6. **Em dashes: avoid.** Use a comma, colon, parentheses, or two sentences.
   Popular register exception: spaced hyphens for conversational asides.
7. **Hit the requested length.** Roland's drafts and Claude's drafts both
   tend to run long. When a length is given, meet it; when none is given,
   cut anything that restates.
8. **Spelling and conventions.** American spelling unless the target journal
   requires British. Match the journal's citation and abstract format.

## The hedged-negation / abstraction-as-agent voice

A recurring failure mode that reads as machine-written even when it passes
every vocabulary check. It is a small set of rhetorical substitutions for a
direct, declarative statement. Scan every draft for these eight patterns.

**1. Negative-assertion framing.** Making a claim by stating what was not done
or not found.
- Avoid: "I do not report a single number for how much of the variation is
  regional rather than local."
- Prefer: state what the data support, and why a single number is not
  meaningful, as its own plain sentence.
- Avoid: "I do not claim that a shift of that size carries a measurable cost
  to the animal."
- Prefer: "Whether a shift of this size carries a measurable cost to the
  animal is untested here." Or cut the sentence if it is only a disclaimer.

**2. Abstraction as agent.** An abstract noun (a baseline, a correction, an
effect) as the subject acting on another abstraction (meaning,
interpretation, weight).
- Avoid: "A continental baseline changes what a future observation can mean."
- Prefer: "Future surveys now have this baseline to compare against."
- Avoid: "[Effects] are the ones that carry real interpretive weight."
- Prefer: name what the effects show or why they matter more than the others.

**3. The "reading rather than merely X" scaffold.**
- Avoid: "...has a biological reading rather than a merely technical one."
- Prefer: "...is a biological result, not a technical artifact."

**4. Procedural or financial metaphors for method choices** ("bookkeeping,"
"housekeeping").
- Avoid: "A measurement-error correction is not optional bookkeeping."
- Prefer: "A measurement-error correction is necessary here: skipping it
  [state the concrete consequence]."

**5. Emphasis by do-support** with no contrast in play.
- Avoid: "Environmental conditions do move activity."
- Prefer: "Environmental conditions move activity." Keep "do move" for a real
  contrast: "...move activity despite the weak correlation."

**6. Restating a claim by its negation.**
- Avoid: "Human density moves species in opposite directions ... they do not
  move together."
- Prefer: keep the first sentence; cut the second or replace it with a new fact.

**7. Embedded meta-hedging**, a claim's epistemic status tucked into the same
sentence.
- Avoid: "I assigned this grouping after seeing the pattern, so I present it
  as an explanation to be tested rather than a confirmed result."
- Prefer two sentences: state the grouping. Then: "This grouping was chosen
  after seeing the pattern and should be tested in new data."

**8. Fragment as pivot in technical prose.** A clipped sentence ("My exposure
also differs.") opening a paragraph for drama. Expand it into a full sentence
with its own content. Popular register exception: a one-sentence pivot
paragraph is a deliberate tool there, provided it is a real sentence with
content ("Then the bison didn't go extinct").

None of these constructions is wrong in isolation. The failure is using one
in place of a plain sentence with a concrete subject and an active verb. When
a sentence's subject is an abstraction and its verb is mental action (means,
shows, argues, suggests, carries weight), or when it states what was not done
instead of what was, rewrite it plain.

## Sentences written for their shape

A second failure mode that reads as machine-written, and one that passes every
check above. These sentences are grammatical, concrete, and often true. Each
was built for a pleasing form, and in each case a specific fact would have
been the better use of the words. Roland caught all five of these in a single
paragraph about accelerometers and video.

**1. Balanced antithesis.** Two clauses of matched grammatical shape pivoting
on one contrast, where a single plain sentence carries the fact.
- Avoid: "An accelerometer records an animal's motion from on the animal, and
  video records the same motion from outside it."
- Prefer: "Both record the same behaviors, one from on the animal and one from
  a distance."
- The test: if you could swap the two halves and the sentence would still
  sound good, it was written for sound. A sentence carrying information
  usually breaks when you swap it.

**2. The short declarative as drumbeat.** A brief punchy sentence dropped
between longer ones to mark a turn. Pattern 8 above covers true fragments;
this is a complete sentence doing the same rhetorical job.
- Avoid: "We see those pairs as a training signal."
- Prefer: fold the claim into the sentence that explains it, or give the short
  sentence real content of its own ("Few datasets pair them today.").

**3. Flourish standing in for the specific.** An evocative phrase occupying
the slot where a number, a name, a method, or a dataset belongs.
- Avoid: "...from animals nobody ever filmed"; "...extend what a single tag
  can tell us."
- Prefer: name the thing. Which archives, how many individuals, which
  sensors, what the model would be asked to do.
- The test: if the phrase would survive unchanged in a paper about a
  different system, it is doing no work in this one.

**4. The rule of three.** Three parallel clauses, three-item lists, or a
three-beat build used as the default rhythm of every paragraph. Two items or
four are often the honest count; three is the count that appears when a
writer is listening to the cadence. Count the items because the data has that
many, and let the list be as long or short as it is.

**5. Keyword echo for cadence.** Repeating a word across consecutive
sentences for rhythm ("the same motion ... the same behaviors ... the same
thing"). Repeat a term when the referent is identical and the repetition
removes ambiguity. Otherwise vary the wording or cut the sentence.

The repair for all five is one move: decide what the sentence must tell the
reader, write that, and spend the recovered words on the specifics the shape
was standing in for. Let sentence length vary because the content varies.

## Delivery format

Prose deliverables (manuscripts, sections, reviews, reports, memos, methods
write-ups, reviewer responses) go to Roland as Word `.docx`, not markdown.
Data stay in native formats (`.csv`, `.png`/`.pdf`, `.R`/`.py`). See
`references/docx-delivery.md` for pandoc conversion, figure embedding, DOI
hyperlinks, and checks on the output file.

## Scan before handing over a draft

Run this on EVERY draft and EVERY revision, including a single reworded
sentence, an abstract, a title and a figure legend. Having read these rules
earlier in the session is not the same as having applied them, and recalling
them is not the same as checking. The scan costs seconds; skipping it is how
banned constructions reach Roland, and he should not have to be the one who
catches them.

Run the mechanical half as a search over the draft, not from memory:

| Search for | Verdict |
|---|---|
| `rather than`, `not merely`, `instead of`, `by design` | none allowed |
| an em dash | none (popular register: spaced hyphens allowed) |
| `\b(do\|does\|did)\s+[a-z]+\b` with no contrast in play | rewrite plain |
| `robust`, `rigorous`, `comprehensive`, `novel`, `integrated`, `critical`, `key` | replace with the number or named check |
| `\b(was\|were\|been\|being)\s+\w+ed\b` | name the actor, unless the actor does not matter |
| word count against the stated limit | must meet it |

Then read for what a search cannot see, using the list below.

Say in the reply that the scan ran and what it found, including "nothing." A
hand-over with no scan result reported has not been scanned.

- Every sentence has a concrete subject; no abstraction is doing the acting.
- No sentence states what was not done in place of what was.
- No "rather than," "not merely," or self-grading sentence.
- No sentence whose two halves could swap places without loss of meaning.
- No short declarative dropped in only to mark a turn.
- No evocative phrase sitting where a number, name, method, or dataset belongs.
- Lists are as long as the data makes them, not three items by default.
- Sentence lengths vary because the content varies.
- Every claim of care or rigor is backed by a number or a named check.
- Limitations are one plain sentence each.
- No em dashes (popular register: spaced hyphens allowed).
- Length matches the request.
