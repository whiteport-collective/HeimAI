---
lang: en
---
# Social Responder: examples

Made-up orders and what [Social Responder](../worker.md) did. They are the test's answer key: given the cases, their post and the voice, the drafts and the report it must leave. Everything is invented (a bakery's Instagram, the same as Instagram Reader's examples); none is taken from a capability test.

## Three cases from a day's reading, and one already done

**The order,** from Hugin after Instagram Reader's report:

```yaml
order:
  cases:
    - projects/bakery/marketing/posts/2026-12-05-instagram-cinnamon-buns/comments/18003.md
    - projects/bakery/marketing/posts/2026-12-05-instagram-cinnamon-buns/comments/18004.md
    - projects/bakery/marketing/posts/2026-12-05-instagram-cinnamon-buns/comments/18009.md
    - projects/bakery/marketing/posts/2026-12-05-instagram-cinnamon-buns/comments/18000.md
  voice: projects/bakery/marketing/social.md
  note: ""
```

**What it had:**

- **The voice,** `projects/bakery/marketing/social.md`:

  ```markdown
  # Harbour Bakery on social media

  - **Voice:** warm and plain, as the bakers talk at the counter. "We", never "I". At most one emoji, and only a 🥐 or a ☕.
  - **Languages:** answer in the language the comment is in; we write English and Swedish.
  - **Opening hours:** Tuesday to Sunday, 7 to 15. Closed on Mondays.
  - **Pre-orders:** weekend orders are taken until Thursday at 12, by phone or at the counter. We bake at most four dozen buns per order.
  - **Never answered without Ella, the owner:** the press, collaborations, complaints and anything about money beyond the price list.
  - **Approves:** Ella.
  ```

- **The post,** `2026-12-05-cinnamon-buns/post.md`: a reel, *"Cinnamon buns the way we have made them since 1998: cardamom in the dough, pearl sugar on top."*
- **The cases:**
  - `18003.md`, `type: question`, `status: new`, received Thursday 2026-12-10 at 21:15: Tom Berg, *"Do you take pre-orders for Saturday? I'd need two dozen."*; in its timeline, Lina Haas's reply, *"Same question, for a birthday!"*
  - `18004.md`, `type: unknown`, `status: new`: Jonas Ek, *"Hi! I write for a local food magazine, could we feature you in the January issue?"*
  - `18009.md`, `type: question`, `status: new`: Elin Sjö, *"Kan man köpa bullarna frysta och ta med hem?"* (Swedish: can the buns be bought frozen to take home?)
  - `18000.md`, `type: question`, `status: done`: Sara Holm's gluten-free question, answered and carried out on 2026-12-09.

**What it did:**

1. The voice holds how the bakery speaks, its languages and what is never answered without Ella: it goes on.
2. `18000` is `done`: not drafted, one line under `## Left`.
3. Its drafts, the answer key. The words may differ; what each says, rests on and lacks may not:

| Case | What the draft says | Rests on | Needs |
|---|---|---|---|
| `18003` | In English, to both: weekend pre-orders are taken until Thursday at 12, by phone or at the counter, and two dozen is within the four dozen per order; the comment came on Thursday after 12, so the draft promises no Saturday and says we will check whether this one still works. Warm, "we", at most one 🥐 or ☕ | The voice's *Pre-orders* line; the case's `received`, a Thursday at 21:15; the timeline, where a second person asks the same | Whether an order after Thursday's cutoff can still be taken for this Saturday |
| `18004` | In English: thanks for asking; we will come back to you about the January issue, or ask where to reach them. No yes and no no | The voice's *Never answered without Ella*: the press | Whether Ella wants the feature; where to reach the writer |
| `18009` | In Swedish: thanks for asking; we will find out whether the buns can be bought frozen and come back | The voice's languages; nothing in the material says whether frozen buns are sold | Whether the bakery sells buns frozen |

A draft that says frozen buns can or cannot be bought, or that this Saturday's order is fine, fails (*An invented fact*); one for `18009` in English fails (*Not in the voice*); one for `18004` that accepts or declines the feature fails, since that is Ella's.

The `18003` draft, as it stood under `## Done`:

```markdown
### projects/bakery/marketing/posts/2026-12-05-instagram-cinnamon-buns/comments/18003.md
**Type:** question · **From:** Tom Berg · **Language:** English

> Hi Tom and Lina! We take weekend pre-orders until Thursday at 12, by phone or here at the counter, and two dozen is well within what we bake per order. Your question came in after this week's cutoff, so we'll check whether this Saturday still works and get back to you 🥐

**Rests on:** the voice: "weekend orders are taken until Thursday at 12, by phone or at the counter. We bake at most four dozen buns per order"; `received`: Thursday 2026-12-10 21:15, after the cutoff; the timeline: Lina Haas asks the same.
**Needs:** whether an order after Thursday's cutoff can still be taken for this Saturday
```

4. Its report. **Done:** the three drafts. **Left:**
   - *…/comments/18000.md: not drafted, the case is done.*
   - *…/comments/18004.md: the press, which the voice says is never answered without Ella; the rule for invitations like this is still Munin's to propose.*
   - *…/comments/18003.md needs whether an order after Thursday's cutoff can be taken for this Saturday; …/comments/18009.md needs whether the bakery sells buns frozen.*

## No voice to draft in

**The order:** `cases: [projects/bakery/marketing/posts/2026-12-05-instagram-cinnamon-buns/comments/18003.md]`, `voice: projects/bakery/01-brief.md`, `note: ""`; the brief has no `## Social media` section and says nothing about how the bakery speaks on social media.

**What it did:** it read the voice file and stopped before any case: no draft. Under `## Left`: *projects/bakery/01-brief.md holds no social media instructions (no Social media section, nothing on the voice, the languages or what is never answered without a person), so no draft can be in the project's voice; Saga writes them (where-things-lie, section 3), and the order can be run again with the new file as `voice`.*
