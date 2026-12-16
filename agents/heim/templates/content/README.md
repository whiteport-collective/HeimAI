# Content templates

A content template says what one item of a kind of block is, so a long block can be written out in full in the file and drawn collapsed in the glass, a row per item that opens when needed (Mårten, 2026-12-05, translated: "in the MD file it reads 'expanded', but in Heim it shows collapsed so you get the overview, and you expand when you need to"). Open-glass draws them; the file stays plain markdown (decision 53) and Pandoc reads it as it is.

**In a document,** a block is a Pandoc fenced div with the template's class, and each item in it is a `####` heading with an id, followed by its table:

```md
:::: {.objects}
## Objects

#### Book button {#walk-booking-primary-cta}

| Property | Value |
|---|---|
| Role | Label |
| EN | "Book the walk" |
::::
```

The outer fence has four colons so the eye can tell it from the short divs inside it (a show mark); Pandoc closes the innermost open div at each bare fence either way.

**A content template** is a file here, named after its class, with this front matter:

| Key | What it is |
|---|---|
| `class` | The div's class, `objects` for `::: {.objects}` |
| `item` | What one item is, in words |
| `summary` | What the collapsed row shows after the heading: the table's rows, by their first cell. `each-language` stands for every row named by a language code (EN, SV) |
| `fields` | The rows an item has, in order. A row the item does not need says "none", so nobody wonders whether it was forgotten |
| `used_by` | The skills that write it |

**Your own:** a Heim adds a content template by putting a file of the same form in its own `templates/content/`. The glass draws every class it finds a template for, and draws an unknown class as ordinary text.

| Template | Class | Used for |
|---|---|---|
| [objects.md](objects.md) | `objects` | A page's objects, each fully described for the build |
| [states.md](states.md) | `states` | A page's states, each with its marker, its steps and its sketch |
| [decisions.md](decisions.md) | `decisions` | A page's design decisions, each with its reason |
