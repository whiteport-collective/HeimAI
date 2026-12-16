# <Negotiation: what, with whom>
<Last day or the meeting's date> · Field: <field> · Owner: <person>

<What is negotiated and why now, in two or three plain sentences. Who is on the other side.>

## Facts
| | |
|---|---|
| Counterpart | <name, role> · `tasks/people/<name>/field.md` |
| Decides | <who decides; who influences> |
| Meeting | <date, time, where, how: Teams, phone, in person> |
| Today | <the current terms: salary, rate, amount, contract> |
| Sources | <mails, documents, with links> |

## The one-sheet
The core is the book's one sheet, five sections in its order (`references/book-notes.md`, section 3). The parts marked *addition* come from the rest of the method.

### My side *(addition)*
- **I feel:** <in my own words>
- **I fear:** <the outcome I dread, and what it would mean>
- **What I react badly to:** <words, silences, moves, and the feeling by name: upset, angry, afraid>
- **Early signs in me:** <pulse, urge to explain, one more message>
- **My reset:** <the sentence that buys time, the pause, sleep on it>

### I. The goal
<One specific, optimistic but reasonable goal: the best case, written down. Not the floor: building around the fallback makes you aim low. Say it to the coach, so it is harder to back down from.>

### II. Summary
<Two or three sentences of known facts: why we are here, what I want, what they want and why. Good enough that they would answer "precis".>

### III. Labels and accusation audit
<Every accusation they could make, however unfair, turned into three to five labels, rehearsed aloud.>
- <"Det verkar som att …">
- <"Du tänker säkert att …">

### IV. Calibrated questions
<Three to five how/what questions that uncover value and find the deal-killers, asked in groups of two or three, with a follow-up label ready for each answer.>
- <About the issue: "Vad försöker vi uppnå?", "Vad är det svåraste här?">
- <Behind the table: "Hur påverkar det här resten av teamet?", "Hur ser de som inte är här på det?">
- <What doing nothing costs them: "Vad händer om ni inte gör något?">

### V. Non-cash offers
<What could they give me that would make me almost do it for free?>

### Their world and black swans *(addition)*
<What they want, fear and are pressed by, written as they would say it; a guess marked "troligen". At least three unknowns to hunt, each with the question that finds it.>

### Numbers *(addition, when money is negotiated)*
<The Ackerman plan: target, the steps, the precise last number, the non-cash item. Never split the difference.>

### Hard moments *(addition)*
| When | I say |
|---|---|
| They say no | |
| Too low an offer | "Hur ska jag kunna göra det?" |
| A deadline | "Vad händer om …?" |
| Silence | <nothing; four seconds at least> |

### What I must not do *(addition)*
<My most likely mistake, from the lessons.>

## Points
| Point | When | Status |
|---|---|---|
| Förbered one-sheeten | <date> | open |
| Repetera de svåra replikerna | <the day before> | open |
| Förhandla med <name> | <date> | open |
| Skriv debriefen och skicka sammanfattningen | <same day> | open |

## Agreed
| Date | What | Who | By when |
|---|---|---|---|

## Live log
| Time | What was said | Cue |
|---|---|---|

## History
| Date | What | Note |
|---|---|---|

## To check
- <What is not known, never guessed>

## Sources
- <Where the facts come from, with dates>

## Script
```js
export default {
  due: '<the meeting date>',
  prepare: '7d',
  onMissed: (p) => p.warn('<What happens if the negotiation is not held or not followed up>'),
};
```
