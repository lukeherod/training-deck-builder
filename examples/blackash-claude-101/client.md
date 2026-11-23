---
client: Blackash
slug: blackash                   # the getaiready.now/training/blackash name
platform: claude
level: AI_101
date: 11/11/2026                 # date of the Blackash workbook and deck v1; no other session date in the sources
sessions: 1
participants: null               # not in the sources read; take it from the SOW before the deck goes out
trainers: null                   # not in the sources read; take them from the SOW before the deck goes out
modules: [intro, module-1, module-2, module-3, module-4, module-5, module-6, wrap-up]
location: null                   # not in the sources read
plan: null                       # Claude Team or Enterprise assumed for connectors; confirm from the SOW
client_logo: null                # no approved Blackash logo file in the project

sources:                         # where every example below came from
  proposal: null
  sow: null
  discovery_call: null
  pre_survey: null
  workbook: getaiready.now/training/blackash/workbook (11/11/2026)
  deck: Claude 101 (Blackash) v1, 11/11/2026

connectors: [Microsoft 365 (Outlook, SharePoint, OneDrive, Teams)]
later: [WorkflowMax (no connector yet)]
data_rules: Public and Internal only. Nothing from a client contract with a data residency clause goes into Claude.
---

# Blackash: client examples

Blackash is a NSW bushfire planning consultancy. Each entry says where it came from: **Blackash workbook** (11/11/2026), **Blackash deck** (v1) or **AIRE draft** (written for this example from Blackash's own world, nothing taken from client data).

Rules: real work from the client's own world; no client data above the agreed classification; every figure has its source. UK English, dd/mm/yyyy, no em dashes.

## intro

- **Risks:** work done on a personal Claude account; client contracts with data residency clauses, as Claude stores data in Anthropic's US cloud. Source: Anthropic Privacy Center and Claude Help Centre, checked 10/11/2026 (Blackash workbook).

## module-2

- **Connectors now and later:** on now, Microsoft 365: Outlook, SharePoint, OneDrive and Teams. Later, WorkflowMax: no connector yet (Blackash workbook).
- **One real file per app:** Word, a draft bushfire assessment report section to tighten. Excel, a WorkflowMax job export to summarise by status. Outlook, a long council request-for-information thread to summarise and answer. Use an approved file or a sanitised copy (AIRE draft).
- **Known limitations (AIRE draft):** connectors see everything you can open in SharePoint, so a superseded report draft or another client's site file can surface. Check the source is the latest version.

## module-3

- **RCRO worked example:** One-line ask: "How can AI save me time this week?" Role: an AI productivity coach for a NSW bushfire planning consultancy. Context: a [role] at Blackash who writes bushfire assessment reports, council submissions and client emails. Request: 5 ways to save time this week. Output: each with an example prompt, who it affects and one check (Blackash workbook).
- **Prompt booster starting prompt:** "I work at Blackash and spend hours writing bushfire reports and council submissions. How can AI help me?" (AIRE draft, in the Asics pattern).
- **Restrict, Write, Check, Think:** Restrict, "Only use this report. If it's missing, write NOT STATED.", for reports, consents, legislation. Write, "Here are 2 paragraphs from past reports. Match their style.", for report sections, client emails. Check, "Act as a council assessor. Quote every line you'd question.", for expert evidence, council submissions. Think, "Ask me questions one at a time before you answer.", for new processes, tricky client situations (Blackash workbook).
- **Sample document:** a fictional 2-page sample bushfire report PDF made for the training. The Restrict prompt asks for the BAL rating for the site (Blackash workbook). File location not recorded in the sources.
- **Evidence check, use it for (AIRE draft):** BAL assessments, bushfire management plans, council submissions and fee proposals; skip it for brainstorming.

## module-4

- **Research report we ran on the client:** the Blackash report (Blackash deck). Topic, source count and minutes are not recorded in the sources; read them off the report and add them here. Topic to show until then: how NSW bushfire planning consultancies are using AI in assessment and reporting work.

## module-5

- **Saved workspace use cases:** assessments team, one project per report type; planning team, one project per council submission type; operations, one project for weekly job updates from WorkflowMax exports (AIRE draft).
- **One saved workspace per level:** Hub, Planning rules Q&A; Workspace, Bushfire hazard assessment; System, Monday inbox triage (Blackash workbook).

## module-6

- **Access layer:** Microsoft 365 (Outlook, SharePoint, OneDrive, Teams) through the connector now; WorkflowMax later, no connector yet (Blackash workbook).
- **Live demo:** email-triage, built live with the build-together prompt and run on 5 recent emails (Blackash workbook).
- **Meeting chain (AIRE draft):** a council pre-lodgement meeting. Research, /site-history and /planning-rules-check; plan, /council-requirements and /prepare-agenda; discuss, /discussion-points and /devils-advocate; follow up, /meeting-summary and /email-follow-up.
- **2 reusable instruction ideas:** fee-proposal-drafter: inputs, the enquiry email and site details; output, a fee proposal in Blackash's format; the process it repeats, scoping and pricing a new job (Blackash deck, detail AIRE draft). bal-report-checker: inputs, a draft bushfire report and its source documents; output, a table of every claim with its source or NOT IN SOURCE; the process it repeats, the check before a report goes out (AIRE draft).
- **Triage categories:** Action today, Action this week, FYI, Delegate (Blackash workbook).
- **3 poll tasks:** drafting fee proposals for new enquiries (skill); all the work for one large subdivision client (project); checking every bushfire report before it goes out (skill) (AIRE draft).
- **2 test inputs:** the sample bushfire report PDF, where the BAL rating is known; a past fee proposal with 3 planted errors (AIRE draft).
- **4 personal agent ideas (shown as scheduled task ideas; Claude has no separate personal agent):** Planning Rules Guide; Job Intake Assistant; Council RFI Responder; Weekly Job Update Drafter (AIRE draft, in the Gadens pattern).

## wrap-up

- **First solo hand-off task:** point Cowork at last month's WorkflowMax job exports in a SharePoint folder and ask for one summary deck, then check every number (AIRE draft).
