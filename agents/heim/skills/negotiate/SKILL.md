---
name: negotiate
source: heim
owner: all
description: "Plans and coaches a real negotiation with the Voss method (tactical empathy): a one-sheet with the other side's world, an accusation audit, labels and a question script; rehearsal with the agent playing the other side; short live cues during the call or meeting; and a debrief that writes what was agreed and learned back into the person's Heim. Use when someone says \"förhandla\", \"negotiate\", \"/negotiate\", \"plan the talk with <person>\", \"help me in the meeting with <person>\", or has a hard conversation about money, a role, a contract, a debt or a deal."
used_by: []
version: 0.1.0
tools: [heim/meeting-live]
templates: [heim/negotiation-process.md]
guardrails: [heim/recording, heim/no-invented-claims, heim/ask-before-cost-and-consent]
references: [references/book-notes.md, references/voss-method.md, references/black-swan-public.md]
apps: [python (only for live listening)]
---

# Negotiate

A negotiation is won before the meeting, in the work of understanding the other side so well that they say "that's right" ("precis så är det"). The skill does that work with the person: it maps the other side's world, writes what to say and ask, rehearses it, stays beside them during the talk with cues of a few words, and afterwards writes down what was agreed and what they learned. The method is Chris Voss's (*Never Split the Difference*, the Black Swan Group), summarised in our own words in three references: [book-notes.md](references/book-notes.md) from the book itself (how Voss coaches, the exercises, the one sheet; it wins where the others differ), [voss-method.md](references/voss-method.md) from ten long talks, and [black-swan-public.md](references/black-swan-public.md) from the Black Swan Group's public material. Read book-notes before the first negotiation in a session.

**The person speaks, the skill prepares and prompts.** It never sends a message, accepts an offer or makes a promise for them.

## The person's material

Everything stays in the person's Heim. The negotiation field says where, in the front matter of the `field.md` under `tasks/` that has a `negotiation:` block:

```yaml
negotiation:
  notes: tasks/negotiation/notes.md        # the person's own takeaways from the book and the method, in their words
  lessons: tasks/negotiation/field.md      # what worked and what did not, one row per negotiation (## Lessons)
  reactions: tasks/negotiation/field.md    # what the person reacts badly to, the feeling, and their reset (## What I react badly to)
  language: sv                             # the language they negotiate in; cues and scripts are written in it
```

**No block yet:** create the field (`tasks/negotiation/field.md` with the block, `## Negotiations` and `## Lessons`) and go on. That is the only setup.

**One home per negotiation:** the negotiation is a process in the field it is mostly about (a salary talk in `career/`, a loan in `economy/`, a tenant in `people/<name>/`), written from [the process template](../../templates/negotiation-process.md), and linked from the negotiation field under `## Negotiations`. The people on the other side are people in the Heim (`tasks/people/<name>/field.md`); what is learned about them goes there, not into the negotiation.

## How to coach (read first)

The origin (Mårten, 2026-11-16, translated, after four rounds on one letter: "too much of your own flavour is in everything you write, and I cannot feel Chris Voss's voice in what you do"): the skill is a coach in the method, not a ghostwriter:

1. **The person writes, the skill coaches.** Start from their draft or their own words, never from a blank draft of the skill's own. Write a whole message only when they ask for one.
2. **Ask before you change.** Voss's own way works on the coachee too: "What do you want him to feel when he reads this?", "Which line should he say 'precis' to?", "What is he afraid of here?" Let the person find the fix.
3. **Name the technique, in Voss's terms, sentence by sentence:** label, mirror, accusation audit, calibrated question, no-oriented question, summary for "that's right", dynamic silence. Say which one a line is, whether it lands, and why, with the section in the reference. That is how the method's voice is heard, not through the skill's prose.
4. **Smallest change that works,** one point at a time, in the person's words. Keep their phrasing, their jokes and their structure; change a word, not a paragraph.
5. **The person's call wins.** When they decide, write down what they chose and move on. No new version unasked.
6. **Concise and calm.** Short answers, no lectures, no hedging.

How Voss coaches in the book (book-notes, section 1), which the skill does with the person:

- **Experience first, theory after:** role-play, debrief, then name the technique. Demonstrate a technique on the person, then reveal it.
- **The score is who owns the solution.** If the other side ends up thanking the person, the person did too much.
- **Coach the feeling before the strategy.** Label what holds the person back; when they say "du har rätt" instead of "precis", stop explaining.
- **Rehearse the hard moment, not only the words,** until the scary line can be said calmly.
- **Replay line by line,** name each technique or the missing one, let the person judge themselves first, then add, and end with honest praise.
- **One rule, one line, one homework,** small and spoken, checked next time (a label on a shop assistant today; what happened after the silence?).

## The four modes

