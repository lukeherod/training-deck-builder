---
platform: gemini
name: Gemini (Google Workspace)
updated: 29/11/2026

# Every fact the Gemini 101 and 201 rely on that Google can change.
# value       what the course says
# applies_to  where it is true: workspace (Google Workspace business and enterprise editions), personal (personal Google account), ai_pro, ai_ultra, all
# seen_in     where it was taken from (no current Gemini deck: see 101.md)
# source      the Google page that confirms it (null = not yet confirmed)
# checked     dd/mm/yyyy it was last confirmed, on screen or against the vendor help page (null = never)
# used_in     sections that use it, so a change lists what to review
#
# Sources read on 16/11/2026: the Gemini app release notes, the Google Workspace Updates feed, and Gemini Apps Help.
# Google's own help pages disagree on some menu labels; the note says so where they do.

facts:
  name.platform:
    value: Gemini
    applies_to: [all]
    seen_in: product
    source: https://gemini.google.com
    checked: 18/11/2026
    used_in: [101.all, 201.all]

  name.reusable_instructions:
    value: Skills
    one: a skill
    applies_to: [all]
    seen_in: release-notes
    source: https://gemini.google/release-notes/ (30/09/2026); Workspace Updates (09/11/2026)
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Reusable instructions saved as Markdown (SKILL.md). Gemini runs a matching skill automatically, or you call one or more with @. In Workspace, skills work in Gmail, Docs, Slides, Drive and Chat (web, plus the Chat mobile app), and are created, tested and shared in Workspace Studio or drafted in Docs. Skills in Workspace are not yet in Sheets.

  name.gems:
    value: Gems
    applies_to: [all]
    seen_in: deck
    source: https://gemini.google/release-notes/ (30/09/2026)
    checked: 16/11/2026
    used_in: [101.module-6]
    note: Being replaced. Google says skills "will soon replace Gems" and Gems will be migrated to skills automatically when they go. An older deck (31/08/2026) teaches Gems as the reusable tool. Teach skills; mention Gems only for people who already have them.

  name.saved_workspace:
    value: Gemini Notebook
    one: a notebook
    applies_to: [all]
    seen_in: release-notes
    source: Workspace Updates (23/10/2026, Gemini Notebook as a Connected App)
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Notebooks hold sources and notes on one topic, and Gemini answers from them. In a Gemini chat, type @Gemini Notebook to create a notebook, add sources, save notes or ask questions. Admins control it with the "Gemini" and "Gemini Notebook" access settings. On screen 29/11/2026, AIRE's Google Workspace account (Work, Pro), typing @ in a chat lists Gemini Notebook under Connectors, and Notebooks sits in the left menu with New notebook. Whether Gemini Notebook is NotebookLM renamed is to confirm (an older deck taught "Introduction to NotebookLM").

  path.customise:
    value: Left menu, Customise
    applies_to: [all]
    seen_in: release-notes
    source: https://gemini.google/release-notes/ (13/10/2026)
    checked: 16/11/2026
    used_in: [101.module-2, 101.module-6]
    note: One place to tailor how Gemini responds, discover and connect apps (more than 40) and add skills. Rolling out on web, mobile and the Windows and macOS apps.

  path.custom_instructions:
    value: [Settings and help, Personal context, Your instructions for Gemini, Add]
    alt: [Settings, Personal Intelligence]
    applies_to: [all]
    seen_in: help-pages
    source: https://support.google.com/gemini/answer/16598625
    checked: null
    used_in: [101.all, 201.all]
    note: Google's pages use 2 labels; "Personal Intelligence" is the newer one and only shows when Gemini's language is English. Confirm on screen. Some pages say instructions need a Google AI plan; confirm for Workspace accounts. On screen 29/11/2026, AIRE's Google Workspace account (Work, Pro), not in the Settings menu or Customise, so likely off or admin-controlled for Workspace. Check the client's account before teaching it.

  path.memory:
    value: [Settings and help, Saved info]
    applies_to: [all]
    seen_in: help-pages
    source: https://support.google.com/gemini/answer/15637730
    checked: null
    used_in: [101.all, 201.all]
    note: You can also ask Gemini to remember something during a chat. Memory of past chats needs Keep activity on, and is not available on work or school accounts or in the EEA, Switzerland or the UK (per Google's page). For Workspace clients, teach instructions and saved info, not past-chat memory. On screen 29/11/2026, AIRE's Google Workspace account (Work, Pro), Saved info is not in the Settings menu and /saved-info redirects home. Check the client's account before teaching it.

  name.long_research:
    value: Deep Research
    applies_to: [all]
    seen_in: deck
    source: https://support.google.com/gemini/answer/15719111
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Gemini drafts a research plan; Edit plan before you start. Sources can include Gmail and Drive as well as Google Search (on by default; deselect it to limit the research). Past reports are under Recent only if Keep activity is on. 18 and over. Also in Workspace apps (Docs Editors Help, "Use Deep Research in Gemini in Workspace apps").

  path.deep_research:
    value: ["+", More tools, Deep Research]
    alt: [Tools, Deep Research]
    applies_to: [all]
    seen_in: product
    source: https://support.google.com/gemini/answer/15719111
    checked: 29/11/2026
    used_in: [101.all, 201.all]
    note: Google's desktop and mobile pages use different labels for the button in the text box. On screen 29/11/2026, AIRE's Google Workspace account (Work, Pro), + in the text box, More tools, Deep Research; then Sources (Search on by default, Gmail, Drive, Chat) and Files.

  name.canvas:
    value: Canvas
    applies_to: [all]
    seen_in: deck
    source: https://gemini.google/release-notes/ (21/07/2026)
    checked: 16/11/2026
    used_in: [101.module-2, 101.module-4]
    note: Where Deep Research reports are visualised, shared and exported on desktop, and where Gemini builds prototypes.

  name.things_it_makes:
    value: Files in the chat (documents, spreadsheets, slide decks, PDFs)
    applies_to: [all]
    seen_in: release-notes
    source: Workspace Updates (29/10/2026)
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Generate, preview and edit files in the chat, then open them in Docs, Sheets or Slides, or download as PPTX or PDF. PDF editing works on web and mobile; other formats on the web only. No admin control.

  name.models:
    value: [Gemini 4 Hydrogen, Gemini 4 Neon, Gemini 4 Carbon]
    applies_to: [all]
    seen_in: product
    source: https://gemini.google.com (model drop-down)
    checked: 29/11/2026
    used_in: [101.all, 201.all]
    note: Argon is the frontier model for complex tasks (Google AI Pro and Ultra). 3.6 Flash is for everyday tasks, available to everyone. Chosen from the model drop-down. On screen 29/11/2026, AIRE's Google Workspace account (Work, Pro), the drop-down shows Auto, Everyday help (4 Hydrogen), Deeper analysis (4 Neon, marked New), Code and complex work (4 Carbon) and Thinking level. Argon and 3.6 Flash, from the release notes, no longer show. Plans may differ.

  name.connected_apps:
    value: Connected Apps
    applies_to: [all]
    seen_in: release-notes
    source: https://support.google.com/gemini (Use & manage Connected Apps in Gemini)
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Gmail, Drive, Gemini Notebook and more. Manage in Settings, Connected Apps, or through Customise. Use with @ and the app name.

  name.in_apps:
    value: Gemini in Gmail, Docs, Sheets, Slides, Drive, Meet, Chat, Forms and Vids
    applies_to: [workspace]
    seen_in: deck
    source: https://support.google.com/docs/answer/14615114
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Recent changes, 10/11/2026 Gmail AI Overview summaries and Help me write for all Workspace users aged 18 and over (admins can turn them off); 30/10 editing whole presentations in Slides; 28/10 cell-level citations in Sheets' Fill with Gemini; 05/11 insights in Forms; 05/11 Gemini Omni in Vids.

  name.workspace_studio:
    value: Google Workspace Studio
    applies_to: [workspace]
    seen_in: release-notes
    source: Workspace Updates (09/11/2026)
    checked: 16/11/2026
    used_in: [201.module-4]
    note: Where teams build, test and share skills, and build flows that start manually or on a schedule. A skill can trigger a flow.

  name.agent:
    value: Gemini Spark
    available: false
    one: a Gemini Spark agent
    applies_to: [ai_ultra]
    seen_in: release-notes
    source: https://gemini.google/release-notes/ (19/05/2026)
    checked: 16/11/2026
    used_in: [101.all]
    note: A 24/7 personal agent. Beta for Google AI Ultra in the US, aged 18 and over. Not on Workspace plans (available false); the 101 teaches the daily brief as name.scheduled_run instead. Watch.

  name.scheduled_run:
    value: a scheduled Workspace Studio flow
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all]
    note: "How the daily brief runs on its own for a Workspace client (name.workspace_studio). Confirm on screen."

  connectors.visibility:
    value: Gemini only retrieves Workspace content you already have access to.
    applies_to: [workspace]
    seen_in: help-pages
    source: https://support.google.com/a/answer/15706919
    checked: 16/11/2026
    used_in: [101.all, 201.all]

  data.training_use:
    value: Google does not use Workspace customer data to train or improve its generative AI models without permission. Prompts and responses stay within your organisation.
    applies_to: [workspace]
    seen_in: help-pages
    source: https://workspace.google.com/security/ai-privacy/
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Personal accounts differ; their data may be used for training. Google cites ISO 42001, BSI C5 and FedRAMP High for Gemini. Existing DLP, IRM and client-side encryption can restrict what Gemini reads.

  name.hand_off:
    value: null
    available: false
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "No hand-off mode for business accounts (no Cowork or Work equivalent): every (if hand-off) unit in the template is dropped. Gemini Spark (name.agent) is consumer beta only."

  path.settings:
    value: ["Settings"]
    applies_to: [all]
    seen_in: product
    source: https://gemini.google.com
    checked: 29/11/2026
    used_in: [101.all, 201.all]
    note: "The gear at the bottom of the left menu, beside your name. On screen 29/11/2026, AIRE's Google Workspace account (Work, Pro), it lists Gems, Theme, Media watermark, Location and Activity."

  path.skills:
    value: ["Customise", "Skills"]
    applies_to: [all]
    seen_in: product
    source: https://gemini.google.com/customize/skills
    checked: 29/11/2026
    used_in: [101.all, 201.all]
    note: "From path.customise, which holds apps and skills. On screen 29/11/2026, AIRE's Google Workspace account (Work, Pro), Customise has 3 tabs, Discover, Connectors and Skills; Skills has Create and 5 Google skills to add."

