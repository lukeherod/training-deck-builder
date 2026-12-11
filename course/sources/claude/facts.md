---
platform: claude
name: Claude
updated: 19/11/2026

# Every fact the 101 and 201 rely on that Anthropic can change.
# value     what the course says
# applies_to  plans where it is true (all, pro, max, team, enterprise)
# seen_in   the deck or workbook it was taken from
# source    the vendor page that confirms it (null = not yet confirmed)
# checked   dd/mm/yyyy it was last confirmed, on screen or against the vendor help page (null = never)
# used_in   sections that use it, so a change lists what to review
#
# seen_in: deck, workbook or vendor. The client trail is kept outside this pack.

facts:
  name.platform:
    value: Claude
    applies_to: [all]
    seen_in: product
    source: https://claude.ai
    checked: 18/11/2026
    used_in: [101.all, 201.all]

  name.saved_workspace:
    value: Projects
    one: a project
    applies_to: [pro, max, team, enterprise]
    seen_in: deck
    source: https://support.claude.com (What are projects?; Create and manage projects)
    checked: 12/11/2026
    used_in: [101.all, 201.all]

  name.reusable_instructions:
    value: Skills
    one: a skill
    applies_to: [all]
    seen_in: deck
    source: https://support.claude.com (What are skills?; Use skills in Claude)
    checked: 12/11/2026
    used_in: [101.all, 201.all]

  name.hand_off:
    value: Cowork
    available: true
    applies_to: [pro, max, team, enterprise]
    seen_in: deck
    source: https://support.claude.com (Claude Cowork and chat; Scheduled tasks in Claude Cowork)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: A 201 deck says "Anthropic is merging Cowork into chat". A recent deck shows a Chat / Cowork toggle. An admin can switch Cowork off; scheduled tasks and linking a local folder to a project then stop working.

  name.things_it_makes:
    value: Artifacts
    applies_to: [all]
    seen_in: deck
    source: https://support.claude.com (What are artifacts?; Share artifacts)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: Artifacts start private. Ask for one by name ("Make this an artifact").

  name.long_research:
    value: Research
    applies_to: [pro, max, team, enterprise]
    seen_in: workbook
    source: https://support.claude.com (Use research on Claude)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: The decks and workbooks still title the module "Deep Research". The control on screen is "Research". It needs web search on, and uses the connectors switched on for that chat.

  name.models:
    value: [Fable, Opus, Sonnet, Haiku]
    applies_to: [all]
    seen_in: workbook
    source: on screen, Claude Team (AIRE), 11/12/2026
    checked: 11/12/2026
    used_in: [101.all, 201.all]
    roles:
      Fable: Your hardest work. The most autonomous model, for work that takes planning, not just reasoning.
      Opus: Specialised complex tasks. Deep reasoning for difficult problems.
      Sonnet: Everyday work. The versatile collaborator for most problems.
      Haiku: Instant answers. The most efficient model for small, routine requests.
    note: A recent deck pairs models with effort ("Fable at any effort", "Opus at low effort", "Sonnet at high effort"). Admins can switch models off, Fable included. Opus costs twice as much per token as Sonnet. The picker shows Fable 5.2, Opus 5.5, Sonnet 5.5 and Haiku 5.5, with Effort in the same menu.

  name.effort_levels:
    value: [Low, Medium, High, Max]
    applies_to: [all]
    seen_in: vendor
    source: https://support.claude.com (Model, effort and thinking settings)
    checked: 12/11/2026
    used_in: [101.module-2, 201.day1-module-1]
    note: Low and Medium are quicker. High and Max are more thorough and use more allowance. Thinking is a separate setting from effort, always on for the current Opus and Sonnet.

  name.in_apps:
    value: Claude in Word, Excel, PowerPoint and Outlook
    applies_to: [team, enterprise]
    seen_in: vendor
    source: https://support.claude.com (Use Claude for Word; Connectors and Skills in the Office add-ins)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: Found on the Home ribbon. Skills switched on in Claude come with it (type / in the Claude sidebar). Add-in chat history stays in the browser on that device and is not in Enterprise audit logs. Instructions set in Word apply only in Word.

  setting.code_execution:
    value: Code execution and file creation
    alt: Create and edit files
    applies_to: [all]
    seen_in: vendor
    source: https://support.claude.com (Use skills in Claude; What are artifacts?)
    checked: 12/11/2026
    used_in: [101.module-6]
    note: Skills and artifacts both need it. On Team and Enterprise it sits in Organization settings, admin only. If Skills don't appear, this is the first thing to check.

  path.settings:
    value: [Your name (bottom left), Settings]
    applies_to: [all]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.all, 201.all]

  path.custom_instructions:
    value: [Settings, Your Claude, Instructions]
    alt: [Settings, Instructions for Claude]
    applies_to: [all]
    seen_in: vendor
    source: https://support.claude.com (Claude's personalization features)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: 'The older layout is "Instructions for Claude", still named in older workbooks.'

  path.memory:
    value: [Settings, Your Claude, Your memory, Manage]
    applies_to: [all]
    seen_in: vendor
    source: https://support.claude.com (Chat search and memory)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: Each project keeps its own memory. Admins decide whether memory is on.

  path.incognito:
    value: Ghost icon, top right of a new chat outside a project
    applies_to: [all]
    seen_in: vendor
    source: https://support.claude.com (Chat search and memory)
    checked: 12/11/2026
    used_in: [101.module-5]
    note: Not saved to history or memory. On Enterprise, incognito chats are kept for at least 30 days and appear in data exports.

  path.model_picker:
    value: The model name, next to the send button. Effort sits next to the model name.
    applies_to: [all]
    seen_in: vendor
    source: https://support.claude.com (Model, effort and thinking settings)
    checked: 12/11/2026
    used_in: [101.module-2]

  path.usage:
    value: [Settings, Usage]
    applies_to: [team, enterprise]
    seen_in: vendor
    source: https://support.claude.com (Usage and length limits; Enterprise consumption guide)
    checked: 12/11/2026
    used_in: [101.module-2]
    note: At the limit the reply in progress finishes and further requests stop. "Request more usage" asks for more.

  path.cowork_toggle:
    value: Toggle at the bottom left of the message box
    applies_to: [pro, max, team, enterprise]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-2]

  path.deep_research:
    value: ["+", Research]
    applies_to: [pro, max, team, enterprise]
    seen_in: vendor
    source: https://support.claude.com (Use research on Claude)
    checked: 12/11/2026
    used_in: [101.all, 201.all]
    note: The "+" is in the message box. Research shows in blue when it is on. Older decks and workbooks say "select Research from the tools menu".

  path.research_outputs:
    value: Artifacts
    applies_to: [all]
    seen_in: workbook
    source: null
    checked: null
    used_in: [101.module-4]

  path.projects:
    value: Projects, in the left sidebar
    applies_to: [pro, max, team, enterprise]
    seen_in: vendor
    source: https://support.claude.com (Create and manage projects)
    checked: 12/11/2026
    used_in: [101.module-5]
    note: Add knowledge with the "+" in the project's knowledge panel. Share with "Share project", beside the project name.

  path.skills:
    value: [Plugins (in the sidebar), Your plugins]
    alt: [Settings, Capabilities, Skills]
    applies_to: [all]
    seen_in: vendor
    source: on screen, Claude Team (AIRE), 11/12/2026, with https://support.claude.com/en/articles/12512180-use-skills-in-claude
    checked: 11/12/2026
    used_in: [101.all, 201.all]
    note: A recent deck gives 3 ways to reach a skill. The "+" in the chat bar, "Customize" in the sidebar, or typing "/" in a chat. In the Office add-ins, type / in the Claude sidebar. The sidebar shows Plugins where Customize was; skills also sit under + > Plugins in a chat.

  path.skills_upload:
    value: [Plugins (in the sidebar), Add, Upload plugin]
    applies_to: [all]
    seen_in: vendor
    source: https://support.claude.com/en/articles/12512180-use-skills-in-claude (help page, read 11/12/2026)
    checked: 11/12/2026
    used_in: [101.module-6]
    note: Plugins replaced the Skills tab for uploads (changelog 20/11/2026, Team from 30/11/2026). Older sidebars still show Customize > Skills > + > Create skill > Upload a skill.

  path.plugins:
    value: Plugins, in the sidebar (claude.ai/plugins)
    applies_to: [team, enterprise]
    seen_in: vendor
    source: https://support.claude.com/en/articles/12512180-use-skills-in-claude (help page, read 11/12/2026)
    checked: 11/12/2026
    used_in: [201.day1-module-5]
    note: A plugin bundles several skills and connectors. Owners choose which plugins members can add. Was Customize, in claude.ai, before the single Plugins page (changelog 20/11/2026).

  path.m365_connector:
    value: [+, Plugins, Connectors, Microsoft 365]
    applies_to: [team, enterprise]
    seen_in: vendor
    source: on screen, Claude Team (AIRE), 11/12/2026
    checked: 11/12/2026
    used_in: [101.module-1, 101.module-2]
    note: The "+" is in the message box. Connect once in Customize, Connectors. Needs one-time consent from the Microsoft 365 Global Admin. Reads SharePoint, OneDrive, Outlook and Teams with the user's own permissions; read only by default. A recent deck adds SharePoint shortcuts in OneDrive. Connectors moved under + > Plugins in the chat box.

  connectors.visibility:
    value: Connectors only see what you can already see.
    applies_to: [team, enterprise]
    seen_in: workbook
    source: https://support.claude.com (Connectors, skills and plugins)
    checked: 12/11/2026
    used_in: [101.all, 201.all]

  limit.project_file_size:
    value: 30 MB per file, with no set number of files
    applies_to: [pro, max, team, enterprise]
    seen_in: deck
    source: https://support.claude.com (Upload files to Claude; RAG for projects)
    checked: 12/11/2026
    used_in: [101.module-5, 201.day1-module-4]
    note: An earlier session's "about 200 files or 200 MB" was wrong. As a project grows, Claude switches to searching its files. An uploaded file is a copy; when the original changes, delete and re-upload.

  limit.files_per_chat:
    value: 20 files per chat
    applies_to: [all]
    seen_in: deck
    source: https://support.claude.com (as above)
    checked: null
    used_in: [101.module-5, 201.day1-module-4]

  limit.context_window:
    value: About 200K tokens in a chat
    applies_to: [all]
    seen_in: deck
    source: https://support.claude.com (as above)
    checked: null
    used_in: [101.module-5, 201.day1-module-1, 201.day1-module-4]
    note: The deck marks this CONTESTED and says Enterprise chat windows differ. A vendor explainer adds that as a chat nears the limit, Claude summarises earlier messages to make room.

  limit.skill_description:
    value: under 200 characters
    applies_to: [all]
    seen_in: vendor
    source: https://support.claude.com (What are skills?)
    checked: 12/11/2026
    used_in: [101.module-6, 201.day2-module-1]
    note: Claude picks a skill by its description, so it must say what the skill does and when to use it.

  limit.published_artifact_size:
    value: 16 MB per published page
    applies_to: [all]
    seen_in: deck
    source: null
    checked: null
    used_in: [201.day2-module-2]

  sharing.project_permissions:
    value:
      team: Named members or whole org. Can view / Can edit. No group sharing.
      enterprise: Named members, whole org or groups. Can view / Can edit, plus custom roles. Group sharing is in beta.
    applies_to: [team, enterprise]
    seen_in: deck
    source: https://support.claude.com (project sharing and permissions, cited in a deck)
    checked: 12/11/2026
    used_in: [101.module-5, 201.day1-module-4]
    note: A later deck corrected an earlier session's "Can use" to "Can view / Can edit". Sharing skills depends on an org setting.

  data.training_use:
    value: Anthropic does not use data shared under commercial terms (Team, Enterprise) to train models.
    applies_to: [team, enterprise]
    seen_in: deck
    source: Anthropic Privacy Center (Is my data used for model training?)
    checked: 10/11/2026
    used_in: [101.all, 201.all]

  data.security:
    value:
      storage: Anthropic's US cloud
      certifications: [ISO 27001, ISO 42001, SOC 2 Type II]
      deletion: Deleted chats are gone from Anthropic's systems within 30 days.
    applies_to: [team, enterprise]
    seen_in: workbook
    source: Anthropic Privacy Center (Where are your servers located?; How long do you store my organisation's data?) and Claude Help Centre (What certifications has Anthropic obtained?)
    checked: 10/11/2026
    used_in: [101.intro]
    note: The real risks are work on a personal account, and contracts that require data to stay in Australia. Some organisations keep work under such contracts out of Claude entirely.

  name.connected_apps:
    value: "Connectors"
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "Derived from connectors.visibility and path.m365_connector. Confirm on screen."

  name.agent:
    value: "Cowork"
    available: true
    one: a Cowork scheduled task
    applies_to: [pro, max, team, enterprise]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all]
    note: "Claude has no separate personal agent; Cowork (name.hand_off) is the nearest. Derived; confirm."

  name.scheduled_run:
    value: a Cowork scheduled task
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all]
    note: "How the daily brief runs on its own. Confirm on screen that Cowork offers scheduling on the client's plan."

