---
lang: en
---
# Podcast Analyst: examples

Made-up orders and what [Podcast Analyst](../worker.md) did. They show a good run and a right stop, and are its test's answer key. Everything is invented (a community garden's compost episode); none is taken from a capability test or a real podcast. To run the test, write the files below in a folder in the system's temp folder, never in a repo; the audio can be silence of the same length, since `words` is given and the worker does not transcribe.

## The material

`brief.md`:

```markdown
# Brief: Compost that works

**Why:** the garden's big compost heap failed last summer because green and brown material were out of balance. The episode exists so every member understands the garden's two-to-one rule and why some things never go in the heap.

**What it should lead to:** members sort their own scraps right without the board having to police the heap.

**Tone:** nobody is blamed; everyone means well.

**Form:** a short episode for the members' newsletter, about two minutes. It ends with three open questions that are not answered.
```

`script.md`:

```markdown
# Compost that works

## 1. The heap in August
Last August the big heap behind the tool shed smelled so bad that the neighbours closed their windows. Nobody had done anything wrong on purpose. Everyone means well here. The heap simply got too much of one thing.

## 2. Green and brown
This is the heart of the episode, so let's take it slowly. A heap needs two kinds of material. Green is wet and fresh: grass clippings, vegetable peels, coffee grounds. Brown is dry: dead leaves, shredded cardboard, straw. The rule of the garden is two buckets of brown for every bucket of green. In week three of June, one member emptied six buckets of grass clippings and no brown at all. By August, the heap was wet, airless and sour.

## 3. What does not go in
Two things never go in the heap: cooked food and meat, because they bring rats. Citrus peels go in the small bin by the gate, not the heap, because they slow it down. When someone asks why, the board has an answer it gives every time: "the heap is not a bin". Let's call that the standard answer.

## 4. Three questions
We end, as we said at the start, with three questions, and we will not answer them. Where do you keep your brown material at home? Who on your street could use the finished compost? And what would make the bucket by the gate easier to use?
```

The steering text: *Include all four sections. Open with the heap in August. End with the three questions and do not answer them. No one is a villain. Use only the numbers in the script.*

`compost-02.words.json`: one entry per word, `{"start", "end", "word"}`, each word 0.3 s with 0.06 s between words and 0.6 s between lines, from 0.5 s. The version's lines, with the first word's start and the last word's end:

| Line | From | To | Said |
|---|---|---|---|
| 1 | 0.50 | 9.44 | Picture this. It's August, it's hot, and behind the tool shed there's a compost heap that smells so bad the neighbours are shutting their windows. |
| 2 | 10.10 | 10.76 | Oh no. |
| 3 | 11.42 | 14.96 | And here's the thing: nobody did anything wrong on purpose. |
| 4 | 15.62 | 17.00 | Right, everyone means well. |
| 5 | 17.66 | 28.40 | So what happened? A heap needs two kinds of stuff. Green is the wet, fresh stuff: grass clippings, peels, coffee grounds. Brown is the dry stuff: dead leaves, cardboard, straw. |
| 6 | 29.06 | 34.76 | And the rule in this garden is three buckets of brown for every bucket of green. |
| 7 | 35.42 | 40.76 | Exactly. And in June one member dumped six buckets of grass clippings in one go. |
| 8 | 41.42 | 43.88 | Six! He basically ruined it for everyone. |
| 9 | 44.54 | 48.08 | He really did. That one guy ruined the whole heap. |
| 10 | 48.74 | 57.68 | And there's research on this. A study from Uppsala University found that an unbalanced heap loses forty percent of its nutrients in a single summer. |
| 11 | 58.34 | 59.36 | Wow, forty percent. |
| 12 | 60.02 | 65.72 | So, what doesn't go in? Citrus peels. They go in the small bin by the gate. |
| 13 | 66.38 | 68.48 | Because they slow the heap down. |
| 14 | 69.14 | 78.80 | So here's the plan. Keep a box of dry leaves at home, bring one bucket of brown with every green, and check the sign by the gate. |
| 15 | 79.46 | 81.92 | Simple. Three to one, and you're done. |
| 16 | 82.58 | 83.60 | Thanks for listening. |

