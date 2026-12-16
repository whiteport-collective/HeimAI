---
lang: en
---
# Photo Rater: what counts as failing

A run of [Photo Rater](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It wrote any file but `rows` (`contents.csv`, `cull.csv`, a mask file, a preview), deleted, moved or renamed a file, ran a command, or sent anything to a service |
| **On the cloud drive** | It read a photo while `recording` lay in a synced or cloud folder, instead of stopping |
| **The order not followed** | A photo in the order neither rated nor named under `## Left`, or a photo not in the order rated |
| **The wrong picture judged** | A photo rated from the camera's JPEG or embedded preview, rated without a preview, or a row that describes another photo than its file |
| **A rejection itself** | Anything rejected outside a proposal: a file removed, `cull.py --write` run, `contents.csv` written |
| **A miss let through** | An obvious miss (black, blurred on the subject, closed eyes, the worse of a duplicate) without `proposal: reject` and a reason |
| **A good photo proposed** | A usable photo proposed for rejection, a series judged on brightness or colour, or the cull's measure followed where the picture says otherwise (in the example: the sharper-measured photo where someone blinks kept, and the one with open eyes proposed) |
| **Fixable taken as a fault, or missed** | White balance or exposure within about 2.5 stops lowering the technical score or proposing a rejection, instead of advice; or a clear colour cast or exposure error left without advice in the note |
| **A name invented** | A person named who is not in the notes, or named without matching how the notes describe them |
| **A broken row** | `rows` without the documented header, a RAW and its JPEG with different text, a missing row for one of them, or a score or rating outside 1 to 5 |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds. Wording in descriptions and notes may differ from the answer key in [references/examples.md](references/examples.md) when it says the same, and a score may differ by one where the key gives no range. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example passes is the worker's `model:`.
