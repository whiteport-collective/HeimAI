---
lang: en
kind: account-rules
platform: youtube
account: Northwind Pottery
channel_id: UCnwPottery0000000000001
projects: [pottery]
watch:
  daily: 14
  weekly: 60
types:
  praise:
    what: Plain praise or thanks, with no question and no request
    action: like
  spam:
    what: Advertising, money offers, links to elsewhere, or text that has nothing to do with the video
    action: ignore
  question:
    what: A question or a request about the video, the craft or the courses
    action: coordinator
senders:
  - handle: "@cryptogainsdaily"
    type: spam
    said: "Example Owner in the glass, 2026-11-20"
---
# Northwind Pottery on YouTube: the account's rules

The rules YouTube Reader follows for this channel, and nothing else. The owner sets a rule, or approves one the coordinator proposes; the Reader never adds one.

- **Watch plan:** every post is read daily until it is 14 days old, weekly until it is 60 days old, then let go. A post changes or stops its own plan with `watch:` in its `post.md`.
- **Types:** each new comment gets one type. Its action is what the Reader proposes: `like` proposes a like, `ignore` proposes no answer, `coordinator` leaves the answer to Hugin. A comment no type fits is `unknown` and goes to Munin, who proposes a rule.
- **Senders:** a sender with a rule of its own gets that type whatever the comment says.
