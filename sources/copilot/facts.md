---
platform: copilot
name: Microsoft 365 Copilot
updated: 19/11/2026

# Every fact the Copilot 101 and 201 rely on that Microsoft can change.
# value       what the course says
# applies_to  where it is true: copilot_chat (free with Microsoft 365), m365_copilot (paid licence), all
# seen_in     the deck or workbook it was taken from
# source      the vendor page that confirms it (null = not yet confirmed)
# checked     dd/mm/yyyy it was last confirmed, on screen or against the vendor help page (null = never)
# used_in     sections that use it, so a change lists what to review
#
# seen_in: deck, workbook or vendor. The client trail is kept outside this pack.
#
# Admins switch many of these on or off per tenant. Where a workbook named a client setting, it is in a note, not the value.

facts:
  name.platform:
    value: Microsoft 365 Copilot
    applies_to: [all]
    seen_in: product
    source: https://m365.cloud.microsoft
    checked: 18/11/2026
    used_in: [101.all, 201.all]

  name.saved_workspace:
    value: Workspaces
    one: a workspace
    alt: Notebooks
    applies_to: [m365_copilot]
    seen_in: vendor
    source: Microsoft (Copilot Notebooks is now Copilot Workspaces)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: Renamed from Notebooks. Older decks and workbooks still say Notebooks; one asks "Chats, Projects or Workspaces?"; whether Copilot has a separate "Projects" feature is to confirm on screen. Built for a team editing together. A recent deck still says Notebook (a hidden tour slide, "similar to Google NotebookLM") and opens it from the app bar's 9 dots, then Create or Notebooks.

  path.saved_workspace:
    value: [App bar, 9 dots, Notebooks]
    alt: Workspaces (renamed)
    applies_to: [m365_copilot]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-5, 201.module-4]
    note: A recent deck opens it from the 9 dots in the app bar, then Notebooks. Microsoft now calls Notebooks Workspaces (name.saved_workspace); confirm the menu label on screen.

  name.things_it_makes:
    value: Pages
    applies_to: [m365_copilot]
    seen_in: vendor
    source: Microsoft (Get started with Copilot Pages)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: A page you edit with Copilot and share. One 201 teaches notebook chat as "the kitchen" and Pages as "the dining table".

  name.long_research:
    value: Researcher
    applies_to: [m365_copilot]
    seen_in: deck
    source: Microsoft (Get started with Researcher)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: Searches work data (emails, meetings, files, chats) and the web. Shows its research plan before it starts, and you can edit it.

  name.research_models:
    value: [Auto, GPT, Claude, Model Council]
    applies_to: [m365_copilot]
    seen_in: workbook
    source: null
    checked: null
    used_in: [101.module-4]
    roles:
      Auto: GPT drafts the report, Claude refines it (default)
      GPT: OpenAI model, fast multi-step reasoning
      Claude: Anthropic model, strong at synthesis and long reports
      Model Council: Models compare answers and check each other
    note: Admins can switch Claude models off. A recent deck (19/11/2026) shows the same 4 options and roles in Researcher; the roles are the deck's words, not Microsoft's.

  name.data_agent:
    value: Analyst
    applies_to: [m365_copilot]
    seen_in: workbook
    source: null
    checked: null
    used_in: [101.module-6, 201.module-4]
    note: Works through data in files and spreadsheets, showing its working.

  name.prompt_helper:
    value: Prompt Coach
    applies_to: [m365_copilot]
    seen_in: workbook
    source: Microsoft Learn (Examine the Prompt Coach agent)
    checked: null
    used_in: [101.module-3, 101.module-4, 101.module-6, 201.module-2]
    note: A Microsoft-built agent. Admins control which agents appear.

  name.day_planner:
    value: Plan My Day
    applies_to: [m365_copilot]
    seen_in: workbook
    source: null
    checked: null
    used_in: [101.module-6, 201.module-2]
    note: 'Turns calendar, email and tasks into a plan. If it isn''t visible in the tenant, run the prompt in a normal chat.'

  name.agent_builder:
    value: Agent Builder
    advanced: Copilot Studio
    applies_to: [m365_copilot]
    seen_in: workbook
    source: Microsoft (Build your own agent; Agent Builder or Copilot Studio)
    checked: 12/11/2026
    used_in: [101.module-6, 201.module-4]
    note: Agent Builder is no-code, inside Copilot (instructions plus your knowledge). Copilot Studio is the full builder (actions, flows, connectors). Sharing usually needs admin approval; agents can be submitted to the org catalogue. A recent deck teaches 2 routes from Create agent, build with Copilot (describe it, answer its questions, check the setup, test and create) or build it yourself (instructions, knowledge, starter prompts), citing learn.microsoft.com agent builder pages accessed 25/10/2026.

  name.hand_off:
    value: Copilot Cowork
    available: preview
    applies_to: [m365_copilot]
    seen_in: workbook
    source: Microsoft (Copilot Cowork overview)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: Preview. Long, multi-step tasks end to end; plans, then asks for approval before it sends, schedules or posts. At m365.cloud.microsoft for people in the enabled group. One workbook notes usage is billed on top of the licence. Uses Edge (release notes 04/11/2026). A recent deck's screenshots show a Chat and Cowork switch at the top of the left navigation in New Copilot.

  name.response_modes:
    value: [Auto, Quick Response, Think Deeper]
    applies_to: [all]
    seen_in: workbook
    source: null
    checked: null
    used_in: [101.module-2]
    note: One workbook's facilitation notes say to confirm the mode labels against the live tenant on the day. A recent deck shows the same 3; the screen label is "Quick Response", and each has a line under it (Auto, decides how long to think; Quick Response, answers right away; Think Deeper, thinks longer for better answers). They sit in the same selector as the models (name.models).

  name.skills:
    value: Skills in Copilot in Excel and PowerPoint; custom skills in agents (preview)
    applies_to: [m365_copilot]
    seen_in: vendor
    source: Microsoft (Skills in Copilot in Excel; Skills in Copilot in PowerPoint; Skills in Agent Builder)
    checked: 12/11/2026
    used_in: [101.module-6, 201.module-4]
    note: "The same file format as Claude's skills. A recent deck's notes (Microsoft Learn agent builder pages, accessed 25/10/2026): custom skills are preview and need Frontier enrolment; knowledge and capabilities depend on licensing and organisation settings."

  name.in_apps:
    value: [Outlook, Teams, Word, Excel, PowerPoint, OneNote]
    applies_to: [m365_copilot]
    seen_in: workbook
    source: Microsoft Support (Welcome to Copilot in Word; Get started with Copilot in Excel; Edit with Copilot in PowerPoint), cited in a delivered deck's notes
    checked: null
    used_in: [101.all, 201.all]
    note: Features vary by licence, app version and organisation settings. Inside each app, Copilot sits bottom right, top right or in the sidebar.

  path.custom_instructions:
    value: [Copilot Chat, "... menu (top right)", Settings, Personalization, Custom instructions, Edit instructions]
    applies_to: [all]
    seen_in: workbook
    source: Microsoft (Customize how Copilot responds to you)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: The "..." menu is top right. The vendor explainer calls it "Chat settings, Personalization". If Personalization is missing or greyed out, the admin controls it. One workbook keeps the text under 1,500 characters; whether that is the field limit is to confirm.

  path.outlook_custom_instructions:
    value: [Outlook, Settings, Copilot Settings]
    applies_to: [m365_copilot]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-1]
    note: Release notes of 27/10/2026 added "Copilot Settings in classic Outlook for Windows". The path may differ between classic and new Outlook. Check both.

  path.memory:
    value: [Settings, Personalization, Saved memories]
    applies_to: [all]
    seen_in: vendor
    source: Microsoft (Manage Copilot Memory)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: The course says "turn on saved memories". Admins decide whether memory is available.

  path.references:
    value: Type / in the Copilot Chat box
    applies_to: [m365_copilot]
    seen_in: workbook
    source: null
    checked: null
    used_in: [101.module-2]
    note: Opens a references menu with tabs for emails (including shared and delegated mailboxes), Teams chats, Teams channels, people, meetings, files and images, SharePoint (up to 10 files or pages per site) and connectors. Needs work grounding on (see path.work_toggle); with it off, only files can be referenced.

  path.work_toggle:
    value: Work IQ button, top right of the chat
    alt: Work and Web tabs
    applies_to: [m365_copilot]
    seen_in: workbook
    source: null
    checked: null
    used_in: [101.module-2, 201.module-1]
    note: Work is your Microsoft 365 email, chats, files and meetings; Web is the public web. An older workbook (29/10) shows tabs; a later one (09/11) shows a "Work IQ" button. A recent deck (19/11) titles its slide "Work and Web tabs", but its screenshots show the "Work IQ" button. Confirm which the current screen shows.

  path.plus_menu:
    value: The + button in the chat box
    applies_to: [m365_copilot]
    seen_in: workbook
    source: null
    checked: null
    used_in: [101.module-2, 101.module-4]
    note: Add files; open Researcher and Analyst. One deck says "Start a new chat, select Researcher".

  path.agents:
    value: Agents, in the left navigation
    applies_to: [m365_copilot]
    seen_in: vendor
    source: Microsoft (Agents built by Microsoft)
    checked: 12/11/2026
    used_in: [101.module-3, 101.module-6]
    note: New agent (or Create agent) opens Agent Builder. Prompt Coach and Plan My Day are in the agents list. On screen 29/11/2026 (AIRE tenant, copilot.cloud.microsoft), the Agents flyout lists Frontline Agent (Preview), Writing Coach, Researcher and Workforce Insights, then New agent and More agents & plugins; Prompt Coach is pinned in the sidebar; Analyst and Plan My Day were not in the flyout. The slide's list of 4 needs a look at More agents & plugins before the next delivery.

  path.create:
    value: Create
    nav: [App bar, 9 dots, Create]
    applies_to: [m365_copilot]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-2]
    note: Images, infographics and brand kits. Name a brand owner before anyone loads a brand kit. First seen in a workbook. A recent deck opens it from the 9 dots in the app bar, the same menu that holds Notebooks; its own note asks for the path to be confirmed. The older layout also has Create in the left navigation.

  path.brand_kits:
    value: [Create, More, Brand kits]
    applies_to: [m365_copilot]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-2]
    note: The screen is "Manage Brand Kits", filtered All, Official or User. A kit holds logo variants and a colour palette, and Copilot applies it to every image. Kits can be shared ("Shared by"). Name a brand owner who sets it up, shares and publishes it and keeps it current. Capture screenshots on an AIRE or client kit only.

  path.library:
    value: Library
    applies_to: [m365_copilot]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-2, 101.module-5]
    note: "Your Pages and created images. First seen in a workbook. A recent deck: Pages, your finished, shareable work; Images, everything you have created. Library is in the left navigation in both the old and the New Copilot layout."

  path.saved_prompts:
    value: Hover over a prompt in the chat, then Save prompt
    alt: Copilot Prompt Lab, bookmark icon (vendor explainer, 12/11/2026)
    reuse: ["...", Prompt Gallery, Your prompts]
    applies_to: [all]
    seen_in: deck
    source: Microsoft (Save your favourite prompts)
    checked: 12/11/2026
    used_in: [101.module-3, 101.module-6]
    note: The "..." is in the prompt box. The vendor explainer calls the home "Copilot Prompt Lab" and the control a bookmark icon. Saved prompts are private to you. A recent deck (19/11/2026) confirms the workbook path (hover over your prompt, Save prompt, name it, then "..." in the prompt box, Prompt Gallery, Your prompts).

  path.scheduled_tasks:
    value: Save the prompt, then Schedule
    manage: Task icon, top of the left sidebar, then Scheduled
    applies_to: [m365_copilot]
    seen_in: vendor
    source: Microsoft (Schedule your Copilot prompts)
    checked: 12/11/2026
    used_in: [101.module-6, 201.module-2]
    note: Microsoft renamed scheduled prompts to scheduled tasks in November 2026, and the first release excludes Teams, Outlook and mobile. A workbook (09/11) still says "three dots, top right of a new chat, Manage scheduled". The vendor explainer path is newer. A recent deck (19/11/2026) still teaches the older path, saving the prompt, selecting Schedule and picking a time (the slide calls it "New scheduled Prompt"), then finding and editing it from the 3 dots at the top right of a new chat. Keep the vendor explainer path and confirm on screen.

  path.apps_menu:
    value: The apps menu, from Copilot Chat
    applies_to: [all]
    seen_in: workbook
    source: null
    checked: null
    used_in: [101.module-6]
    note: Inside each app, Copilot sits bottom right, in the sidebar, or top right. A recent deck calls Apps "your home base" for opening any Microsoft 365 app, and "not an AI feature".

  setting.new_copilot:
    value: New Copilot toggle, top right of the chat
    applies_to: [m365_copilot]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-2]
    note: A recent deck shows the old layout (Notebooks in the sidebar) beside the new one (Chat and Cowork switch, Work IQ, Researcher, Analyst and agents pinned). Participants may see either.

  name.agent_store:
    value: Agent Store
    applies_to: [m365_copilot]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-6]
    note: Where more prebuilt agents are found (a hidden bonus slide in a recent deck). Admins control which agents appear.

  connectors.visibility:
    value: Copilot only shows content you already have permission to open.
    applies_to: [m365_copilot]
    seen_in: workbook
    source: Microsoft (Data, privacy and security for Microsoft 365 Copilot)
    checked: null
    used_in: [101.all, 201.all]
    note: So check how files are shared, and that Copilot picked the right client and the latest version.

  data.boundary:
    value: Prompts, the data Copilot retrieves and its responses stay within the Microsoft 365 service boundary.
    applies_to: [m365_copilot]
    seen_in: workbook
    source: Microsoft (Data, privacy and security for Microsoft 365 Copilot; Enterprise data protection)
    checked: null
    used_in: [101.intro, 201.module-3]

  licence.shared_workspace:
    value: Sharing a workspace needs a Copilot or Copilot Chat licence. Not on Personal, Family or Pro consumer plans.
    applies_to: [copilot_chat, m365_copilot]
    seen_in: workbook
    source: Microsoft (Sharing Copilot notebooks)
    checked: 04/11/2026
    used_in: [101.module-5]

  data.training_use:
    value: "Prompts, the data Copilot retrieves and its responses stay within the Microsoft 365 service boundary and are not used to train the foundation models."
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "Derived from data.boundary; the training clause is to confirm on Microsoft's page."

  name.agent:
    value: Agents
    available: true
    one: an agent
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all]
    note: "Built-in agents (Researcher, Analyst, Prompt Coach) and your own, from path.agents."

  name.scheduled_run:
    value: a scheduled task
    applies_to: [m365_copilot]
    seen_in: vendor
    source: null
    checked: null
    used_in: [101.all]
    note: "How a saved prompt runs on its own; the steps are path.scheduled_tasks. Plan My Day (name.day_planner) runs the daily brief."

  name.connected_apps:
    value: Connectors
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "Microsoft Graph connectors bring other systems into Copilot. Confirm the label on screen."

  name.models:
    value: ["Claude (Opus)", "OpenAI (GPT)"]
    applies_to: [m365_copilot]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "The selector at the top of the chat holds the 3 response modes (name.response_modes) and then models from other vendors: Opus (labelled Claude) and GPT (labelled OpenAI, with a submenu). Only where the tenant allows them; admins can switch Claude models off."

  name.reusable_instructions:
    value: Agents
    one: an agent
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "Copilot's reusable instructions are agents built in Agent Builder (name.agent_builder); skills exist in Excel and PowerPoint (name.skills)."

  path.deep_research:
    value: ["Agents", "Researcher"]
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "From path.agents and name.long_research; one deck also opens it from the + button (path.plus_menu)."

  path.settings:
    value: ["Copilot Chat", "... menu (top right)", "Settings"]
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "The start of path.custom_instructions; the ... menu is top right."

  path.skills:
    value: ["Agents", "New agent"]
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "Opens Agent Builder (path.agents note)."