---

# Gemini: platform facts

Everything in the Gemini 101 and 201 that changes when Google ships an update lives in the front matter above. The process is the same as `../claude/facts.md`.

**Checked so far.** 16 of 22 facts carry a checked date, from Google's release notes, the Workspace Updates feed and Gemini Apps Help on 16/11/2026. The 6 without one: `path.settings`, `path.skills`, `name.hand_off` and `name.scheduled_run` (added 18/11 and 19/11/2026), and `path.custom_instructions` and `path.memory`, reset on 19/11/2026 when their first step became "Settings and help". None has been checked on screen, which needs a Workspace account with Gemini (decided 18/11/2026: AIRE's own Google Workspace, see `../../docs/decisions.md`, 1). Google's own pages disagree on 2 menu labels (`path.custom_instructions`, `path.deep_research`), so those need a look at the real app first.

**Gemini needs both update sources.** The Gemini app release notes had nothing between 13/10 and 16/11/2026, while the Workspace Updates feed had 9 Gemini posts in the same weeks. The weekly check reads both (`../README.md`).

## Watch list

| Date | Feature | Note |
|---|---|---|
| 13/10/2026 | Google Antigravity (coding agent) in the Gemini macOS app | Not for the 101 |
| 28/10/2026 | Immersive explorations in the Gemini app | Candidate for the tour |
| 19/05/2026 | Gemini Omni (video), Gemini Live inside chat | Candidates for the tour |

