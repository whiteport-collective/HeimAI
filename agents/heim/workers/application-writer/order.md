---
lang: en
worker: application-writer
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  ad:
    what: "The job ad's full text, saved as ad.md in the application's folder with its source and the date it was read, as its path"
    required: true
    format: [md]
    source: "apply SKILL.md, The chain, step 1: the full text is saved as ad.md in the application's folder"
    date: 2026-12-12
  folder:
    what: "The application's folder, where ad.md lies and the CV, the letter and notes.md are written, as its path"
    required: true
  merits:
    what: "The person's merits, everything they have done, and their references file, as the paths in applications.merits"
    required: true
  earlier:
    what: "The folder of the person's earlier applications, one folder each, as the path in applications.folder"
    required: true
  style:
    what: "The stylesheet the person's CV is built with, as the path in applications.style; empty, and the CV uses the template's class names unstyled"
    required: false
    format: [css]
    source: "apply SKILL.md, The person's material: applications.style is the stylesheet the CV is built with"
    date: 2026-12-12
  rules:
    what: "The person's own application rules (tone, structure, what they rejected), as the path in applications.rules"
    required: false
  name:
    what: "The file name prefix, as applications.name gives it (First-Last)"
    required: false
  form:
    what: "The form, when the agent or the person already chose it; empty, and the worker picks it from the ad"
    required: false
    one_of: [full, short, outreach]
    source: "apply SKILL.md, The chain, step 4: the forms full, short and outreach"
    date: 2026-12-12
  word:
    what: "yes when the channel asks for a Word file beside the PDF"
    required: false
    one_of: [yes, no]
    source: "apply SKILL.md, The chain, step 7: Word only when the channel asks for it"
    date: 2026-12-12
---
# Application Writer: the order form

The fields [Application Writer](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  ad: career/Applications/2026-harbour-freight/ad.md
  folder: career/Applications/2026-harbour-freight
  merits: [career/master-profile.md, career/System/references.md]
  earlier: career/Applications
  style: career/System/cv.css
  name: Sam-Smith
```

Before the worker starts, `worker.py check application-writer <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **The ad comes saved.** The ordering agent reads the ad (a link, a Platsbanken id, a pasted text) and saves its full text as `ad.md` first (the skill's step 1): the worker has no web access.
- **The paths come from the job search field's `applications:` block** in the person's Heim. Without one, the ordering agent asks the person its one setup question and writes the block before ordering.
- **What comes back:** in `folder`, `notes.md`, the CV and the letter as HTML (the only source) and PDF, or `message.md` for a short or outreach form; under `## Left`, everything the review needs. The ordering agent writes the application's process (the skill's step 8) and gives the person the review (step 9). Nobody but the person sends.
