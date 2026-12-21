# Writing a spec that can be built without a meeting

Read it before the first spec in a project, and when a spec feels thin. The blocks are in [the template](../../../templates/page.md), and what an item of each block holds is in [the content templates](../../../templates/content/README.md); the examples here are fictional.

The test of a spec: hand it to a developer who never saw the draft, does not know the business and reads it in another time zone. Could they build the page with confidence? If not, it is not done.

## Explain it, or it is not ready

If Freya cannot say why something is on the page and how it works without hand-waving, it is not ready to specify. "This button starts the booking, for Hanna, who wants a walk she can trust" is ready; "there is a button here because users need one" is not. A part that serves no force on the map is probably not needed: remove it, or ask Saga whether the map is missing something.

## Section first, then objects

Understand the whole before the parts:

1. The page's sections, in order, and why each exists (the Sections line in Purpose). Confirm that the story flows.
2. Then the objects in each section, top left to bottom right, in the Objects block.

An object id is named by **function, not content or look**: `hero-headline`, `booking-primary-cta`, `signup-error-email`, never `welcome-text`, `blue-button` or `first-paragraph`. The pattern is `<page>-<section>-<object>`, and structural containers get one too (`booking-page`, `booking-header`, `booking-form`). The id is the object's heading id in the file (`#### Book button {#walk-booking-primary-cta}`), the `data-object` of the same element in the sketch, where a state's marker lands, and the element's `id` in the code: one name links spec, sketch and build.

## Each object, fully described

Every object answers seven things, so the coding agent builds it without asking (Mårten, 2026-12-03): **copy, look, behaviour, data, states, accessibility, the test.** A row that does not apply says "none", so nobody wonders whether it was forgotten. A fictional example:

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
| Component | shadcn Button, variant default, full width on a phone |
| **Behaviour** | |
| Does | Sends the booking; on success the confirmation page |
| Keyboard | Enter and Space press it; it is the last stop in the form's tab order |
| **Data** | The walk and the dogs from the form; the price from `walks.yaml` |
| **States** | Disabled until a walk and at least one dog are chosen; a spinner and "Booking…" while it sends; on an error the form stays filled and the error is shown above the button |
| **Accessibility** | The button's text is its label; "Booking…" and the error are announced (`aria-live="polite"`) |
| **Test** | Given a walk and two dogs chosen, when the button is pressed, then one booking is sent and the confirmation page names the walk and "2 dogs" |
```

## Content: every language, grouped

Never design in one language and translate later. Each object holds its text in every language the project has, side by side, so a translation that does not fit or does not say the same thing shows at once:

```md
| Property | Value |
|---|---|
| Translation key | `booking.cta` |
| SV | "Boka promenaden" |
| EN | "Book the walk" |
```

Each language's page title, description, headings and alt text are written for what people in that language search for (the page-keyword map in the brief's `keyword-analysis.md`), not translated word for word.

## The content order: why, how, what

Lead with why it matters to the person, then how it works, then the details. And meet them where they are: someone who does not yet know they have the problem needs context; someone ready to act needs the shortest way to do it.

## States

Every state the page can be in, each with when it happens, what the person sees and what they can do: every state a scenario's step calls, and default, loading, empty, error (with the way out), success (with the next step) and any of its own (signed out, sold out, offline) where the page has them. Each holds its marker, the steps that call it and its sketch ([the states template](../../../templates/content/states.md)). A state is named by what the page shows (`impact-map-next`), never by a step's number, since several steps and scenarios call it. The states are the acceptance criteria Mimir builds and tests against, so a state that is not written will not be built.

## Look, by role

Typography is named by visual role (Display, Headline, Title, Body, Label), never by HTML tag. The heading level (H1 to H6) is the document's structure, for accessibility and search, and is stated separately: an H2 can be small, and a paragraph can be large. Sizes, spacing and colours use the tokens' names, never loose pixel values; a deliberate deviation is named in the spec with its reason.

## Accessibility is specified, not added later

Every input has a label, every image an alt text in every language (or is marked decorative), errors are announced, the focus order and keyboard use are stated where they are not obvious, and text contrast meets WCAG AA (4.5:1).

## Red flags

Stop and think again at: "something here to help them understand", "they will figure it out", "we translate later", "alt text in development", an object named after its colour or place, a section that comes next "because", and a public page without its page checks.
