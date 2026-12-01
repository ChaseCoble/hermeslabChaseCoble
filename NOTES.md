# Lab Notes

## 2026-11-30: Server setup and Telegram (written afterward from the chat and memory)
- **Goal:** Get my Hermes agent connected over Telegram without installing
  Telegram on my pilot computer.
- **What happened:** My SSH shell couldn't find `hermes`. I found the launcher
  at `/opt/hermes/bin/hermes` and ran it with `HERMES_HOME=/opt/data`. My server
  runs v0.18.0. I moved the bot token through a temporary web session.
- **How I checked it:** My first check showed `.env` hadn't changed and had no
  active Telegram settings. After I updated it, the bot replied. I changed
  `.env` to mode 600, confirmed it was readable by `hermes`, and sent another
  message. The bot replied correctly. 
- **What I corrected or decided:** The export options Claude suggested from the
  current docs didn't match my server. My version's help showed no `--redact`
  or `--format`, so I'll need to redact exports by hand. I logged out of the web
  session and cleared my clipboard. Mode 600 blocks other ordinary users, but
  not processes running as `hermes`.
- **AI help:** Claude helped with planning, the task checklist, setup commands
  and security explanations. I ran the server commands.

## 2026-12-1: Repository Setup and Skill Development
- **Goal:** Set up the code repository, and design/build a custom skill
- **What happened:** Decided on where I would keep local records. Since I use a 
  dedicated development virtual machine I chose to utilize that.
