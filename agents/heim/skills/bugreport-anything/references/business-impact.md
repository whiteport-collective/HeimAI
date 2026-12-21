# Business impact

How every Anything skill weighs a problem against the business: which goals it stands in the way of, and what it costs to leave it. Used by [Bugreport Anything](../SKILL.md), [Usertest Anything](../../usertest-anything/SKILL.md) and [Feedback Anything](../../feedback-anything/SKILL.md).

## Which goals it hinders

Read the impact map of the Heim the work belongs to (`impact-map/impact-map.yaml`, `02-impact-map/` in a Heim not yet moved). For the problem, name:

| What | From the impact map |
|---|---|
| **The goals** it stands in the way of | `goals[].id` and `name`, and the objective under it (`objectives[].short`) |
| **The people** it hits | `personas[].name`, and their priority (primary first) |
| **The force** it strengthens or blocks | `personas[].forces[]`: a driving force (`+`) it blocks, or a fear (`-`) it confirms, with its scores `f` (frequency), `i` (intensity) and `fit` |
| **The usage goal** | The usage goal the screen is tagged with in its spec, when there is one |

A problem that confirms a primary persona's strongest fear ("IT puts a stop to it", i 5) weighs more than one that blocks a secondary persona's weak driving force. Say the link in one sentence: "Hinders G4 (the middle gets going): Vera sees adoption stall, her strongest fear."

A Heim without an impact map: say so in one line, weigh against the goals in the brief instead, and mark the weighing as rough.

## Business impact

| Level | Means |
|---|---|
| **High** | Blocks a goal for a primary persona, or confirms one of their strongest fears (i 4–5) |
| **Medium** | Slows a goal, or touches a secondary persona's strong force |
| **Low** | Touches a goal only indirectly |

## Priority

Priority combines the user's pain (severity) with the business impact. Rank by severity first within the same impact, and by impact first within the same severity; when the two pull apart, a high-impact major problem comes before a low-impact catastrophe in a corner nobody uses. Write the reason in one line whenever the order is not obvious. The cost of fixing comes in when recommendations or fixes are planned, never in the severity.

## Cost of leaving it

Only for a serious problem (severity 3–4) that stands in the way of conversion: a sale, a sign-up, an assignment, an objective in the impact map (Mårten, 2026-11-11). Smaller problems get their goal link and priority, not a cost.

An estimate of what it costs per month that the problem is not fixed. Always a range with its assumptions, always marked as an estimate, never presented as a fact.

| Part | How |
|---|---|
| **Time lost** | users affected per month × how often they hit it × minutes lost each time × hourly cost |
| **Business lost** | users who give up per month × value of what they would have done (a sale, a sign-up, an assignment, a request to speak) |
| **Risk** | when the problem can cause a loss (data, money, trust), the likely size and how likely it is, in words if it cannot be counted |

- **Take the numbers from the Heim:** the objectives' targets, the brief, analytics, prices and hourly rates already written down. A number nobody knows is asked once, with a proposal: "How many install per month? I'll assume 20 if you don't know."
- **Show the sum as low–high,** per month: "SEK 8,000–25,000/month", with the assumptions in a table under it so anyone can change one and see what happens.
- **Say what is not counted,** such as goodwill or a lost speaking request that leads to an assignment, rather than inflating the number.
