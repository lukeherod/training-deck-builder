---
platform: chatgpt
name: ChatGPT
updated: 19/11/2026

# Every fact the ChatGPT 101 and 201 rely on that OpenAI can change.
# value       what the course says
# applies_to  plans where it is true (free, go, plus, pro, business, enterprise, edu, all)
# seen_in: deck, workbook or vendor. The client trail is kept outside this pack.
# source      the OpenAI page that confirms it (null = not yet confirmed)
# checked     dd/mm/yyyy it was last confirmed, on screen or against the vendor help page (null = never)
# used_in     sections that use it, so a change lists what to review
#
# Help pages and release notes were read on 16/11/2026 in the browser (OpenAI refuses scripts).

facts:
  name.platform:
    value: ChatGPT
    applies_to: [all]
    seen_in: product
    source: https://chatgpt.com
    checked: 18/11/2026
    used_in: [101.all, 201.all]

  name.saved_workspace:
    value: Projects
    one: a project
    applies_to: [all]
    seen_in: deck
    source: https://help.openai.com/en/articles/10169521-projects-in-chatgpt
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Related chats, files and instructions together. Project instructions apply only inside the project and override global custom instructions. Projects can be shared, subject to plan and workspace settings.

  path.new_project:
    value: New project, in the sidebar
    applies_to: [all]
    seen_in: deck
    source: https://help.openai.com/en/articles/10169521-projects-in-chatgpt
    checked: 16/11/2026
    used_in: [101.module-5]
    note: Then a name, an icon and a colour.

  path.project_instructions:
    value: ["Project menu (3 dots)", Project settings]
    applies_to: [all]
    seen_in: deck
    source: https://help.openai.com/en/articles/10169521-projects-in-chatgpt
    checked: 16/11/2026
    used_in: [101.module-5]

  path.move_to_project:
    value: Drag the chat onto the project, or the chat's menu, Move to project
    applies_to: [all]
    seen_in: deck
    source: https://help.openai.com/en/articles/10169521-projects-in-chatgpt
    checked: 16/11/2026
    used_in: [101.module-5]
    note: The moved chat inherits the project's instructions and files. Chats made with a GPT can't be moved.

  name.shared_space:
    value: Space
    applies_to: [pro, business, enterprise]
    seen_in: deck
    source: https://help.openai.com/en/articles/6825453-chatgpt-release-notes (29/09/2026)
    checked: 16/11/2026
    used_in: [101.module-2, 201.module-4]
    note: A shared home for Pages, files and team work. Replaces Library for accounts with access; existing Projects stay separate. Enterprise sharing is an opt-in preview. One deck calls it "a new feature but with a promising future".

  name.things_it_makes:
    value: [Pages, Slides, Sites]
    applies_to: [pro, business, enterprise]
    seen_in: deck
    source: https://help.openai.com/en/articles/6825453-chatgpt-release-notes (29/09 and 16/10/2026)
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Pages are edited together in Space. Slides (16/10) are made in Work and kept in Space, exportable to PowerPoint, PDF or Google Slides. Sites are interactive pages that Work can build and publish (one deck's dashboard exercise).

  name.long_research:
    value: Deep research
    applies_to: [all]
    seen_in: deck
    source: https://help.openai.com/en/articles/10500283-deep-research
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Proposes a research plan you can edit before it starts. Uses the web, uploaded files and connected apps (read only). Reports open full screen with sources and download as Markdown, Word or PDF. Usage varies by plan.

  path.deep_research:
    value: ["+", Deep research]
    alt: [Type /Deepresearch, or Deep research in the sidebar]
    applies_to: [all]
    seen_in: deck
    source: https://help.openai.com/en/articles/10500283-deep-research
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: The "+" is the tools menu in the prompt window. Sites, Manage sites limits or prioritises specific websites.

  name.reusable_instructions:
    value: Skills
    one: a skill
    applies_to: [plus, pro, business, enterprise, edu]
    seen_in: deck
    source: https://help.openai.com/en/articles/20001066-skills-in-chatgpt
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Instructions in Markdown (SKILL.md), created by you, shareable with your team. Eligible accounts include skill-creator by default. A plugin can include skills, apps or both. Enterprise and Edu admins control who can create, upload, share or install skills (Permissions & roles). Plans listed here are to confirm.

  path.skills:
    value: [Sidebar, Plugins, Skills tab]
    applies_to: [plus, pro, business, enterprise, edu]
    seen_in: deck
    source: https://help.openai.com/en/articles/20001066-skills-in-chatgpt
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Use a skill automatically when relevant, or type "@" and the skill name. Create from Skills, Create (with chat, with the editor, or upload a file).

  name.hand_off:
    value: Work
    available: true
    applies_to: [plus, pro, business, enterprise, edu]
    seen_in: deck
    source: https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Longer, multi-step tasks and finished deliverables (documents, spreadsheets, presentations, Sites). Runs in the cloud or on your computer. Uses more of your usage. Replaces the older "agent mode".

  path.work:
    value: Select Work at the top of ChatGPT
    applies_to: [plus, pro, business, enterprise, edu]
    seen_in: deck
    source: https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex
    checked: 16/11/2026
    used_in: [101.module-6]
    note: A toggle at the top of the page in the desktop app.

  name.models:
    value: GPT-6 Sol on paid plans and GPT-6 Luna on Free and Go
    by_plan:
      paid: GPT-6 Sol (Plus, Pro, Business, Enterprise)
      free: GPT-6 Luna (Free, Go)
      pro_reasoning: GPT-6 Astra
      work: GPT-6.2 Astra and GPT-6.2 Sol
    applies_to: [all]
    seen_in: release-notes
    source: https://help.openai.com/en/articles/12003714-chatgpt-business-models-limits-2 (help page, read 11/12/2026)
    checked: 11/12/2026
    used_in: [101.all, 201.all]
    note: 'Not in the source deck. Reasoning runs from Instant to Extra High. Intelligent UI (visuals and small tools inside answers) arrived with GPT-6 on 07/10/2026. Work and Codex offer GPT-6.2 Astra and Sol as they roll out (help page). The Chat model is not confirmed: the 23/11/2026 release note puts GPT-6.2 in the chat tab for Business, but the help page says regular Chat keeps its existing choices. Check on a Business screen.'

  path.settings:
    value: [Your name (bottom left), Settings]
    applies_to: [all]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.all, 201.all]

  path.custom_instructions:
    value: [Settings, Personalization, Custom instructions]
    alt: [Settings, Customize ChatGPT]   # iOS and Android
    applies_to: [all]
    seen_in: deck
    source: https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Enable customization must be on. Changes apply straight away across all chats.

  limit.custom_instructions:
    value:
      free_go: 1,500 characters
      paid: 5,000 characters
    applies_to: [all]
    seen_in: null
    source: https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions
    checked: 16/11/2026
    used_in: [101.module-1]

  name.voice:
    value: GPT-Live
    applies_to: [all]
    seen_in: deck
    source: https://help.openai.com/en/articles/6825453-chatgpt-release-notes (10/11/2026)
    checked: 16/11/2026
    used_in: [101.module-2]
    note: Advanced and Standard voice retire on 11/12/2026. Choose a voice in Settings, Voice. One deck's tour said "Voice dictation and voice mode"; update before 11/12/2026.

  name.images:
    value: ChatGPT Images 2.6
    applies_to: [all]
    seen_in: deck
    source: https://help.openai.com/en/articles/6825453-chatgpt-release-notes (04/11/2026)
    checked: 16/11/2026
    used_in: [101.module-2]
    note: One deck asks "Can ChatGPT create images?" (screenshots only). 04/11 added GIF creation and saved reference images (use as @name).

  name.connected_apps:
    value: Apps (and plugins)
    applies_to: [all]
    seen_in: deck
    source: https://help.openai.com/en/articles/10169521-projects-in-chatgpt
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: Choose an app from the tools menu (+) or name it. Projects can add Google Drive and Slack links as sources. App connections don't override the provider's permissions.

  data.training_use:
    value: OpenAI does not use ChatGPT Business, Enterprise or Edu data to train its models by default.
    applies_to: [business, enterprise, edu]
    seen_in: deck
    source: https://openai.com/business-data/
    checked: 16/11/2026
    used_in: [101.all, 201.all]
    note: One deck's slide 8 says "Business and Enterprise modes are secure". On Free, Plus and Pro, chats may be used to improve models unless training is turned off in Data Controls.

  connectors.visibility:
    value: "Apps only see what your own account can already see."
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "From the name.connected_apps note: app connections don't override the provider's permissions."

  name.agent:
    value: "Work"
    available: true
    one: a Work task
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all]
    note: "ChatGPT's agent is Work (name.hand_off), which replaced agent mode."

  name.scheduled_run:
    value: a scheduled task
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all]
    note: "To confirm: whether ChatGPT scheduled tasks are on the client's plan and can run Work. Until then, the daily brief runs by hand."

  name.in_apps:
    value: "No ChatGPT inside Word or Outlook on most business plans; use the desktop app beside them"
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "Unconfirmed. Check OpenAI's pages for Office add-ins before relying on it."

  path.memory:
    value: ["Settings", "Personalization", "Memory"]
    applies_to: [all]
    seen_in: shared-template
    source: null
    checked: null
    used_in: [101.all, 201.all]
    note: "Sits beside custom instructions (path.custom_instructions). Confirm on screen."

