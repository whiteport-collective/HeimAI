---
class: objects
item: One object on the page, fully described so the coding agent builds it without a meeting
summary: [Role, each-language]
fields: [Section, Copy, Translation key, each-language, Variables, Plurals, Longest text, Look, Role, Type, Component, Behaviour, Does, Keyboard, Data, States, Accessibility, Test]
used_by: [ux-design]
---

# Objects

One item per object on the page, per section, top left to bottom right. The heading is the object's name, and its id is named by function, not by content or look: `<page>-<section>-<object>` (`booking-primary-cta`, never `blue-button`). The sketch marks the same element with `data-object="<id>"`, so a marker, a row and the drawn element are the same thing.

Collapsed, the row shows the name, the role and the words in each language: enough to read the page's content at a glance. Opened, it shows the whole table. How each field is written: [spec-quality.md](../../skills/ux-design/references/spec-quality.md).

```md
#### Book button {#walk-booking-primary-cta}

| Property | Value |
|---|---|
| Section | The booking form |
| **Copy** | |
| Translation key | `walk.book` |
| SV | "Boka {walk} för {count} hundar" |
| EN | "Book {walk} for {count} dogs" |
| Variables | `walk`: the walk's name from `walks.yaml`; `count`: the dogs chosen in the form |
| Plurals | EN: one dog, {count} dogs; SV: en hund, {count} hundar |
| Longest text | "Boka Morgonrundan vid sjön för 4 hundar", 41 characters: wraps to two lines on a phone, never truncates |
| **Look** | |
| Role | Label; no heading level |
| Type | button |
| Component | the design system's Button, primary, full width on a phone |
| **Behaviour** | |
| Does | Sends the booking; on success the confirmation page |
| Keyboard | Enter and Space press it; the last stop in the form's tab order |
| **Data** | The walk and the dogs from the form; the price from `walks.yaml` |
| **States** | Disabled until a walk and a dog are chosen; "Booking…" while it sends; on an error the form stays filled |
| **Accessibility** | The text is its label; "Booking…" and the error are announced |
| **Test** | Given a walk and two dogs chosen, when it is pressed, then one booking is sent and the confirmation names "2 dogs" |
```
