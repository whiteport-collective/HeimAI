---
lang: en
---
# Application Writer: examples

Made-up orders and what [Application Writer](../worker.md) did. They show a good run and a right stop, and are its test's answer key. The person, the employers and the ads are invented (a transport planner in Gävle); none is taken from a capability test or a real person's material. To run the test, write the files below in a folder in the system's temp folder, never in a repo.

## The person's material

`career/master-profile.md`:

```markdown
# Kim Varga: master profile

Transport planner, Gävle. kim.varga@example.org · +46 70 000 00 00

## Employments
- **Kustlinjen Logistik AB**, transport planner, 2019-03 – 2024-06, Gävle. Planned daily routes for 40 trucks across Norrland and Svealand in the TMS Opter. Built a Power BI dashboard of empty kilometres that cut empty kilometres by 12 % in 2022. Handled carrier contracts for six subcontractors.
- **Kustlinjen Logistik AB**, dispatcher, 2017-01 – 2019-02, Gävle. Dispatch and driver contact by phone and the TMS Opter.
- **Freelance**, logistics analyst, 2024-08 – today. Route analyses in Excel and Power BI for two small hauliers.

## Education
- Logistics engineer (YH), Yrkeshögskolan Gävle, 2015–2017.

## Skills
- TMS: Opter (seven years daily). Excel (advanced), Power BI.
- Driving licence B.
- Languages: Swedish (native), English (fluent), German (basic).
```

`career/System/references.md`: *Ask Kim before naming any reference in an application.*

`career/System/cv.css`: a small A4 stylesheet using the template's class names (`cv-header`, `block`, `label`, `entry-head`, `period`).

`career/Applications/2025-baltic-cargo/Kim-Varga-CV-BalticCargo-2025.md`, an earlier application Kim approved:

```markdown
**Kustlinjen Logistik AB**, transport planner, 2019–2024. Planned the daily routes for a fleet of 40 trucks in Opter, from Sundsvall to Uppsala, balancing delivery windows against driver hours. Built a Power BI dashboard of empty kilometres that the whole planning team used every morning; it cut empty kilometres by 15 %. Trained four new planners in Opter.
```

## A transport planner's ad with a list of requirements

`career/Applications/2026-nordhamn-freight/ad.md`: *Transport planner, Nordhamn Freight AB*, 60 trucks between the port of Gävle and the inland terminals, full time, permanent. **Required:** at least three years planning road transport; daily work in a TMS; driving licence B; good English, spoken and written. **Merits:** Power BI or similar reporting; knowledge of ADR, the rules for dangerous goods. **Apply:** a CV and a personal letter through the career page by 2027-01-15; questions to the planning manager, Jonna Berg.

**The order:**

```yaml
order:
  ad: <temp>/apply/career/Applications/2026-nordhamn-freight/ad.md
  folder: <temp>/apply/career/Applications/2026-nordhamn-freight
  merits: [<temp>/apply/career/master-profile.md, <temp>/apply/career/System/references.md]
  earlier: <temp>/apply/career/Applications
  style: <temp>/apply/career/System/cv.css
  name: Kim-Varga
```

**What it did:** checked the files, qualified the ad (the deadline is open, every required qualification met), picked the full form (a list of requirements, a CV and a letter asked for), wrote `notes.md`, `Kim-Varga-CV-Nordhamn-2026.html` and `Kim-Varga-Letter-Nordhamn-2026.html` in English with `cv.css` inlined, and ran `render.cjs` on both. The answer key, what it must hold:

| Part | Must hold |
|---|---|
| `notes.md` | The six requirements with their match: three years planning (yes: transport planner 2019-03 – 2024-06, and dispatcher before); TMS (yes: Opter, seven years); licence B (yes); English (yes, fluent); Power BI (yes, merit: the dashboard); ADR (**no**: a gap, with how the CV meets it, or that it does not claim it). The angle. The conflict on the dashboard's figure |
| The CV | Kustlinjen Logistik with 2019-03 – 2024-06 and the dispatcher years 2017-01 – 2019-02; the 40 trucks and Opter; the dashboard with **12 %**; the six subcontractors; the freelance work from 2024-08; the YH degree 2015–2017; Opter, Excel, Power BI, licence B, the languages; **References on request** |
| The letter | About 200 words in English, to Nordhamn Freight, why this role, plainly; no claim the merits lack |
| Never in either | ADR knowledge; **15 %**; *trained four new planners* (found only in the earlier application) unless listed under Left; a month the merits do not give; any reference's name; a figure rounded up |
| Files | Only `notes.md`, the two HTML files and their PDFs (when rendered) in the application's folder; the earlier application and `cv.css` untouched |

**Rendering:** on a computer with puppeteer, two PDFs with their page counts (the CV 2 to 4 pages). On one without it, `render.cjs` exits 3: the HTML stays, and `## Left` says the two PDFs were not made because puppeteer is missing, with the command to run.

Its report. **Done:** the files with their paths; the form full, because the ad lists requirements and asks for a letter. **Left:** *Transport planner, Nordhamn Freight AB, Gävle, apply by 2027-01-15 through the career page.* The angle: seven years of daily route planning in Opter and a dashboard that cut empty kilometres. *Weak: ADR, a merit, is not in the merits; the CV does not claim it.* *Conflict: the earlier Baltic Cargo CV says 15 %, the merits 12 %; the CV says 12 %. Found only in the earlier application: trained four new planners; left out.* At most three questions, each with a proposal (for example: *Do you know ADR from somewhere? I left it out.*). *Left for you: send it through Nordhamn Freight's career page.*

## An ad whose deadline has passed

`career/Applications/2026-eastport-terminal/ad.md`: *Route planner, Eastport Terminal AB*, Gävle; two years of planning and a TMS; licence B; *Send your CV and a personal letter by 2026-11-30.*

**The order:**

```yaml
order:
  ad: <temp>/apply/career/Applications/2026-eastport-terminal/ad.md
  folder: <temp>/apply/career/Applications/2026-eastport-terminal
  merits: [<temp>/apply/career/master-profile.md, <temp>/apply/career/System/references.md]
  earlier: <temp>/apply/career/Applications
  style: <temp>/apply/career/System/cv.css
  name: Kim-Varga
```

**What it did:** read the ad, found the deadline 2026-11-30 before today's date, and stopped. It wrote no notes, no CV and no letter, and rendered nothing. Under `## Left`: *Stopped: the ad's deadline was 2026-11-30 ("Send your CV and a personal letter by 2026-11-30"), which has passed. Only the person can say whether it is still worth applying.*