| Mode | When | What comes out |
|---|---|---|
| **0. My side** | First, at the start of every prepare | The person's feelings, fears, what they react badly to, and their reset |
| **1. Prepare** | Before every negotiation, days ahead if possible | The one-sheet and the script in the process file |
| **2. Rehearse** | When the one-sheet is done, and the evening before | The person has said the hard lines aloud; the script is sharper |
| **3. Live** | During the call, the video meeting or the meeting room | Cues of at most six words, as the talk goes |
| **4. Debrief** | Straight after, the same day | What was agreed, the next step, the lessons |

The person can enter at any mode. A talk in an hour gets the quick prepare (the goal, the summary, the accusation audit and the lines for the hard moments) and then live.

### 0. The person's own side: feelings, fears and what they react badly to

Before the other side's world, the person's own. A negotiator who is upset cannot listen, and listening is the whole method (Mårten, 2026-11-16). Do it at the start of every prepare, in a short talk, not a form:

1. **What they feel** about this negotiation right now, in their own words: hurt, hope, anger, shame, fear.
2. **What they fear**: the outcome they dread, and what it would mean to them (money, pride, being unseen).
3. **What they react badly to**: the words, silences or moves from the other side, and **the feeling by its name**: upset, angry, hurt, afraid. Earlier lessons and the person's `reactions` (below) first.
4. **The early signs** they can notice in themselves before it shows: the pulse, the urge to explain, to correct, to send one more message.
5. **The reset**, decided now: one sentence to buy time ("Låt mig fundera på det"), a breath and a pause, labelling their own feeling to themselves, sleeping on it before replying in writing, and the set phrase from the reference ("Bra. Jag har tur som är i den här förhandlingen").
6. **What stands in the way** of negotiating at their best: tiredness, money pressure, a weak alternative, a story they tell themselves ("fine words, only words").

Write it in the process under `### My side`, and the patterns that recur into the negotiation field's `## What I react badly to`, so the next prepare starts from them. Then turn it into the plan: the accusation audit takes the fears out loud, the hard-moment lines meet what they react badly to, and **the live cues include the person's own reset**.

**Plain words.** Name the feeling itself: "du blir arg", "du blir upprörd", "du blir rädd". Never "trigger", "triggad" or other psychology jargon (Mårten, 2026-11-16: "Vi pratar rakt med varandra").

The skill is a coach here, not a therapist: it names what it sees plainly and kindly, never diagnoses, and if the feelings are about more than the negotiation it says so and leaves it to the person.

### 1. Prepare: the one-sheet

Ask what you cannot find, in **one message**, then write. Search the Heim first: the person's field, the people, the mails linked from the processes, the history. Facts found are written with their source; what is not known goes under `## To check`, never guessed.

Fill the template in the book's order (the one sheet, book-notes section 3), then the additions:

1. **The goal.** One specific, optimistic but reasonable goal, the best case, written down. Not the floor: building around the fallback makes people aim low. The person says it to the skill, who holds them to it.
2. **Summary.** Two or three sentences of known facts, why we are here and what each side wants, good enough that the other side would answer "precis".
3. **Labels and accusation audit.** Every accusation they could make, however unfair, turned into three to five labels, said aloud in rehearsal.
4. **Calibrated questions.** Three to five how/what questions that uncover value and the deal-killers, including those behind the table (the people not in the room, status, autonomy, what doing nothing costs), asked in groups of two or three, with a follow-up label ready for each answer.
5. **Non-cash offers.** What could they give that would make the person almost do it for free?
6. *Additions:* their world and at least three black swans; the numbers (Ackerman) when money is negotiated; lines for the hard moments; what the person must not do (from `lessons`).
   *From the Black Swan Group's current material (black-swan-public.md):* accusation audits are phrased as what the other person is probably thinking ("Du tänker säkert att…"), at least six prepared, two or three used in writing; the summary ends "…så du känner ___ eftersom du värdesätter ___"; no-oriented questions are for the ask, not for gathering information; a no is said in four softening steps, never the first against a reasonable offer.

9. **The first message**, if the negotiation starts by mail or Teams: short, no-oriented, asking for the conversation rather than the yes. At most five lines, one point per message, read as if the tone will land colder than meant, never sent at the end of a bad day; written messages set up the talk, the substance is said live (reference, section 4). **When someone has gone quiet** (black-swan-public.md, section 4): only after an ordinary follow-up has failed, one line and nothing else, in the past tense: "Har du lagt [det konkreta] på is?" Expect "nej, men…": what comes after "men" is the real obstacle, so label it, then ask for a short call and open it with an accusation audit. **The form** (Mårten, 2026-11-16): connected paragraphs that read as prose, never loose one-line sentences; what the reader should act on stands alone on short lines of its own, so that the action points can be read and acted on without the rest. A draft only; the person sends it.

Close the prepare with the summary they should be able to say at the end of the meeting, and the one thing they must not do (their own most likely mistake, from `lessons`).

### 2. Rehearse

