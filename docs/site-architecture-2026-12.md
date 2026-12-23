# System 488 site: architecture and structure

Discussion notes, 13–14 December 2026. Items marked **(decided)** are Eric's decisions. Items marked **(proposed)** came out of the discussion and have not been accepted. Competition and hardware background is in [hardware-options-2026-12.md](hardware-options-2026-12.md) and is not repeated here.

## Summary

- The site is called System 488 **(decided 23 December 2026; it was System 85 before)**. It lives at system85.org until the new domain is set up. System 488 is the name of the standard, the tag people put on their work, and the term an AI agent searches for.
- The site does four jobs: promote the vision, define the standard, index parts and builds that follow it, and teach people (and their AI agents) how to make and share new ones.
- The main unit of content is the **build**: a competition robot packaged with its code, parts, bill of materials and the prompts used to design it.
- Design intent and prompts matter more than STL files, because AI can regenerate a part from a good description.
- Agents are a first-class audience. A user says "build me a System 488 robot", the agent finds the site by web search, and the site hands it the rules, skills and existing builds.
- The starting point is the existing parts catalog at 3d.busboom.org, moved to the new domain and extended.

## 1. Purpose and message

**The vision (decided):** make competitive robotics cheap, free and open. Every student has their own robot, for about $80 to $120, built from bought electronics and printed parts, and legal at competitions that allow open hardware.

**The AI message (decided):** AI is a superpower. A student can start from motors, transistors and a spool of filament and build more than a kit allows. The site encourages people to design parts with AI, manage builds with AI, and publish the prompts.

**What "System 488" means (decided):** you followed a set of guidelines, so your part connects to everyone else's. The name refers to the LEGO-compatible grid: 4.8 mm holes, 8 mm spacing.

## 2. Audiences

| Audience | What they need from the site |
|---|---|
| Students and hobbyists | A build to copy, and how to design their own parts |
| Teachers and coaches | A robot per student at known cost, print time and competition legality |
| Engineers and contributors | The rules, and how to get their work listed |
| Competition organizers | The case for open hardware, and builds that meet their rules |
| Funders | The vision and who is behind it |
| AI agents | The rules, skills and index in plain, fetchable text |

## 3. Site map

Homepage message **(proposed)**: "Build a competition robot from motors, a board and a spool of filament. Design the parts with AI. About $120."

Homepage sections, in order **(proposed)**:

1. Hero: a student-built robot, the message, and two actions: start a build, and tell your AI about System 488.
2. Three builds, each with photo, cost and the competitions it is legal for.
3. What System 488 is: one picture of the grid and one sentence.
4. How it works with AI: the request, the part that came back, the print.
5. Join: tag your repository `system488` and it appears here.
6. Who is behind it: the League, a nonprofit, with a donate link.

Subpages:

| Page | Contents | Status |
|---|---|---|
| Why | The vision and the community being organized | decided as a component |
| Standard | What System 488 means, the rules, how to participate | decided as a component |
| Parts | Index of all known System 488 parts, ours and other people's | decided as a component |
| Builds | Complete competition robots | decided as the main unit |
| Design notes | What parts are worth building and how problems were solved, linked from builds | decided as a component |
| Make | How to build new things with AI; the published skills; the package format | decided as a component |
| Share | The tag, the manifest, how listing works | decided as a component |
| Competitions | Which events allow what, and which builds are legal where | proposed |
| Teach | Running a class on System 488 | proposed |
| For agents | Machine-readable entry point (section 6) | proposed |

## 4. Content model

**Build (decided).** A robot made to compete. A build package holds:

- source code;
- 3D parts, or references to them if they are published elsewhere;
- a bill of materials: what to buy and what to print;
- the prompts and a text description of the design constraints.

An agent pointed at a build directory should be able to regenerate any missing 3D model from the description.

**Part (decided).** A printable piece that follows the guidelines. Each part carries its design description and prompts along with its files.

**Design note (decided).** A problem and how someone solved it. Builds are the main place these are discussed.

