---
client: <Client name>
slug: <client-slug>              # the getaiready.now/training/<slug> name
platform: <platform-id>
level: AI_101                    # AI_101 or AI_201
date: <dd/mm/yyyy, or null>      # first session; null until confirmed, and the title slide shows [Session date]
sessions: <n>                    # 1, or the number of sessions the course is split over; say which modules each session covers
participants: <n>
trainers: [<Name>, <Name>]
location: <venue or online, or null>
plan: <the client's licence or plan, e.g. Business, Enterprise, Edu, or null>   # some facts depend on it
modules: [intro, module-1, module-2, wrap-up]    # section ids from the course file, in delivery order
client_logo: <path or Drive id, or null>

sources:                         # where every example below came from
  proposal: <file or Drive id>   # accepted proposal: modules and timings
  sow: <file or Drive id>
  discovery_call: <date or record id>
  pre_survey: <file, or null>
  deck: <the client's earlier or reference deck, with the date read, or null>
  workbook: <getaiready.now/training/<slug>/workbook, with the date read, or null>

connectors: [<connector>]        # switched on for this client now
later: [<connector>]             # a later decision, named so the trainer can say so
data_rules: <what may go into the tool, e.g. Public and Internal only>
---

# <Client name>: client examples

One file per client engagement. The builder fills each **Client example slot** in the course file from the section below with the same id. One bold label per slot, worded as below, so every client file reads the same. A slot with no entry here shows on the slide as "[Client example: ...]" for the trainer to finish. A slot the client is not taught says "Not taught for this client" and why.

Rules: real work from the client's own world; no client data above the agreed classification; every figure has its source. Mark where each entry came from (proposal, workbook, deck, or "AIRE, for this example"). UK English, dd/mm/yyyy, no em dashes.

## intro

- **Risks:** <the client's own real risks, e.g. personal accounts, data residency in contracts, with the source and the date checked>.

## module-2

- **Connectors now and later:** <on now>; later: <a later decision>.
- **Known limitations:** <in the client's world, e.g. old drafts, another client's work>.
- **One real file per app:** <app, team: file, the prompt to run on it>.
- **Which tool for which work:** <platform note; e.g. this tool for everyday work, a specialist tool for one job>.

## module-3

- **RCRO worked example:** one-line ask "<...>". Role <...>. Context <...>. Request <...>. Output <...>.
- **Prompt booster starting prompt:** "<a basic prompt in the client's words>"
- **Restrict, Write, Check, Think:** Restrict "<line>", for <...>. Write "<line>", for <...>. Check "<line>", for <...>. Think "<line>", for <...>.
- **Sample document:** <a fictional 2-page document made for the training, where it is, and the question the Restrict prompt asks of it>.
- **Evidence check, use it for:** <the work that needs it>; skip it for <low-stakes work>.

## module-4

- **Research report we ran on the client:** <topic, number of sources, minutes taken, 2 or 3 findings, where the report is>.

## module-5

- **Saved workspace use cases:** <one per team, with the files and chats each holds>.
- **One saved workspace per level:** Hub <...>; Workspace <...>; System <...>.

## module-6

- **Access layer:** <the client's systems a connector would reach>.
- **Live demo:** <the reusable instruction set run live, and what it does>.
- **Meeting chain:** <research, plan, discuss and follow-up steps for one of the client's meetings>.
- **2 reusable instruction ideas:** <name>: inputs <...>, output <...>, the process it repeats. <name>: inputs <...>, output <...>, the process it repeats.
- **Triage categories:** <e.g. Action today, Action this week, FYI, Delegate>.
- **3 poll tasks:** <task> (<answer>); <task> (<answer>); <task> (<answer>).
- **2 test inputs:** <each with its known answer>.
- **4 personal agent ideas:** <name, what it does>.
- **Hand-off tasks by team:** <platform note; 3 tasks, each ending "Show me your plan first">.

## wrap-up

- **First solo hand-off task:** <on the client's own exports; only where the platform has hand-off>.