---

# ChatGPT: platform facts

Everything in the ChatGPT 101 and 201 that changes when OpenAI ships an update lives in the front matter above. The process is the same as `../claude/facts.md`.

**Checked so far.** 20 of 26 facts carry a checked date, from OpenAI's help pages and release notes read in the browser on 16/11/2026. The 6 without one were added for the shared templates on 18/11 and 19/11/2026: `path.settings`, `connectors.visibility`, `name.agent`, `name.scheduled_run`, `name.in_apps` and `path.memory`. None has been checked on screen; that needs AIRE's own ChatGPT Business account (decided 18/11/2026: no new account; the trainer confirms on screen during session setup, see `../../docs/decisions.md`, 1). The source deck shows its menus as screenshots, which were not read.

**OpenAI renames often.** In 2026 alone: agent mode became Work, Library became Space for some accounts, voice moves to GPT-Live on 11/12/2026, and the default model changed on 07/10/2026. ChatGPT is the platform where the weekly check matters most.

## Watch list

| Date | Feature | Plans | Note |
|---|---|---|---|
| 13/11/2026 | ChatGPT Wallet: an agent pays for purchases | Pro, US only | Not for business courses |
| 10/11/2026 | Business Hub: claim your business, publish a business agent | US businesses | Watch |
| 30/10/2026 | Account switching on mobile | All | Useful for people with work and personal accounts |
| 28/10/2026 | Texting your dot | Pro, US | Watch |
| 20/10/2026 | Locked chats | Free, Go, Plus, Pro | Not on Business |
| 16/10/2026 | ChatGPT Slides in Space | Pro, Business, Enterprise | Candidate for Module 6 |
| 06/10/2026 | Audio uploads (transcripts and summaries) | Paid | Candidate for the tour |
| 29/09/2026 | Dots: always-on agents with their own cloud computer | Pro, Business Premium; Enterprise beta | Candidate for the 201 |
| 29/09/2026 | Meetings plugin (notes saved to Space) | Pro, Business, macOS desktop | Candidate for the 201 |

## Change log

| Date | Fact | Change | Source |
|---|---|---|---|
| 16/11/2026 | all | File created from a ChatGPT 101 deck (26/10/2026), OpenAI help pages and the release notes to 13/11/2026 | Deck in Drive; help.openai.com |
| 18/11/2026 | name.platform | Added, for the shared 101 and 201 templates | Shared templates |
| 18/11/2026 | connectors.visibility, name.agent, name.in_apps, path.memory | Added for the shared 101 and 201 templates, derived from facts already here; not yet checked | This file |
| 19/11/2026 | name.models, name.reusable_instructions, name.saved_workspace, name.agent, name.hand_off, name.scheduled_run, path.settings, used_in on the 18 template keys | Template fixes: name.models is one sentence, with the plans under `by_plan`, so the template builds; singular forms (`one`); `available` on hand-off and agent; added name.scheduled_run (to confirm); path.settings as a menu path; used_in set to the whole course. New values unchecked | Shared template review |
| 11/12/2026 | name.models | Confirmed on screen by a trainer (by_plan) | https://help.openai.com/en/articles/12003714-chatgpt-business-models-limits-2 (help page, read 11/12/2026) |
