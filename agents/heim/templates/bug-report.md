---
title: <When X, Y happens instead of Z>
status: <open | not reproduced | fixed | verified>
severity: <4 blocks | 3 major | 2 minor | 1 cosmetic>
impact: <high | medium | low>
priority: <1 | 2 | 3>
subsystem: <interface | content | network | logic | integration | hosting>
cause: <confirmed | hypothesis>
reproduced: <every time | n of m tries | not reproduced>
found: <YYYY-MM-DD, in feedback round / user test / by the person / by the Watchdog>
environment: <browser and version, system, user role, commit or release>
process: <tasks/<field>/<process>.md>
---

## Summary

<One or two sentences: what goes wrong, for whom, and since when if known.>

## Business impact

<Only for a serious bug that stands in the way of conversion (severity 3–4). Left out for a small bug.>

**Hinders:** <goal and objective from the impact map> · **Hits:** <persona> · **Force:** <the driving force it blocks or the fear it confirms>

**Cost of leaving it:** <low–high> kr/month, estimated.

| Assumption | Value | Source |
|---|---|---|
| Users affected per month | <n> | <analytics, the objective's target, or the person's estimate> |
| Times each hits it | <n> | <…> |
| Minutes lost each time | <n> | <from the recording> |
| Hourly cost | <kr> | <…> |
| Users who give up | <n> | <…> |
| Value of what they would have done | <kr> | <…> |

**Not counted:** <what the estimate leaves out>

## Steps to reproduce

1. <The shortest path that makes it happen>
2. <…>

**Expected:** <What should happen, from the spec's state if there is one.>
**Actual:** <What happens.>

## Evidence

![<What the picture shows>](images/<date>-<slug>/01-<short-name>.webp)

| Kind | Where | What it shows |
|---|---|---|
| Clip | `<name>.mp4` | <…> |
| Console | <page> | `<the error, secrets removed>` |
| Network | `<method> <path>` → <status> | <…> |
| Log | <service, time> | `<excerpt, secrets removed>` |

## Cause and effect

| Subsystem | Affected | Evidence |
|---|---|---|
| Interface | <yes, effect / no> | <…> |
| Content and configuration | <…> | <…> |
| Network and API | <…> | <…> |
| Logic and data | <yes, cause> | <…> |
| Integrations | <…> | <…> |
| Hosting and infrastructure | <…> | <…> |

**Cause** (<confirmed | hypothesis>): <Where it starts, with the file and line or the setting. For a hypothesis: what would confirm it.>

**Chain:** <cause> → <what breaks downstream> → <what the user sees>.

## Proposed fix

<The smallest change that removes the cause, and what else it touches.>

## Verification

<How we know it is fixed: the steps above give the expected result, plus what must still work. This becomes the test.>

## Related

<Other bugs with the same cause, the feedback point or user test finding it came from.>