---

# Microsoft 365 Copilot: platform facts

Everything in the Copilot 101 and 201 that changes when Microsoft ships an update lives in the front matter above. The course files (`101.md`, `201.md`) refer to a fact by its key, such as `{{facts.path.saved_prompts}}`, so a change is made once here. The process is the same as `../claude/facts.md`.

**Checked so far.** 13 of 41 facts carry a checked date, mostly from a vendor explainer (Microsoft help pages, 12/11/2026), not from the screen. The rest are taken from workbooks and need a first check. Copilot changes by tenant: an on-screen check needs AIRE's own Microsoft 365 tenant with a Copilot licence (decided 18/11/2026: no new tenant; the trainer confirms on screen in the client's tenant during session setup, see `../../docs/decisions.md`, 1).

**Where the sources disagree** (a checked Microsoft page wins; otherwise the newest deck; then confirm on screen):

| Fact | Decks and workbooks | Microsoft help pages |
|---|---|---|
| Saved workspace | Notebooks (28/10, 09/11, 19/11) | Workspaces (Microsoft page, checked 12/11) |
| Scheduled prompts | Three dots, Manage scheduled (09/11, 19/11) | Scheduled tasks, Task icon (Microsoft, November 2026) |
| Work grounding | Work and Web tabs (28/10); Work IQ button (09/11; screenshots 19/11, though its slide title still says tabs) | None checked. The value follows the newest deck: Work IQ button |
| Saved prompts home | Prompt Gallery (3 decks and workbooks, latest 19/11) | Save your favourite prompts (checked 12/11) gives the Prompt Gallery path; the vendor explainer says Prompt Lab and a bookmark icon (kept as `alt`) |

