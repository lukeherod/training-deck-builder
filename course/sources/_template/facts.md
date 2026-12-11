---
platform: <platform-id>          # claude, chatgpt, copilot or gemini: lower case, no spaces
name: <Platform name>            # as the vendor writes it
updated: <dd/mm/yyyy>

# Every fact the 101 and 201 rely on that the vendor can change.
# A fact is anything a release can rename, move, limit or put behind a plan.
#
# value       what the course says (text, or a list)
# applies_to  plans where it is true: [all] or the vendor's plan names, e.g. [business, enterprise]
# seen_in     where the term was first seen: deck, workbook or vendor (never a client name)
# source      the vendor page that confirms it (null = not yet confirmed)
# checked     dd/mm/yyyy it was last confirmed, on screen or on the vendor help page (null = never)
# used_in     sections that use it, as <level>.<section id>, so a change lists what to review
# note        optional: anything a trainer must know (admin switches, plan quirks, old names)
#
# Key names: name.* for feature names, path.* for menu paths (write them as a
# list, the builder joins them with " > "), limit.* for numbers, setting.* for
# switches, data.* for privacy and security. Keep the same key across platforms
# where the idea is the same, so shared units read every platform's word.

facts:
  name.saved_workspace:          # Claude: Projects. ChatGPT: Projects. Copilot: Notebooks. Gemini: Gems or NotebookLM
    value: <name>
    applies_to: [all]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-5]

  name.reusable_instructions:    # Claude: Skills. ChatGPT: custom GPTs. Copilot: agents. Gemini: Gems
    value: <name>
    applies_to: [all]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-6]

  name.long_research:            # the deep research feature, as named on screen
    value: <name>
    applies_to: [all]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-4]

  name.models:
    value: [<model>, <model>]
    applies_to: [all]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-2]
    roles:
      <model>: <one line on when to use it>

  path.settings:
    value: [<first click>, <second click>]
    applies_to: [all]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-1]

  path.custom_instructions:
    value: [<first click>, <second click>, <field name>]
    applies_to: [all]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-1]

  path.memory:
    value: [<first click>, <second click>]
    applies_to: [all]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-1]

  limit.files_per_chat:
    value: <number and unit>
    applies_to: [all]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.module-5]

  data.training_use:
    value: <one sentence on whether business chats train the model>
    applies_to: [<business plans>]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.intro]

  data.security:
    value:
      storage: <where data is stored>
      certifications: [<certification>, <certification>]
      deletion: <one sentence on deletion>
    applies_to: [<business plans>]
    seen_in: deck
    source: null
    checked: null
    used_in: [101.intro]

terms:                           # the plain-English glossary the workbook explainer uses
  <term-id>:
    name: <Term as on screen>
    tldr: <one or two sentences, no jargon>
    where_to_find_it: <where it is on screen>
    checked: null
    source: null
---

# <Platform name>: platform facts

Everything in the <Platform name> 101 and 201 that changes when the vendor ships an update lives in the front matter above. The course files (`101.md`, `201.md`) refer to a fact by its key, such as `{{facts.path.settings}}`, so a change is made once here.

**How a fact changes**

1. The weekly check reads the release notes (see `../README.md`) and flags a fact whose feature is mentioned.
2. Someone confirms on the real screen.
3. They update `value`, set `checked` to the date and `source` to the release note or help page, and add a line to the change log below.
4. Every section in `used_in` gets a look, in case the wording around the fact needs to change too.

**Checked so far.** <n> of <n> facts checked, against <help pages or the screen>, on <dd/mm/yyyy>. Still `null`: <keys>.

## Watch list

New features from the release notes that are not in the course yet. Each one is a candidate for a future section, not a fact to teach.

| Date | Feature | Plans | Note |
|---|---|---|---|
| dd/mm/yyyy | <feature> | <plans> | <candidate for the 201, admin feature, or watch> |

## Change log

| Date | Fact | Change | Source |
|---|---|---|---|
| dd/mm/yyyy | all | File created from <decks and workbooks> | <where they are> |