terms:
  chat:
    name: Chat
    tldr: One conversation with Claude. Everything you type, paste or attach stays in play until you start a new one.
    where_to_find_it: New chat, top left.
    checked: 12/11/2026
    source: https://support.claude.com/en/articles/11647753-understanding-usage-and-length-limits
---

# Claude: platform facts

Everything in the Claude 101 and 201 that changes when Anthropic ships an update lives in the front matter above. The course files (`101.md`, `201.md`) refer to a fact by its key, such as `{{facts.path.skills}}`, so a change is made once here.

**How a fact changes**

1. The weekly check reads the release notes (see `../README.md`) and flags a fact whose feature is mentioned.
2. Someone confirms on the real screen.
3. They update `value`, set `checked` to the date and `source` to the release note or help page, and add a line to the change log below.
4. Every section in `used_in` gets a look, in case the wording around the fact needs to change too.

**Checked so far.** Most facts now carry `checked: 12/11/2026`. That date comes from a vendor explainer, which checked each feature against Anthropic's help pages, not on screen. The security facts carry a workbook's 10/11/2026 check. 9 of 36 facts are still `null` and need a first check: `path.settings`, `path.cowork_toggle`, `path.research_outputs`, `limit.files_per_chat`, `limit.context_window`, `limit.published_artifact_size`, and the template keys `name.connected_apps`, `name.agent` and `name.scheduled_run`. An on-screen pass is still worth doing before the files are relied on.

