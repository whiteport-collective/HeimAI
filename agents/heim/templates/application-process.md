# {{Employer}}, {{role}}
Apply by {{YYYY-MM-DD}} · Field: {{job search}} · Owner: {{person}}

{{One paragraph: the role, the employer, where, and why it fits. The ad is saved in the application's folder; the link is below.}}

<!--
  The apply skill writes this file in the person's job search field, one per application (format: HeimAI docs/reference/process-files.md).
  The points are actions, in the person's language (applications.language), in the order the field describes.
  Everything else in English. An existing process for the same employer is updated, never duplicated.
  A spontaneous application has no deadline: the line under the title is "One application", and the script has no `due`.
-->

## Facts
- **The ad:** [{{source}}]({{url}}), read {{YYYY-MM-DD}}; the full text in `{{folder}}/ad.md`.
- **Channel:** {{how it is sent: the portal, a mail address, LinkedIn}}
- **Contact:** {{people named in the ad, with role}}
- **Material:** `{{folder}}/` (CV and letter as HTML and PDF, `notes.md` with the requirements against the merits)
- **Form:** {{full, short or outreach}}
- **Gaps:** {{the requirements the merits meet weakly or not at all, and how the CV meets them}}

## Watch
- **Critical:** no
- **Last step:** {{YYYY-MM-DD}} the application written by the skill, waiting for the review
- **Waiting for:** {{person}} reviews and sends · from {{person}}
- **People:** {{contacts}}
- **Where it comes:** {{mail, the portal}}

## Points
| Point | When | Status |
|---|---|---|
| {{Review the application}} | by {{deadline − 1 day}} | open |
| {{Send it via <channel>}} | by {{deadline}} | open |
| {{Follow up if nothing has come}} | {{sent + 14 days}} | open |
| {{Interview}} | {{if the ad gives the weeks}} | open |

## History
| Date | What | Note |
|---|---|---|
| {{YYYY-MM-DD}} | Application written: CV, letter, notes | The apply skill, {{n}} min; {{questions asked}} questions before the review |

## Script
```js
export default {
  due: '{{YYYY-MM-DD}}',
  prepare: '3d',
};
```