## Watch list

| Date | Feature | Note |
|---|---|---|
| 04/11/2026 | Copilot Cowork uses Edge | 201 candidate |
| 27/10/2026 | Copilot settings in classic Outlook for Windows | Affects `path.outlook_custom_instructions` |
| 27/10/2026 | Web link as a reference, and a new design, in Notebooks (now Workspaces) | Affects Module 5 screenshots |
| 10/2026 | Researcher connectors for HubSpot and Canva | Watch |

## Change log

| Date | Fact | Change | Source |
|---|---|---|---|
| 16/11/2026 | all | File created from a Copilot 101-201 deck (12/11/2026), 4 workbooks, a vendor explainer and the update test | Decks and workbooks |
| 18/11/2026 | name.platform, name.in_apps | Added name.platform. Renamed name.office_apps to the shared template key | Shared 101 and 201 templates |
| 18/11/2026 | data.training_use, name.agent, name.connected_apps, name.models, name.reusable_instructions, path.deep_research, path.settings, path.skills | Added for the shared 101 and 201 templates, derived from facts already here; not yet checked | This file |
| 19/11/2026 | name.models, name.response_modes, name.research_models, path.create, path.brand_kits, path.library, name.saved_workspace, path.saved_prompts, path.scheduled_tasks, path.work_toggle, setting.new_copilot, name.agent_store, name.in_apps, name.agent_builder, name.skills, name.hand_off, path.apps_menu | Read a new Copilot 101 deck (v4). name.models now holds the model selector, with Claude and GPT models beside the 3 modes. Added path.brand_kits, setting.new_copilot and name.agent_store. Notes added where v4 confirms or contradicts a fact; nothing marked checked | That deck; Microsoft Support and Learn pages cited in its notes |
| 19/11/2026 | name.connected_apps, name.reusable_instructions, name.agent, name.hand_off, name.saved_workspace, name.scheduled_run, path.saved_workspace, name.models, name.response_modes, path.work_toggle, path.saved_prompts, path.settings, path.custom_instructions, used_in on the 18 template keys | Template fixes: capitalised and singular forms (`one`) so template sentences read; `available` on hand-off and agent (Cowork is preview); added name.scheduled_run and path.saved_workspace; name.models holds only vendor models; "Quick Response" as on screen; Work IQ button is the value (newest deck); Prompt Lab kept as alt; the "..." step named; used_in set to the whole course. New values unchecked | Latest Copilot 101 deck; shared template review |
