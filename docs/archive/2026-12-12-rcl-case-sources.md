# rcl case study: where each fact was read (12 Dec 2026)

Written in the Personal Assistant chat (Claude Fable 5.2, one chat, no agents). The two repos are private:
the hub `apcanario/personal-assistant-vault` and the data repo `apcanario/vault-whatsapp`. Read on 12 Dec 2026 at hub
commit f7d902a and data repo commit fdedcbb. No chat text was opened: only `app/README.md`, `app/portfolio/` and
`app/kit/play/` of the data repo.

| On the page | Read from |
|---|---|
| 666,260 lines | hub `system/search-index.md`: 635,108 chat rows + 31,152 vault rows |
| 15/15, five steps | hub `system/audit/recall-tests.md`, score table, phases 2 to 6 |
| Six chats, each ending on the next message; five set for Sonnet, one for Opus | hub `system/handoff/recall-handoff.md`, status table and "How you work in this chat" |
| One address | data repo `app/README.md`: the Content-Security-Policy allows `https://api.anthropic.com` only |
| Any AI can open it | hub `AGENTS.md`; `system/system-map.md`, decision of 2026-12-12 |
| 48 paragraphs; 55 dated, 22 not dated; "a wrong date is worse than no date" | hub `recall-tests.md` rows of phases 3 and 4; handoff, phase 4 |
| The map is the app; "where is the globe" | hub `projects/rcl.md`; data repo `app/portfolio/notes.md` |
| Index inside the app, key on the phone, no text in a hit list | hub `projects/rcl.md`, Decisions; data repo `app/README.md` |
| API on a home server, six repos, chat bot; discontinued | hub `projects/pcblueprint.md` |
| The two questions | hub handoff, "Purpose" |
| 716 chats; "you expect me to answer 147 questions?"; 50 messages; 16 answers | hub `log/2026-12.md` |
| 3,678 days | hub `days/days.json`, counted |
| Title under the status bar, no filters, both rebuilt | hub `log/2026-12.md`; `projects/rcl.md` |
| Ask: one answer from ten hits, then a chat with four tools | hub `projects/rcl.md`; data repo `app/README.md` |
| Next: a version with none of his data | data repo `app/kit/play/listing.md` |
| 167 commits, first 2026-09-28 | `git rev-list --count`: hub 155, data repo 12 |

Not on the page, on purpose: any person's name, any chat text, health and money notes, the reason the brain exists
(that is `why`, Pedro's own words), and a line on use (`[outcome].use`, his own or absent).

Not done: a shot of Ask as the chat it is now (`v1-ask.jpg` is the earlier screen); a fresh reviewer; the browser tier
and `tools/verify.py` (the change to `tools/` is five lines in `fetch.py` and one rule in `check.py`).