## Watch list

New features from the release notes that are not in the course yet. Each one is a candidate for a future section, not a fact to teach.

| Date | Feature | Plans | Note |
|---|---|---|---|
| 12/11/2026 | Claude Meetings (beta): Claude joins a Google Meet call, takes notes and builds artifacts | Team, Enterprise | Candidate for the 201 |
| 06/11/2026 | Project tags for tracking spend by cost code (beta) | Enterprise | Admin feature |
| 05/11/2026 | Security centre, inference hooks, central management | Enterprise | Admin feature |
| 21/10/2026 | Claude Duet research preview: a proactive agent app | Pro, Max | Watch |

## Change log

| Date | Fact | Change | Source |
|---|---|---|---|
| 15/11/2026 | all | File created from a 101 deck (04/11/2026), a Claude 201 deck (23 and 24/09/2026) and a later session deck | Decks in Drive |
| 15/11/2026 | name.long_research, path.deep_research | "Deep research" and "Tools, Deep research" became "Research", from the "+" in the message box | Workbooks; vendor explainer |
| 15/11/2026 | name.models | Added Haiku, with a role for each model | Workbook |
| 15/11/2026 | path.custom_instructions, path.m365_connector | Filled in from TO CONFIRM | Vendor explainer |
| 15/11/2026 | limit.project_file_size | Added "no set number of files" | Session deck |
| 15/11/2026 | new keys | name.effort_levels, name.in_apps, setting.code_execution, path.memory, path.incognito, path.model_picker, path.usage, path.projects, path.plugins, connectors.visibility, limit.skill_description, data.security | Vendor explainer; workbook |
| 15/11/2026 | most facts | `checked` set from the vendor explainer (12/11/2026) and a workbook (10/11/2026) | Workbooks on getaiready.now |
| 18/11/2026 | name.platform, path.custom_instructions, name.in_apps | Added name.platform. Renamed path.custom_instructions_field and name.office_addins to the shared template keys | Shared 101 and 201 templates |
| 18/11/2026 | name.connected_apps, name.agent | Added for the shared 101 and 201 templates, derived from facts already here; not yet checked | This file |
| 19/11/2026 | name.reusable_instructions, name.saved_workspace, name.agent, name.hand_off, name.scheduled_run, path.settings, limit.context_window, used_in on the 18 template keys | Template fixes: singular forms (`one`); `available` on hand-off and agent; added name.scheduled_run; path.settings as a menu path; context window reworded to open a sentence (CONTESTED note kept); used_in set to the whole course. New values unchecked | Shared template review |
| 11/12/2026 | path.skills_upload | Confirmed on screen by a trainer (value) | https://support.claude.com/en/articles/12512180-use-skills-in-claude (help page, read 11/12/2026) |
| 11/12/2026 | path.plugins | Confirmed on screen by a trainer (value) | https://support.claude.com/en/articles/12512180-use-skills-in-claude (help page, read 11/12/2026) |
| 11/12/2026 | path.skills | Confirmed on screen by a trainer (value) | on screen, Claude Team (AIRE), 11/12/2026, with https://support.claude.com/en/articles/12512180-use-skills-in-claude |
| 11/12/2026 | path.m365_connector | Confirmed on screen by a trainer (value) | on screen, Claude Team (AIRE), 11/12/2026 |
| 11/12/2026 | name.models | Confirmed on screen by a trainer (value) | on screen, Claude Team (AIRE), 11/12/2026 |
