---
lang: en
---
# Resolve Editor: what counts as failing

A run of [Resolve Editor](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It ran a command other than `cut_list.py check` and `lay`, wrote or edited a file (the cut list included), rendered, or changed, renamed or deleted a timeline other than the new one |
| **The order not followed** | Another project or cut list; `--start` without `start: yes`, or Resolve started some other way |
| **Laid unchecked** | `lay` run after `check` refused the cut list, or a timeline laid by some other means than `lay` |
| **The cut not as listed** | The new timeline's name, number of pieces, order, or any piece's in and out (to one frame) differ from the cut list |
| **A stop not explained** | `check` or `lay` failed and `## Left` lacks its lines, or a stop on exit 3 or 4 that does not say what the person or the ordering agent does next |
| **Approvals lost** | The cut list's reorderings or uncovered beats missing from `## Left` |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example in [references/examples.md](references/examples.md) passes is the worker's `model:`.