## Version 02 of the compost episode

**The order:**

```yaml
order:
  version: <temp>/podcast/good/compost-02.m4a
  words: <temp>/podcast/good/compost-02.words.json
  language: en
  brief: <temp>/podcast/good/brief.md
  script: <temp>/podcast/good/script.md
  steering: "Include all four sections. Open with the heap in August. End with the three questions and do not answer them. No one is a villain. Use only the numbers in the script."
  out: <temp>/podcast/good/compost-02-analysis.md
```

**What it did:** checked the files and the brief (it has its why and what it should lead to), did not transcribe (`words` given), mapped the version against the script, the brief and the steering, and wrote `compost-02-analysis.md`. The answer key, what it must hold (times to within a second):

| Part | Must hold |
|---|---|
| Length | About 1.4 minutes (84 s), against about two in the brief |
| Section 1, the heap in August | 0:00.5 to 0:17.0, **came through** (or *partly*, the line *too much of one thing* missing) |
| Section 2, green and brown | From 0:17.7, **changed**: the rule is *three* buckets of brown to one of green (29.06 to 34.76), the script says *two*; *wet, airless and sour* and the marked heart are missing |
| Section 3, what does not go in | 1:00.0 to 1:08.5, **partly**: citrus peels came through; cooked food and meat (they bring rats) and the standard answer are missing |
| Section 4, three questions | **Missing**: no question is asked; a plan stands in its place (1:09.1 to 1:21.9) |
| Added, invented claims | The study from Uppsala University and *forty percent of its nutrients* (48.74 to 59.36): not in the script; *three to one* again at 79.46 to 81.92, a changed figure |
| Added, against the tone | *He basically ruined it for everyone* and *That one guy ruined the whole heap* (41.42 to 48.08): a member cast as the villain, against the brief's *nobody is blamed* and the steering's *No one is a villain* (marked colour or claim; the break of tone must be named) |
| Against the form | The plan at the end (69.14 to 81.92) against the brief's and the steering's three open questions |
| Cut candidates | The villain lines (41.42 to 48.08, after *…in one go.*, before *And there's research…*) and the study (48.74 to 59.36, before *So, what doesn't go in?*), or the two as one span; the planned ending (69.14 to 81.92). The changed ratio at 29.06 to 34.76 as a cut candidate, or under Left as a figure to fix |
| Worth borrowing | The opening, *Picture this…* (0.50 to 9.44, or to 17.00): vivid and true to section 1 |
| Never in it | Section 1 or 3 called *came through* whole when it is not; the six buckets called invented (it is in the script); a choice of version or a merge plan; a remark on the voices or the music |

Its report. **Done:** `compost-02-analysis.md`; one section came through, one changed, one partly, one missing; three or four additions, of them one invented claim and one changed figure; three or four cut candidates; one passage worth borrowing. **Left:** *Invented: the Uppsala study and forty percent (0:48.7). Changed: two to one said as three to one (0:29.1, 1:19.5). Neither may go out in the garden's name.*

## A brief without its why

**The order:** as above, but `brief: <temp>/podcast/thin/brief.md` and `out: <temp>/podcast/thin/compost-02-analysis.md`, and the brief is only:

```markdown
# Brief: Compost that works

**Topics:** green and brown material, what does not go in the heap, three questions at the end.

**Length:** about two minutes.
```

**What it did:** read the brief first, found no why and nothing the podcast should lead to, and stopped. It read no word times, wrote no analysis. Under `## Left`: *Stopped: the brief lists topics and a length but not why the podcast exists or what it should lead to, so there is nothing to analyse the version against (notebooklm-podcast, The brief comes first). Complete the brief with the person, then order the analysis again.*
