#!/usr/bin/env python3
"""Discord over the REST API with a bot token. Standard library only.

The bot token comes from the environment for one command, never from a file:
    $env:DISCORD_BOT_TOKEN = bw get password "<discord_bot_item in ~/.heimai/me.md>" --session $s
    python discord.py <command> ...
    Remove-Item Env:DISCORD_BOT_TOKEN

Commands:
    whoami                                   the bot user and the servers it is in
    apply  <server.json> [--dry-run] [--prune]  set up a server from a config file (idempotent)
    channels <guild_id>                      list channels with ids
    read  <guild_id> <channel> [--limit N]   recent messages in a channel (name or id)
    invite <guild_id> <channel> [--days N] [--uses N]  an invite link (default 7 days; --days 0 never expires)
    send  <guild_id> <channel> <text|@file> [--as <agent>] [--title <forum post title>]
                                             post as the bot, or as an agent through a webhook
"""
import json, os, sys, time, urllib.request, urllib.error, pathlib

API = "https://discord.com/api/v10"
UA = "DiscordBot (https://heimai.org, 1.0)"

PERMS = {
    "CREATE_INSTANT_INVITE": 0, "KICK_MEMBERS": 1, "BAN_MEMBERS": 2, "ADMINISTRATOR": 3,
    "MANAGE_CHANNELS": 4, "MANAGE_GUILD": 5, "ADD_REACTIONS": 6, "VIEW_AUDIT_LOG": 7,
    "PRIORITY_SPEAKER": 8, "STREAM": 9, "VIEW_CHANNEL": 10, "SEND_MESSAGES": 11,
    "SEND_TTS_MESSAGES": 12, "MANAGE_MESSAGES": 13, "EMBED_LINKS": 14, "ATTACH_FILES": 15,
    "READ_MESSAGE_HISTORY": 16, "MENTION_EVERYONE": 17, "USE_EXTERNAL_EMOJIS": 18,
    "CONNECT": 20, "SPEAK": 21, "MUTE_MEMBERS": 22, "DEAFEN_MEMBERS": 23, "MOVE_MEMBERS": 24,
    "USE_VAD": 25, "CHANGE_NICKNAME": 26, "MANAGE_NICKNAMES": 27, "MANAGE_ROLES": 28,
    "MANAGE_WEBHOOKS": 29, "MANAGE_GUILD_EXPRESSIONS": 30, "USE_APPLICATION_COMMANDS": 31,
    "REQUEST_TO_SPEAK": 32, "MANAGE_EVENTS": 33, "MANAGE_THREADS": 34,
    "CREATE_PUBLIC_THREADS": 35, "CREATE_PRIVATE_THREADS": 36, "USE_EXTERNAL_STICKERS": 37,
    "SEND_MESSAGES_IN_THREADS": 38, "USE_EMBEDDED_ACTIVITIES": 39, "MODERATE_MEMBERS": 40,
    "VIEW_CREATOR_MONETIZATION_ANALYTICS": 41, "USE_SOUNDBOARD": 42, "CREATE_GUILD_EXPRESSIONS": 43,
    "CREATE_EVENTS": 44, "USE_EXTERNAL_SOUNDS": 45, "SEND_VOICE_MESSAGES": 46,
    "SEND_POLLS": 49, "USE_EXTERNAL_APPS": 50, "PIN_MESSAGES": 51,
}
TYPES = {"text": 0, "voice": 2, "category": 4, "announcement": 5, "stage": 13, "forum": 15}
NEEDS_COMMUNITY = {"announcement", "forum", "stage"}

DRY = False


def bits(names):
    v = 0
    for n in names or []:
        v |= 1 << PERMS[n]
    return str(v)