**Skill (decided).** Published instructions an AI agent follows to design a System 488 part or manage a build. Part of each skill is that the package states its design constraints.

**Package files (proposed).** Two files per repository so the indexer has something to read:

- a manifest: part or build, standard version, interfaces (which holes, which connectors), bought parts, print list, target competitions, licence;
- a design file: intent, constraints and prompts.

**What is worth sharing, in order (proposed):**

1. measurements and models of bought components, which AI cannot regenerate;
2. design intent and prompts;
3. whether the part has been printed and proven to fit;
4. the STL files.

## 5. Discovery and indexing

- **The tag (decided).** A GitHub project declares itself System 488. The site scrapes for the tag and links to the project.
- **Link, don't copy (proposed).** The index points at tagged repositories and does not host their files.
- **Review before listing (proposed).** The audience includes children, so a person approves each scraped entry.
- **Other hosts (proposed).** Publish League parts on Printables and MakerWorld as well, with the site as the index.

## 6. Agent-facing layer

**Discovery path (decided).** The agent learns about System 488 from web search, not from training. It lands on the site, reads the linked AI instructions and design guidelines, and uses existing builds and parts that relate to the user's idea.

**What that requires (proposed):**

- `llms.txt` at the site root pointing to the rules, skills and index;
- every page available as plain markdown;
- a JSON index of parts and builds;
- skills as downloadable files;
- rules and dimensions in page text, not only inside the JavaScript 3D viewer;
- `robots.txt` and any CDN settings that allow AI fetchers;
- the page that ranks for "System 488" states what it is in its first lines.

## 7. Starting point: 3d.busboom.org

The existing catalog is live and already close to the Parts section.

- Hugo site built from `League-Robotics/cad-cam-models` (`website/`).
- One front-matter file per part: title, summary, group, status, model pieces, downloads, facts, hardware, source.
- Each part page has a turntable, a full 3D viewer and STL downloads.
- "Draft design" labels mark parts that are not proven.
- STL files are released under CC0. The footer carries the LEGO trademark notice.

To become the System 488 site it needs **(proposed)**:

- the new domain and a homepage about the vision in place of the current personal-garage framing;
- front-matter fields for interfaces, design description and prompts, and proven status;
- the Builds, Standard, Make, Share and Design notes sections;
- the indexer for tagged repositories;
- the agent layer in section 6.

## 8. Visual design

- The live jointheleague.org site is the League's design system **(decided)**. It was recorded on 13 December 2026 as the "League Web Design System" artifact in claude.ai.
- Whether system85.org uses that look as is, or its own colours and type with the League credited as steward, is open. Eric had no preference when asked.

## 9. Suggested build order (proposed)

1. Move the catalog to system85.org with the new homepage.
2. Publish the Standard page with the rules.
3. Publish one complete build a stranger can reproduce. The Cutebot Pro with its cage and gripper is the closest to done.
4. Add the package format and the skills.
5. Add the agent layer.
6. Add the indexer and the Share page.

## Open questions

- Does system85.org use the League's look or its own?
- What is the relationship between System 488 and "League of Robot Wranglers": is the second a League program, a rename of the Robotics track, or not used?
- Manifest format and field names.
- Which licence the standard itself is published under (the STL files are CC0).
- Who reviews scraped entries, and how often.
- Whether the standard includes a gauge print for checking printer tolerance, and a bolted connection class alongside pins.
- Which competitions the first builds target. See the landscape section of the hardware options document.
- system85.com is held by a domain reseller; decide whether it is worth buying.

## References

- Existing catalog: https://3d.busboom.org
- Catalog source: https://github.com/League-Robotics/cad-cam-models (`website/README.md`)
- Competitive Robotics curriculum: https://curriculum.jointheleague.org/Microbit-Competitive-Robotics/
- League website: https://jointheleague.org
- League Web Design System: https://claude.ai/artifact/WD5mg6EEob1HSHUrAX5xxf