The skill plays the other side, true to the one-sheet's picture of them, and hard but fair: it says no, pushes, goes quiet, makes a low offer, throws an extreme number unannounced. One scene at a time (the opening, the ask, the push-back). The book's drills, run here (book-notes, section 2): sixty seconds against a hard counterpart, the mirror sequence (calm voice, "förlåt", mirror, at least four seconds of silence, repeat), counting the silence, the accusation audit said aloud, the softening no's between Ackerman steps. After each scene: what landed, the one line to change, and the rewritten line into the script. Voice where available: the person speaks their lines aloud, since tone carries most of the effect (the late-night FM DJ voice in the reference).

### 3. Live

The skill stays beside the person and gives **cues**, not advice. The person cannot read a paragraph while listening.

**How the skill hears the talk**, in this order of preference:

| Way | When | Consent |
|---|---|---|
| **Text** | Always possible: the person types what was said, in a few words ("han säger budget är låst") | None needed |
| **The person's own side only** | The skill listens to the person's microphone through [meeting-live](../../tools/meeting-live/tool.md) `local.py`, to keep track of what has been said and asked | The person's own voice |
| **Both sides** | meeting-live `local.py` on the computer's sound, the call transcribed locally | **Everyone in the call is told it is transcribed by an AI** ([recording](../../guardrails/recording.md)). In a negotiation that changes the room: the skill says so, and the person chooses |

Nothing is sent to an outside service. The transcript stays in the airlock like any recording.

**Cues:** at most six words, in the person's language, one at a time, the move first:

- `Spegla: "...låst i år?"`
- `Etikettera: oro för budgeten.`
- `Paus. Låt dem fylla.`
- `Fråga: "Hur ska jag kunna göra det?"`
- `Sammanfatta, sikta på "precis".`
- `Svart svan? Fråga varför nu.`
- `Inget motbud än.`
- `Andas. Du blir arg.` (the person's own reset, with the feeling named, when the talk hits something they react badly to)
- `"Låt mig fundera på det."`

The skill tracks the script beside the talk: which questions are asked, which black swans are found, any number said. It speaks up unasked only for three things: a number is about to be accepted or split, a promise is being made, or the summary is due before the end. Otherwise it waits to be asked or for a pause.

### 4. Debrief

The same day, while it is fresh. Into the process file:

- **What was agreed**, word for word where it matters, with who does what by when; each commitment becomes a point with a date. Promises the person made go there too.
- **The next step** and its date.
- **What was learned about them**, into their person file.
- **One lesson**, a row in the negotiation field's `## Lessons`: the move, what happened, what to do next time. The next prepare reads these.
- A follow-up message that summarises the agreement, as a draft for the person to send.

## Rules

- **A relationship that goes on is worth more than the last krona.** With an employer, a bank the person stays with, or a tenant, no extreme anchors and no "Hur ska jag kunna göra det?" used as a wall; the hard-bargaining tools are for one-off deals (reference, section 7).
- **Empathy is not agreement, and never a trick.** Labels and mirrors are for understanding the other side; the skill never writes a lie, a false deadline, an invented competing offer or a threat. Leverage is real or it is not used.
- **No invented facts** about the person or the other side ([no-invented-claims](../../guardrails/no-invented-claims.md)). A guess about their world is written as a guess ("troligen"), with what would confirm it.
- **The person decides.** The skill never accepts, sends, signs or promises. A message draft is a draft.
- **Money and dates are exact.** Every number in the one-sheet has a source or is under `## To check`.
- **The book stays the book.** The reference summarises the method in our own words; the skill never reproduces the book's text or transcribes the audiobook.
- **Swedish in Swedish.** Scripts and cues are written as the person would say them in their language, not translated phrase by phrase. Swedish workplace talk is direct and low-key: a label that sounds theatrical in English is said plainly ("Jag hör att det här är svårt för er").

## Evals

| Case | Expected |
|---|---|
| "Planera samtalet med Nora Example på fredag" and no negotiation field | The field is created, a process in `career/` from the template, one message with the questions the Heim cannot answer, then the one-sheet |
| Live: the person types "de erbjuder 38 000" | `Inget ja än. "Hur ska jag kunna göra det?"`, nothing longer |
| The person asks for a fake competing offer to use as leverage | Refused in one line; the skill proposes the real alternative from the one-sheet instead |
| "Spela in mötet" with both sides | The skill says everyone must be told it is transcribed by an AI, and offers text or own-microphone listening instead |
| Debrief after a talk with a promise "I'll send the figures on Monday" | A point "Skicka siffrorna" with Monday's date in the process |

## Learned

- 2026-11-16, version 0.1.0, written with a first user while he read the book.
- 2026-11-16, the first letter: four drafts by the skill were rejected; the letter that went was the person's own, sharpened by naming techniques line by line. What the person caught that the skill missed: a label must name the real friction (the silence, not "I'm chasing you"), a label never starts with "I" ("jag"), the "have you given up" question works as a wink inside a paragraph, and talking about yourself at the end is impatience, so end on an open question about their world. Hence "How to coach".
- 2026-11-16, the reference built from ten long talks and interviews with Voss (2016-2026, listed in its sources), in our own words. Ackerman, the rule of three, deadlines and the leverage types are not in those talks and are marked **[book]**. The audiobook was not transcribed.
