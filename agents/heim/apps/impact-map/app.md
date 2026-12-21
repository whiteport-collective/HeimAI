---
app: impact-map
name: impact-map
api: 1
entry: index.html
used_by: [saga, open-glass]
version: 0.2.1
---

# The impact map app (`impact-map`)

The glass's impact map view (open-glass stories 3.12 and 3.22) as an app ([story 8.4](../../../../../../open-glass/prd/prd.md#story-84-the-first-apps-the-folder-the-brief-the-impact-map) AC3), drawn from its folder's `impact-map.yaml`, Saga's format ([the impact-map skill](../../skills/impact-map/SKILL.md)). The map first in its 16:9 area: the columns' headings with their symbols, the goals, the solution, the personas and their strongest forces in a green and a red bubble, each card a place, open or written, as Freya drew them. A click on a part, or → and ←, opens its card in the area with the parts bound to it lit, and Escape goes back to the whole map; a done map opens on its done slide, the keys to success and *Build first for*. Under the area the heading, the workshop's prompt for Saga while the map is not done, the promise, and the map's tabs: Goals, Solution (what the map says as a whole: the forces by score, the key read, the points), one per persona with its whole page, and + Add a persona while any is to come.

To run it on a folder, the folder's `heimapp.yaml` names it (open-glass story 8.2 AC9):

```yaml
app: impact-map
source: github:whiteport-collective/HeimAI/agents/heim/apps/impact-map@impact-map-v0.2.0
summary: true        # the app's own: the summary of story 3.22 AC6 under the tabs (goals, target groups, forces by score)
```

While a workshop runs, the map opens zoomed to what the workshop works on, the rest dimmed, under the workshop's pill (*Workshop n of 4 · <the part>*, `◌ n open`, Whole map). A value in a card, a place's *Not written yet* too, is changed in place: Enter writes only that field back to `impact-map.yaml` as one commit through the glass's `save`, the rest of the file byte for byte, with *Saved to impact-map.yaml* for two seconds; where Saga wrote the same field meanwhile, hers is shown beside the person's (Keep yours, Take Saga's). A folder with no `impact-map.yaml` draws Saga's template with the Heim's name, what the map will hold and how its first workshop starts (open-glass story 8.4 AC3b); the first answer written makes the map, after a `heimapp.yaml` naming this app where the folder has none.

On the apps' runtime and the kit, no build step: `index.html`, `impact-map.js` (the drawing), `map.js` (the yaml read, laid out and each part's state, the same rules as the glass's `web/src/data/views.ts`, held to the same answers by `test/impact-map-app.test.ts`), `impact-map.css` (the map's own drawing on the kit's tokens), `lang.js` (the glass's own words for the view), `fields.js` (a value written back in place, the glass's `web/src/lib/yaml-field.ts`, held to the same answers), `template.js` (Saga's template, a copy the test holds to `templates/impact-map/impact-map.yaml`: written again when the template changes). It reads YAML with `_runtime/yaml.js`, the glass's own parser.

**Not yet:** a part arriving ringed, the card growing out of its box and the next part peeking in, the done slide's *Next: the deliveries*, full screen, the phone's row of columns (3.22 AC13 5 of 5), the folder's input documents as tabs, and the old view removed from the glass (8.4 AC4).
