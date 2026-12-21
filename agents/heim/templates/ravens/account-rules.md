---
lang: en
kind: account-rules
platform: <youtube | facebook | instagram | linkedin | tiktok>
account: <the account's name exactly as the platform shows it, and as the post records name it in account:>
handle: <"@handle", where the platform has one; for YouTube the channel's @handle>
projects: [<project key from instructions.md>]
watch:
  daily: 14     # read every day until a post is this many days old
  weekly: 60    # then every week until this many days, then let go
types:
  praise:
    what: Plain praise or thanks, with no question and no request
    action: like
  spam:
    what: Advertising, sales offers, links to elsewhere, or text that has nothing to do with the post
    action: ignore
  question:
    what: A question or a request about the post or what the account does
    action: coordinator
senders: []
---
# <account> on <platform>: the account's rules

The rules the reader follows for this account, and nothing else ([where-things-lie](../../../../../../ravens/where-things-lie.md), the readers' `rules` field). The owner sets a rule, or approves one the coordinator proposes; the reader never adds one.

- **Watch plan:** every post is read daily until it is `daily` days old, weekly until it is `weekly` days old, then let go. A post changes or stops its own plan with `watch:` in its record (`<stem>.md`).
- **Types:** each new comment gets one type. Its action is what the reader proposes: `like` proposes a like, `ignore` proposes no answer, `coordinator` leaves the answer to Hugin. A comment no type fits is `unknown` and goes to Munin, who proposes a rule.
- **Senders:** a sender with a rule of its own gets that type whatever the comment says: `- {handle: "@…", type: spam, said: "<who> in the glass, <date>"}`.
- **What is read:** per due post a `views` row and a row per new comment or reply in its CSV, header `seen,at,kind,by,name,profile,id,count,state,text,link` ([where-things-lie](../../../../../../ravens/where-things-lie.md), "The post's CSV"), and a case file for a comment that is to be answered.

Made from `templates/ravens/account-rules.md`; one file per account in the owner's `ravens/accounts/<platform>-<account-slug>.md`.