## Change log

| Date | Fact | Change | Source |
|---|---|---|---|
| 16/11/2026 | all | File created from Google's release notes, the Workspace Updates feed and Gemini Apps Help. An older deck (31/08/2026) was used only to see what the old course taught | help pages; release notes |
| 18/11/2026 | name.platform, path.custom_instructions, path.memory, name.in_apps | Added name.platform. Renamed path.instructions, path.saved_info and name.workspace_apps to the shared template keys | Shared 101 and 201 templates |
| 18/11/2026 | name.hand_off, path.settings, path.skills | Added for the shared 101 and 201 templates, derived from facts already here; not yet checked | This file |
| 19/11/2026 | name.reusable_instructions, name.saved_workspace, name.agent, name.hand_off, name.scheduled_run, path.custom_instructions, path.memory, used_in on the 18 template keys | Template fixes: singular forms (`one`); name.hand_off value null and `available: false`; name.agent `available: false` for Workspace; added name.scheduled_run; custom instructions and memory paths start "Settings and help", as path.settings does, so checked reset to null until seen on screen; used_in set to the whole course | Shared template review |
| 29/11/2026 | path.settings, path.skills, path.deep_research, name.models, path.custom_instructions, path.memory, name.saved_workspace | Checked on screen with AIRE's Workspace account while capturing screenshots. Settings is now "Settings"; Deep Research is under + > More tools; the models are 4 Hydrogen, 4 Neon and 4 Carbon; instructions and saved info were not found | gemini.google.com |