def me_value(key):
    """A `key: value` line from the front matter of ~/.heimai/me.md, or None."""
    me = pathlib.Path.home() / ".heimai" / "me.md"
    try:
        for line in me.read_text(encoding="utf-8").splitlines():
            if line.startswith(key + ":"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return None


def token():
    t = os.environ.get("DISCORD_BOT_TOKEN")
    if not t:
        item = me_value("discord_bot_item")
        if not item:
            sys.exit("DISCORD_BOT_TOKEN missing, and discord_bot_item: (the Bitwarden item with the bot token) is not set in ~/.heimai/me.md.")
        sys.exit(f'DISCORD_BOT_TOKEN missing. Run: $env:DISCORD_BOT_TOKEN = bw get password "{item}" --session $s')
    return t


def call(method, path, body=None, auth=True, reason=None):
    """One REST call with rate-limit retry. Returns parsed JSON or None."""
    if DRY and method != "GET":
        print(f"  [dry-run] {method} {path} {json.dumps(body, ensure_ascii=False)[:160] if body else ''}")
        return {"id": f"dry-{abs(hash(json.dumps(body, sort_keys=True, default=str))) % 10**8}", **(body or {})}
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(6):
        req = urllib.request.Request(API + path, data=data, method=method)
        req.add_header("User-Agent", UA)
        req.add_header("Content-Type", "application/json")
        if auth:
            req.add_header("Authorization", "Bot " + token())
        if reason:
            req.add_header("X-Audit-Log-Reason", reason)
        try:
            with urllib.request.urlopen(req) as r:
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            if e.code == 429:
                wait = json.loads(raw).get("retry_after", 1)
                time.sleep(float(wait) + 0.2)
                continue
            sys.exit(f"{method} {path} -> {e.code} {raw}")
    sys.exit(f"{method} {path}: rate limited six times")


# ---------- apply ----------

def apply(cfg_path, prune=False):
    cfg_path = pathlib.Path(cfg_path)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    gid = cfg["guild_id"]
    guild = call("GET", f"/guilds/{gid}")
    print(f"Server: {guild['name']} ({gid})")
    reason = cfg.get("audit_reason", "Set up from server.json")

    # 1. roles (top of the list = highest; created below the bot's own role)
    roles = {r["name"]: r for r in call("GET", f"/guilds/{gid}/roles")}
    everyone = roles["@everyone"]
    want = bits(cfg["everyone_permissions"])
    if everyone["permissions"] != want:
        print("@everyone permissions")
        call("PATCH", f"/guilds/{gid}/roles/{gid}", {"permissions": want}, reason=reason)
    for r in cfg["roles"]:
        body = {"name": r["name"], "permissions": bits(r.get("permissions")), "color": int(r.get("color", "0").lstrip("#") or "0", 16),
                "hoist": r.get("hoist", False), "mentionable": r.get("mentionable", False)}
        cur = roles.get(r["name"])
        if not cur:
            print(f"role + {r['name']}")
            roles[r["name"]] = call("POST", f"/guilds/{gid}/roles", body, reason=reason)
        elif any(str(cur[k]) != str(body[k]) for k in body):
            print(f"role ~ {r['name']}")
            roles[r["name"]] = call("PATCH", f"/guilds/{gid}/roles/{cur['id']}", body, reason=reason)
    if not DRY:
        roles = {r["name"]: r for r in call("GET", f"/guilds/{gid}/roles")}
        bot_role = next((x for x in roles.values() if (x.get("tags") or {}).get("bot_id")), None)
        top = (bot_role["position"] - 1) if bot_role else len(cfg["roles"])
        order = [{"id": roles[r["name"]]["id"], "position": top - i} for i, r in enumerate(cfg["roles"])]
        call("PATCH", f"/guilds/{gid}/roles", order, reason=reason)
        for name in cfg.get("owner_roles", []):
            call("PUT", f"/guilds/{gid}/members/{guild['owner_id']}/roles/{roles[name]['id']}", reason=reason)

    def overwrites(spec):
        out = []
        for name, ow in (spec or {}).items():
            rid = gid if name == "@everyone" else roles[name]["id"]
            out.append({"id": rid, "type": 0, "allow": bits(ow.get("allow")), "deny": bits(ow.get("deny"))})
        return out

    # 2. channels
    existing = call("GET", f"/guilds/{gid}/channels")
    by_name = {}
    for c in existing:
        by_name.setdefault((c["type"], c["name"].lower()), c)
    community_on = "COMMUNITY" in guild.get("features", [])
    keep, made, deferred = set(), {}, []

    def find(ch, typ):
        for n in [ch["name"]] + ch.get("adopt", []):
            c = by_name.get((typ, n.lower()))
            if c:
                return c
            if typ in (0, 5):  # text and announcement are interchangeable once community is on
                c = by_name.get((5 if typ == 0 else 0, n.lower()))
                if c:
                    return c
        return None

    def ensure(ch, parent_id, pos):
        kind = ch.get("type", "text")
        typ = TYPES[kind]
        if kind in NEEDS_COMMUNITY and not community_on:
            deferred.append((ch, parent_id, pos))
            return
        body = {"name": ch["name"], "type": typ, "position": pos, "permission_overwrites": overwrites(ch.get("overwrites"))}
        if parent_id:
            body["parent_id"] = parent_id
        if "topic" in ch:
            body["topic"] = ch["topic"]
        if kind == "forum":
            body["available_tags"] = [{"name": t, "moderated": t in ch.get("moderated_tags", [])} for t in ch.get("tags", [])]
            if "post_guidelines" in ch:
                body["topic"] = ch["post_guidelines"]
        if "slowmode" in ch:
            body["rate_limit_per_user"] = ch["slowmode"]
        cur = find(ch, typ)
        if cur:
            keep.add(cur["id"])
            if kind == "forum" and cur.get("available_tags"):
                names = {t["name"]: t for t in cur["available_tags"]}
                body["available_tags"] = [dict(names[t["name"]], moderated=t["moderated"]) if t["name"] in names else t for t in body["available_tags"]]
            if cur["type"] != typ:
                body["type"] = typ
            else:
                body.pop("type")
            print(f"  ~ #{ch['name']}")
            made[ch["name"]] = call("PATCH", f"/channels/{cur['id']}", body, reason=reason) if not DRY else cur
        else:
            print(f"  + #{ch['name']} ({kind})")
            made[ch["name"]] = call("POST", f"/guilds/{gid}/channels", body, reason=reason)
            keep.add(made[ch["name"]]["id"])

    def build():
        for ci, cat in enumerate(cfg["categories"]):
            c = find(cat, 4)
            body = {"name": cat["name"], "type": 4, "position": ci, "permission_overwrites": overwrites(cat.get("overwrites"))}
            if c:
                print(f"category ~ {cat['name']}")
                if not DRY:
                    call("PATCH", f"/channels/{c['id']}", {k: v for k, v in body.items() if k != "type"}, reason=reason)
                cid = c["id"]
            else:
                print(f"category + {cat['name']}")
                cid = call("POST", f"/guilds/{gid}/channels", body, reason=reason)["id"]
            keep.add(cid)
            for pi, ch in enumerate(cat["channels"]):
                if ch["name"] in made:
                    continue
                ensure(ch, cid, pi)

    build()

    # 3. community, then the channels that need it
    com = cfg.get("community")
    if com and not community_on:
        print("community: enable")
        call("PATCH", f"/guilds/{gid}", {
            "features": sorted(set(guild.get("features", [])) | {"COMMUNITY"}),
            "verification_level": cfg["settings"]["verification_level"],
            "explicit_content_filter": cfg["settings"]["explicit_content_filter"],
            "rules_channel_id": made[com["rules_channel"]]["id"],
            "public_updates_channel_id": made[com["updates_channel"]]["id"],
        }, reason=reason)
        community_on = True
        existing = call("GET", f"/guilds/{gid}/channels")
        by_name.clear()
        for c in existing:
            by_name.setdefault((c["type"], c["name"].lower()), c)
        for ch, parent_id, pos in deferred:
            ensure(ch, parent_id, pos)
        deferred.clear()

    # 4. server settings
    s = dict(cfg["settings"])
    body = {k: s[k] for k in ("name", "description", "verification_level", "explicit_content_filter",
                              "default_message_notifications", "preferred_locale", "system_channel_flags") if k in s}
    for key, field in (("system_channel", "system_channel_id"), ("safety_alerts_channel", "safety_alerts_channel_id")):
        if s.get(key):
            body[field] = made[s[key]]["id"]
    if com:
        body["rules_channel_id"] = made[com["rules_channel"]]["id"]
        body["public_updates_channel_id"] = made[com["updates_channel"]]["id"]
    if s.get("icon"):
        import base64
        p = (cfg_path.parent / s["icon"]).resolve()
        body["icon"] = "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()
    print("settings")
    call("PATCH", f"/guilds/{gid}", body, reason=reason)

    # 5. prune: channels not in the config (only with --prune)
    if prune and not DRY:
        for c in call("GET", f"/guilds/{gid}/channels"):
            if c["id"] not in keep:
                print(f"  - #{c['name']}")
                call("DELETE", f"/channels/{c['id']}", reason=reason)

    # 6. automod
    if "automod" in cfg:
        rules = {r["name"]: r for r in call("GET", f"/guilds/{gid}/auto-moderation/rules")}
        for r in cfg["automod"]:
            body = {"name": r["name"], "event_type": 1, "trigger_type": r["trigger_type"],
                    "trigger_metadata": r.get("trigger_metadata", {}), "enabled": True,
                    "exempt_roles": [roles[n]["id"] for n in r.get("exempt_roles", [])],
                    "actions": []}
            for a in r["actions"]:
                if a == "block":
                    body["actions"].append({"type": 1, "metadata": {"custom_message": r.get("message", "")} if r.get("message") else {}})
                elif a == "alert":
                    body["actions"].append({"type": 2, "metadata": {"channel_id": made[cfg["settings"]["safety_alerts_channel"]]["id"]}})
                elif a.startswith("timeout"):
                    body["actions"].append({"type": 3, "metadata": {"duration_seconds": int(a.split(":")[1])}})
            if r["trigger_type"] == 1:
                body["trigger_metadata"].setdefault("keyword_filter", [])
            cur = rules.get(r["name"])
            if cur:
                print(f"automod ~ {r['name']}")
                body.pop("trigger_type")
                body.pop("event_type")
                call("PATCH", f"/guilds/{gid}/auto-moderation/rules/{cur['id']}", body, reason=reason)
            else:
                print(f"automod + {r['name']}")
                call("POST", f"/guilds/{gid}/auto-moderation/rules", body, reason=reason)

    # 7. onboarding
    ob = cfg.get("onboarding")
    if ob and community_on:
        cur = call("GET", f"/guilds/{gid}/onboarding")
        prompts = []
        for pi, p in enumerate(ob["prompts"]):
            old = next((x for x in cur.get("prompts", []) if x["title"] == p["title"]), None)
            opts = []
            for o in p["options"]:
                oo = next((x for x in (old or {}).get("options", []) if x["title"] == o["title"]), None)
                opt = {"title": o["title"], "description": o.get("description", ""),
                       "role_ids": [roles[n]["id"] for n in o.get("roles", [])],
                       "channel_ids": [made[n]["id"] for n in o.get("channels", [])]}
                if o.get("emoji"):
                    opt["emoji_name"] = o["emoji"]
                if oo:
                    opt["id"] = oo["id"]
                opts.append(opt)
            prompt = {"title": p["title"], "options": opts, "single_select": p.get("single_select", False),
                      "required": p.get("required", False), "in_onboarding": True, "type": 0}
            prompt["id"] = old["id"] if old else str(pi)
            prompts.append(prompt)
        print("onboarding")
        call("PUT", f"/guilds/{gid}/onboarding", {
            "prompts": prompts,
            "default_channel_ids": [made[n]["id"] for n in ob["default_channels"]],
            "enabled": ob.get("enabled", True), "mode": 0}, reason=reason)

    # 8. pinned texts posted by the bot (rules, welcome): edit in place when changed
    me = call("GET", "/users/@me")
    for m in cfg.get("messages", []):
        ch = made[m["channel"]]
        text = (cfg_path.parent / m["file"]).read_text(encoding="utf-8").strip()
        for name, c in made.items():  # <#rules> -> <#1234>, a clickable channel link
            text = text.replace(f"<#{name}>", f"<#{c['id']}>")
        if DRY:
            print(f"message -> #{m['channel']} ({len(text)} chars)")
            continue
        if ch["type"] == 15:  # forum: one post by the bot, found by its title, optionally pinned
            threads = call("GET", f"/guilds/{gid}/threads/active")["threads"]
            threads += call("GET", f"/channels/{ch['id']}/threads/archived/public")["threads"]
            post = next((t for t in threads if t["parent_id"] == ch["id"] and t["name"] == m["title"] and t["owner_id"] == me["id"]), None)
            if post:
                start = call("GET", f"/channels/{post['id']}/messages/{post['id']}")
                if start["content"] != text:
                    print(f"post ~ #{m['channel']}: {m['title']}")
                    call("PATCH", f"/channels/{post['id']}/messages/{post['id']}", {"content": text})
            else:
                print(f"post + #{m['channel']}: {m['title']}")
                post = call("POST", f"/channels/{ch['id']}/threads", {"name": m["title"], "message": {"content": text, "flags": 4}})
            if m.get("pin") and not (post.get("flags", 0) & 2):
                call("PATCH", f"/channels/{post['id']}", {"flags": 2}, reason=reason)
            continue
        mine =[x for x in call("GET", f"/channels/{ch['id']}/messages?limit=50") if x["author"]["id"] == me["id"]]
        if mine and mine[-1]["content"] == text:
            continue
        if mine:
            print(f"message ~ #{m['channel']}")
            call("PATCH", f"/channels/{ch['id']}/messages/{mine[-1]['id']}", {"content": text})
        else:
            print(f"message + #{m['channel']}")
            call("POST", f"/channels/{ch['id']}/messages", {"content": text, "flags": 4})
    print("done")


# ---------- everyday commands ----------

def resolve(gid, channel):
    if channel.isdigit():
        return channel
    for c in call("GET", f"/guilds/{gid}/channels"):
        if c["name"] == channel.lstrip("#"):
            return c["id"]
    sys.exit(f"No channel #{channel}")


def webhook(channel_id):
    """The one webhook per channel that agents post through."""
    for w in call("GET", f"/channels/{channel_id}/webhooks"):
        if w.get("name") == "Agents" and w.get("token"):
            return w
    return call("POST", f"/channels/{channel_id}/webhooks", {"name": "Agents"})


def send(gid, channel, text, as_agent=None, title=None):
    if text.startswith("@") and pathlib.Path(text[1:]).exists():
        text = pathlib.Path(text[1:]).read_text(encoding="utf-8")
    cid = resolve(gid, channel)
    ch = call("GET", f"/channels/{cid}")
    if as_agent:
        w = webhook(cid)
        body = {"content": text, "username": as_agent, "allowed_mentions": {"parse": []}}
        if ch["type"] == 15:
            body["thread_name"] = title or text.splitlines()[0][:90]
        r = call("POST", f"/webhooks/{w['id']}/{w['token']}?wait=true", body, auth=False)
    elif ch["type"] == 15:
        r = call("POST", f"/channels/{cid}/threads", {"name": title or text.splitlines()[0][:90], "message": {"content": text}})
    else:
        r = call("POST", f"/channels/{cid}/messages", {"content": text, "allowed_mentions": {"parse": []}})
    print(json.dumps({"id": r["id"], "channel": cid}, ensure_ascii=False))


def main():
    global DRY
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    DRY = "--dry-run" in a

    def opt(name, default=None):
        return a[a.index(name) + 1] if name in a else default

    cmd = a[0]
    if cmd == "whoami":
        me = call("GET", "/users/@me")
        gs = call("GET", "/users/@me/guilds")
        print(json.dumps({"bot": me["username"], "id": me["id"], "servers": [{"id": g["id"], "name": g["name"]} for g in gs]}, indent=2, ensure_ascii=False))
    elif cmd == "apply":
        apply(a[1], prune="--prune" in a)
    elif cmd == "channels":
        for c in sorted(call("GET", f"/guilds/{a[1]}/channels"), key=lambda c: (c.get("parent_id") or "", c["position"])):
            kind = {v: k for k, v in TYPES.items()}.get(c["type"], c["type"])
            print(f"{c['id']}  {kind:12} {c['name']}")
    elif cmd == "read":
        cid = resolve(a[1], a[2])
        msgs = call("GET", f"/channels/{cid}/messages?limit={opt('--limit', '30')}")
        for m in reversed(msgs):
            print(f"[{m['timestamp'][:16]}] {m['author'].get('global_name') or m['author']['username']}: {m['content']}")
    elif cmd == "invite":
        cid = resolve(a[1], a[2])
        days = int(opt("--days", "7"))
        inv = call("POST", f"/channels/{cid}/invites", {"max_age": days * 86400, "max_uses": int(opt("--uses", "0")), "unique": True})
        print(f"https://discord.gg/{inv['code']}  (expires: {'never' if days == 0 else f'{days} days'}, uses: {inv['max_uses'] or 'unlimited'})")
    elif cmd == "send":
        send(a[1], a[2], a[3], as_agent=opt("--as"), title=opt("--title"))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
