# Weekly update check

How the platform facts stay current. Vendors change feature names, menus and limits often. Every change that touches the course becomes a one-line edit in a `facts.md` file, and every deck built afterwards picks it up.

## The loop

Runs every Monday at 09:00 Sydney time, as the **Weekly update check** workflow (`.github/workflows/update-check.yml`). Run it by hand from the Actions tab, or locally with `python sources/update_check.py --days 7`.

1. **Fetch.** `sources/update_check.py` reads the Claude, Copilot and Gemini sources below and keeps the entries from the last 7 days.
2. **Match** each entry against the course, not against keywords: it flags an entry only when it names a feature or menu item in that platform's `facts.md`, and lists the facts and the sections that use them. App names (Outlook, Excel, Gmail and the rest) are ignored, as every entry names one.
3. **Propose, never edit.** When anything is flagged, it writes `updates/<yyyy-mm-dd>.md` and the workflow opens a pull request with it. Expect about 8 flagged entries a week, most of them a quick "no change". **ChatGPT** refuses scripts: read its release notes in a browser and add any change to the same pull request.
4. **Confirm on screen.** For each flagged fact, a trainer opens the real app, confirms the new name or path, and recaptures that fact's screenshot (see `screenshots.md`).
5. **Approve.** In the same pull request, update `facts.md`, including `checked` and `source`, and add a change-log line. The Checks workflow confirms every layer still resolves. The training lead merges. The builder lists every slide that uses the changed fact, so trainers know what moved.

## Every deck, every build

Each deck is also checked on its own, so nothing goes out of date between Mondays.

- **When it is built.** `build_deck.py` ends by checking the facts that deck uses: release notes since each fact was last confirmed (up to 90 days back), facts never confirmed, and facts not confirmed for 90 days. It prints a "check before delivery" list. Run it by hand with `python sources/update_check.py --deck path/to/deck.json`.
- **When it is committed.** The Checks workflow runs the same check on every `deck.json` in the repository, on every push and pull request, and shows each item as a warning.
- Warnings never stop a build. A trainer confirms each one on screen, then updates the fact (and its `checked` date) in a pull request, which clears it for every deck.

## What to expect

A trial run over 4 weeks (15/10/2026 to 15/11/2026) found about 60 release items across the 4 platforms. 5 touched something a current deck teaches:

| Platform | Release note | Effect on the course |
|---|---|---|
| Copilot | 27/10/2026: Copilot Settings in classic Outlook for Windows | The custom instructions path may now differ by Outlook version |
| Copilot | 27/10/2026: Copilot Notebooks redesign | Delivered decks used 3 different names for one feature. Settled in `copilot/facts.md` |
| ChatGPT | 10/11/2026: Advanced and Standard voice retire on 11/12/2026 | Platform tour wording |
| Gemini | 09/11/2026: skills in Google Workspace | Skills taught beside Gems |
| Gemini | 23/10/2026: Gemini Notebook in the Gemini app | Product name and the in-chat route |

That is about 15 minutes of review a week.

**Lessons from the trial.**
- The Gemini app page misses most Gemini changes. The Workspace Updates feed carries them. Read both.
- ChatGPT's help centre refuses scripts. Read it in a browser.
- Release notes say what changed, not what the screen shows. Menu renames are rarely reported, so step 5 is not optional.
- What a participant sees depends on plan, region and tenant. Facts carry `applies_to`, and the client file records the client's plan.

## Sources

None of the 4 main release-notes pages has a feed or an email subscription, so they are fetched and compared.

| Platform | Source | Type | Notes |
|---|---|---|---|
| Claude | [Claude release notes](https://support.claude.com/en/articles/12138966-release-notes) | Web page | Main source, about weekly. A plain-text copy exists at the same URL plus `.md`. |
| Claude | [Claude for Chrome release notes](https://support.claude.com/en/articles/12306336-claude-for-chrome-release-notes) | Web page | Only if a course covers the browser extension. |
| Claude | [Claude Code releases](https://github.com/anthropics/claude-code/releases.atom) | Atom feed | Only if a 201 covers Claude Code. |
| ChatGPT | [ChatGPT release notes](https://help.openai.com/en/articles/6825453-chatgpt-release-notes) | Web page | Close to daily. Read in a browser. |
| ChatGPT | [ChatGPT Enterprise and Edu release notes](https://help.openai.com/en/articles/10128477-chatgpt-enterprise-and-edu-release-notes) | Web page | Admin and workspace changes for corporate clients. |
| ChatGPT | [ChatGPT Business release notes](https://help.openai.com/en/articles/11391654-chatgpt-business-release-notes) | Web page | Business plans. |
| ChatGPT | [OpenAI news](https://openai.com/news/rss.xml) | RSS | Broad. Early signal only. |
| Copilot | [Microsoft 365 Copilot release notes](https://learn.microsoft.com/en-us/microsoft-365-copilot/release-notes) | Web page | Weekly to fortnightly. Grouped by app and device, with a Roadmap ID. Very large page. |
| Copilot | [Microsoft 365 Roadmap](https://www.microsoft.com/releasecommunications/api/v2/m365/rss) | RSS | Upcoming and rolling-out features. |
| Copilot | [Message Center](https://learn.microsoft.com/en-us/microsoft-365/admin/manage/message-center) | Email digest | Needs an admin or Message Center reader role in a Microsoft 365 tenant. Optional. |
| Gemini | [Gemini app release notes](https://gemini.google/release-notes/) | Web page | Every 2 to 4 weeks. The Gemini app only. |
| Gemini | [Google Workspace Updates](https://workspaceupdates.googleblog.com/feeds/posts/default) | Atom feed | Gemini inside Gmail, Docs, Drive and the other Workspace apps. |
| Gemini | [Google blog: Gemini](https://blog.google/products/gemini/rss/) | RSS | Announcements. Early signal only. |

Vendor pages only. Third-party aggregators are not used.
