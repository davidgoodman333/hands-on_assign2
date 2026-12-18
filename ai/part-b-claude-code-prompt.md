# Claude Code task: Part B (threat model) for Assignment 2, SwissArena GG

You are working in the Git repository `hands-on_assign2` (Windows, current folder = repository root). This file is the task. It was prepared in a claude.ai chat by Bozhidar Chobanov (Member B) together with Claude, after reading the Moodle brief, the team briefing, the whole Part A, and the course material. Bozhidar runs this session and is accountable for the result. Work carefully, verify against the files, and do not invent facts.

## 0. Hard rules (read first, follow all the way through)

1. **Read-only:** everything under `part-a-architecture/`, the PDFs in `ai/`, `.gitignore`, `.idea/`, and this prompt file (`ai/part-b-claude-code-prompt.md`). Never run Part A's generator or its `export_png` main function, because they write into `part-a-architecture/`.
2. **You may write only:** new files under `part-b-threat-model/`, and in the root `README.md` only the one table row for Part 2 (section 9, step 9.4).
3. **No git writes:** no `git add`, `commit`, `stash`, `checkout`, `reset`, `pull`, `push`, branch or tag. Read-only git commands (`status`, `log`, `diff`, `show`) are fine.
4. **No new packages.** Python standard library only (Part A uses none either). On Windows use `python` or `py -3`, whichever works; Python is 3.10 or newer.
5. **Part A wins on facts.** Section 3 of this prompt is a prepared draft. Before you write anything, check every claim about the architecture against `part-a-architecture/README.md` and the diagram PNGs. If the draft says something Part A does not say, fix the text so it matches Part A, and list each correction in the final report.
6. **No invented facts.** Prices, product features, laws and fines must come from Part A's sources or from an official source you open and cite (AWS docs, Riot developer portal, owasp.org, NIST, fedlex.admin.ch, eur-lex.europa.eu). If you cannot verify a claim, describe the mechanism without the product name or number. Every money figure for SwissArena must either use a number from the scenario or Part A (50,000 EUR prize money, the 2,000 CHF pilot case, the 1,000 CHF tax threshold, "a few francs" per ID check, Shield Advanced USD 3,000 per month), or be marked as our estimate with a one-line reason.
7. **Honest method claims.** Do not claim the team played the Elevation of Privilege game or produced a workshop threat list; nothing of that is in the repository. What is true: we used the course's EoP card deck as the question catalogue in step 4, and you will really go through it (section 5.4). Do not claim anything was tested or measured.
8. **Name the mechanism** in every mitigation (course rule from the Zero Trust lab): "use Zero Trust" or "add monitoring" is not a mitigation; "the finance officer signs the payout ID with their security key and the payout service checks the signature" is.
9. **No new component IDs.** Every threat and mitigation points to the existing IDs P1–P5, S1, C1–C13, D1–D4, X1–X7 (Part A `generator/catalog.py`). If a mitigation needs something new, describe it as part of an existing ID and list it under "Requested changes to Part A" (section 4.14).
10. If something blocks you (a missing file, Chrome not found for the PNG export, internet down), do the rest, then stop and report what is missing. Do not work around a rule.

## 1. Read these inputs first

1. `part-a-architecture/README.md`, completely. Especially: scope (section 1), assumptions (2), trust zones (3), ADR-1 to ADR-5 (4), the role table under diagram 4, the component list (6), the eight answers (7), the limits (8), and the two "For Member B" lists in section 11.
2. All PNGs in `part-a-architecture/images/` (look at them). Diagram 3 (result to payout, 14 steps) and 3b (ID and age check, 11 steps) are the data-flow views.
3. `part-a-architecture/generator/catalog.py` (the single source of IDs), `drawio.py`, `c4.py`, `views/components.py`, `export_png.py`.
4. `ai/Assignment Overview.pdf` (the Moodle brief), `ai/assignment02_scenario_e-sports (1).pdf` (the scenario), `ai/Team briefing Assignment 2 (SwissArena GG).pdf` (team plan; Member B = Part 2).
5. The course reference compiled from Moodle: `../SDA4 Course Reference - A2 Part B.md` (one folder above the repository; there is also a PDF version). Sections 2, 5, 6, 7, 9, 10 and 13 matter most. If you cannot open it, say so and continue with what this prompt contains.

## 2. What Part B must deliver (from the brief, the rubric and the team briefing)

- **2.1 Threat identification** with STRIDE (documented choice): unique threats across all six categories; each mapped to specific component IDs; the systematic approach shown ("how did you discover these threats?"); external, insider and accidental perspectives; quality over quantity (team agreed 10–15).
- **2.2 Risk assessment** for each threat: likelihood H/M/L with justification, impact H/M/L with justification, score = likelihood x impact, prioritisation, and a risk matrix.
- **2.3 Mitigation strategy** for the prioritised threats: prevent / detect / respond; which components change or are added; trade-off (money, usability, complexity); residual risk and who accepts it.
- **Rubric, threat modeling rigor (40 % of the grade):** systematic method; realistic threats across all major categories; attack chains and mapping to components; clear reasoning and creative, security-focused thinking; limitations and assumptions of the method.
- **Team briefing extras:** pick the top 5 for Member C's executive summary (business wording, money and reputation); a short note on the limits of STRIDE and of our assumptions.
- **Avoid:** generic threats ("SQL injection might happen"), length for its own sake, buzzwords.

## 3. Prepared analysis (draft to verify, refine and write up)

### 3.1 Method

- **STRIDE**, not PASTA. Reason: PASTA (Process for Attack Simulation and Threat Analysis, UcedaVélez and Morana 2015) is a seven-stage, risk-centric process that needs business-impact data and attack simulation, which a seed-funded start-up with 3–5 developers does not have yet. STRIDE fits a design-stage review of a documented architecture and is what the course taught (Shostack 2014; Tarandach and Coles 2020).
- **Process = the five steps of the 07.12 workshop**, applied to our scenario:
  1. System overview: Part A's C4 diagrams serve as our data flow diagram (processes = containers and components, data stores = cylinders, flows = labelled arrows, trust boundaries = the coloured zones). Diagrams 3 and 3b are the dynamic data-flow views.
  2. Assets, each assigned to exactly one element.
  3. Trust boundaries: every flow that crosses a zone border (list F1–F17 below).
  4. Threat dump: STRIDE per flow and per data store, with the EoP card deck as the catalogue of questions, plus three seed lists (pilot incidents, Part A's hand-over items, the scenario's threat categories). Threats first, mitigations later; existing protections are documented, not used to skip a threat.
  5. Clustering, then rating, then mitigations.
- **Threat statement format:** "[who] can [do what] to [component] through [path], so that [business harm]." Test from the EoP deck: "Would we take a bug, a feature request or a design change for that?" If yes, it is a real threat.

### 3.2 Assets (step 2), one element each

| Asset | Element | Why it matters |
|---|---|---|
| Official match results and referee decisions | D2 | Basis of brackets, prizes and arbitration |
| Cheat evidence (screenshots, program lists, replays) and the audit log | D3 | Proof in disputes; kept at least 6 months |
| Player and organizer accounts (passkeys, sessions) | C4 | Identity behind every action; the pilot takeover |
| Links between SwissArena accounts and game accounts | D1 | Decides who may play in a roster slot |
| ID-check status, date of birth, winners' tax details | D4 | Minor protection, AML, tax above 1,000 CHF |
| Draft schedules before publication | D1 | Value to betting syndicates (pilot leak) |
| Each organizer's tournament data | D1 | Multi-tenancy; organizers must not see each other |
| API keys and per-match / per-day signing keys | C9 (and C13 for keys in use) | Whoever has them can speak for Riot results or our servers |
| Prize money and payout orders | C11 | 50,000 EUR series |
| Availability of running matches, above all finals | C13 | March 2024 DDoS |
| Competitive integrity and reputation | S1 | The business model itself |

### 3.3 Trust-boundary flows to analyse (step 3)

Verify each against diagrams 1, 2, 3, 3b, 5 and 6, and correct the wording if needed.

- F1 Browsers (P1, P2, P5) → C1 → core app (web pages, API calls with token)
- F2 Browser → C4: passkey sign-in, account recovery
- F3 C4 ↔ X3: linking a game account (Steam through the custom OpenID 2.0 adapter; Riot, Battle.net)
- F4 C12 (player PC) → C7: evidence upload and heartbeat
- F5 P1 game client → C13: game traffic, directly, not through C1
- F6 C13 → C9: signed score and replay (AWS: key per match; LAN venue: key per event day plus on-site referee confirmation)
- F7 X1 → C9 result callback; C9 → X1 codes and re-read
- F8 C9 → X2 ban check
- F9 C6 → D2 ledger entries; C6, C7 → D3 write-once copies
- F10 Core app (C5, C8) ↔ D1 (tenant data, roles, links, draft schedules, ID flag)
- F11 P3 → C3 → C8: staff actions (decisions, disqualifications, approvals, role changes)
- F12 C5 → C11 "start ID check"; C11 → C5 "passed: yes / no"
- F13 Core app → C11: final standings and finance approvals (C11 checks the officer's pass itself)
- F14 C11 ↔ X4: ID checks and payout orders out; check results and confirmations in (mTLS, signed)
- F15 C5 → C10 → X5: published schedules and results
- F16 C5 → X6: reminders
- F17 Engineers and operators → AWS accounts (deployments, database access). Not drawn in Part A; Part A only says 3–5 developers and a part-time operations and security person exist, and that production admins cannot change the log and backup account. Treat as an assumption and add it to the requested changes.

### 3.4 Rating scales (write them into the README exactly like this)

**Likelihood** (for the first international series and the next 12 months, with Part A's design as it is now):
- High (3): it already happened in a pilot, or it needs only cheap tools or low skill and someone has a clear motive (prize money, betting, rank), and the entry point is reachable from the internet or by every player.
- Medium (2): plausible, but it needs specific skill, an insider position, or several conditions at once; Part A's design covers part of it.
- Low (1): it needs rare conditions (stolen partner keys, two colluding staff members, physical access at a LAN event) and Part A's controls cover most of it.

**Impact** (worst realistic case for SwissArena):
- High (3): any of: loss or liability above about 10,000 CHF; a wrong or unprovable result in a prize match; personal data of many players or of any minors exposed; a final unavailable for more than 30 minutes; a breach of AML, gambling or data-protection duties.
- Medium (2): loss of 1,000–10,000 CHF; one match or tournament disrupted but recoverable (pause, replay, reschedule); limited personal data of a few people; visible damage in the community.
- Low (1): below 1,000 CHF, quickly fixed, no personal data, no lasting effect.

**Score** = likelihood x impact (1–9). Bands: 6–9 High (act before the first international series), 3–4 Medium (plan within the next months), 1–2 Low (accept and monitor).

**Ranking rule** (ties are frequent on a 3x3 scale): score first; then higher likelihood, because a threat that already happened in a pilot is proven while a high-impact threat with medium likelihood is still a prediction; then exposure (how many potential attackers can reach the entry point). State this rule in the README, and say that the course slides name impact, exploitability and exposure as the prioritisation criteria.

### 3.5 Threat inventory (draft: 15 threats)

STRIDE: S spoofing, T tampering, R repudiation, I information disclosure, D denial of service, E elevation of privilege. Agent types follow Erl ch. 7 (anonymous attacker, trusted attacker, malicious insider, malicious service agent) and the insider types malicious, negligent and accidental. L = likelihood, I = impact, S = score; "now" means Part A's design as it is, "after" means after the proposed mitigations.

| ID | Threat | STRIDE | Components (flow) | Agent | L | I | S | After (L x I) |
|---|---|---|---|---|---|---|---|---|
| T01 | Account takeover through the lost-passkey recovery path | S (E) | C4, P1, X6 (F2) | External, anonymous attacker | 3 | 3 | 9 | 1x3 = 3 |
| T02 | An unverified game account takes a roster slot (forged or squatted link, or a game account that is not the linked one joins the match) | S | C4, X3, C9, C13, X1 (F3, F5, F7) | Player (external), e.g. a banned cheater | 2 | 3 | 6 | 1x3 = 3 |
| T03 | Cheating hidden from the anti-cheat helper (virtual machine, second device, patched helper that fakes screenshots and heartbeat) | T (S) | C12, C7, C13 (F4, F5) | Player (external) | 3 | 3 | 9 | 2x3 = 6 |
| T04 | Forged LAN result with a copied per-day signing key | T (S) | C13 at a LAN venue, C9, C6 (F6) | Insider at the venue (venue staff, volunteer, team member) plus a negligent referee | 1 | 3 | 3 | 1x2 = 2 |
| T05 | Draft schedules leak to a betting syndicate | I | C5, D1, X6, P2, P3 (F10, F16) | Malicious insider (organizer team, referee, volunteer) | 3 | 2 | 6 | 2x2 = 4 |
| T06 | A hijacked staff session (infostealer on a staff laptop, or a compromised core app relaying passes) disqualifies a team, decides a dispute or approves a payout | E (S) | C3, C8, C11, P3 (F11, F13) | External via malware, malicious service agent | 2 | 2 | 4 | 1x2 = 2 |
| T07 | Fake or replayed partner messages to the payout service ("check passed", "payment confirmed") | S (T) | X4, C11, D4 (F14) | External with stolen partner keys, or a replay | 1 | 3 | 3 | 1x2 = 2 |
| T08 | A minor still competes in prize matches (ID check moved to the prize stage in big qualifiers, an adult's checked account used by a younger player, or the yes/no flag changed in D1) | S (T) | C5, D1, C11, X4 (F12) | Player; malicious insider for the flag | 2 | 2 | 4 | 1x2 = 2 |
| T09 | Privileged insiders bypass the second-person rules (two platform admins collude to grant a role; an engineer changes C8's rules or the roles table directly) | E (R) | C8, C3, D1, AWS accounts (F11, F17) | Malicious insider | 1 | 3 | 3 | 1x2 = 2 |
| T10 | One organizer sees another organizer's data through a row-level-security or scope mistake (e.g. a query that runs as the table owner, which PostgreSQL lets bypass row-level security unless it is forced) | I (E) | D1, C8, C2 (F1, F10) | Accidental (developer mistake); trusted attacker who notices it | 2 | 2 | 4 | 1x2 = 2 |
| T11 | DDoS on the CS2 match server of a final (its address is known to every player in the match) | D | C13 (F5) | External, DDoS-for-hire hired by a player or bettor | 3 | 2 | 6 | 2x2 = 4 |
| T12 | Quota and cost exhaustion at entry points we pay for or share: login-service request limits, ID checks that cost a few francs each, Riot's 20 requests per second | D | C4, C5, C11, X4, C9, X1 (F2, F7, F12) | External (troll, rival) or accidental (a 5,000-player open qualifier) | 2 | 2 | 4 | 1x2 = 2 |
| T13 | A sanctioned player repudiates the cheat evidence ("SwissArena faked the screenshots") and SwissArena cannot prove where and when it was captured | R (T) | C12, C7, D3, C6 (F4, F9) | Player; accidental gaps in the evidence chain | 2 | 2 | 4 | 1x2 = 2 |
| T14 | Players' personal data exposed: doxxing of (young) players from public profiles and pages, and over-collection in screenshots and program lists kept write-once | I | C2, D1, D3, C12 (F1, F4) | External (harassers, scrapers) and accidental (design defaults) | 2 | 3 | 6 | 1x3 = 3 |
| T15 | An organizer under time pressure makes a wrong bulk change to a running bracket (re-seed, wrong disqualification) | T (accidental) | C5, D1, P2 (F10) | Accidental insider | 2 | 1 | 2 | 1x1 = 1 |

Expected ranking with the rule in 3.4: 1 T01 and 2 T03 (both 9 with likelihood 3; anyone on the internet can try T01, only players can try T03); 3 T11 and 4 T05 (both 6 with likelihood 3; anyone who learns a server address can start T11, T05 needs an insider); 5 T14 and 6 T02 (both 6 with likelihood 2; T14 is reachable from public pages, T02 needs a player account); then the 4s, 3s and 2s by the same rule. **Top 5 = T01, T03, T11, T05, T14.** If your verification changes a rating, re-rank with the same rule and report it.

**Coverage check:** all six STRIDE letters appear as a primary category (S: T01, T02, T07, T08; T: T03, T04, T15; R: T13; I: T05, T10, T14; D: T11, T12; E: T06, T09). External, insider and accidental agents all appear. All seven pilot incidents map to at least one threat. If your own pass (section 5) finds a threat that is clearly more important than one of these, add or swap it, stay within 15, and explain the change in the final report.

### 3.6 Notes per threat (use these for the justifications and the scenario text; verify each against Part A)

- **T01.** Part A: passkeys cannot be phished, but "a lost phone means a lost passkey; account recovery then becomes the easiest way in ... must be slow and checked by a person (input for Part 2)". The recovery path is not designed yet. If it falls back to an email code, whoever controls the player's email (password reuse is an assumption in Part A section 2) takes over the account. Pilot: a high-ranked player's account was taken over and used to enter tournaments. L3 because it happened before and email accounts are the weak link. I3 because a stolen account plays prize matches under someone else's name. Money is protected by ADR-4 (prize goes only to the ID-checked person, and C11 checks again), so say so: the harm is integrity and reputation.
- **T02.** The one-to-one link rule and the provider's confirmation exist (ADR-3). Gaps: the custom Steam OpenID 2.0 adapter (Part A calls it "extra code to secure"; the classic mistake is accepting the identity without verifying the assertion with Steam); and Part A does not say that C13 or the Riot tournament code only lets the linked, checked-in accounts join. Diagram 6 says the server address goes only to checked-in players, which hides the address but is not an identity check.
- **T03.** Part A section 8: "a skilled cheater can hide from it"; the helper is in the not-trusted zone (C12, "our code, their PC"); no kernel access by client rule. Pilot: VM bypass caught only manually. L3 and I3. Honest finding: without kernel access this cannot reach Low; the residual stays High (2x3) unless management requires LAN or proctored play for the decisive stages.
- **T04.** ADR-2: per-day keys at LAN venues, result counts only after the on-site referee confirms, ledger marks "LAN", replay in D3. So a forged result also needs a negligent or colluding referee. L1. Shows existing controls working.
- **T05.** ADR-5: drafts visible only to that tournament's organizers and referees, every view logged; "an insider with normal access can still leak a draft schedule; logging makes it traceable, not impossible (left for Part 2)". Organizers are outside the trusted zone (P2, small companies and volunteers). Check whether reminders (X6, "match time, opponent") can go out before publication; if Part A does not say, state it as an assumption and a mitigation.
- **T06.** Role table: a single referee can disqualify; payouts up to 1,000 CHF need one finance officer. C11 checks the officer's pass, but a stolen or relayed bearer pass is still a valid pass. Staff laptops are out of Part A's scope ("a security key protects the login, not an infected laptop"). Part A hand-over: "a compromised core app passing on finance officers' passes to C11 within their 15 minutes". Payout money still goes only to ID-checked winners, so I2.
- **T07.** ADR-4 and diagram 5: mTLS both ways, signed messages, fixed IPs, amounts checked against the ledger. Remaining angle: replay of an old, validly signed "check passed" for another player (EoP Tampering 5: no timestamps or sequence numbers). Ask: does Part A bind messages to player reference, nonce and time? If not, that is the mitigation.
- **T08.** ADR-4 moved the check before the first prize match and C11 re-checks before paying, so the pilot money loss is covered (say this clearly: the design already fixes most of the pilot case). Remaining: big open qualifiers may move the check to the prize stage; an adult's checked account played by a minor; an insider flipping the yes/no flag in D1 opens check-in (but not payment). Rules for minors are Member C's Part 1.3; link to it.
- **T09.** ADR-3: role grants need a second platform admin, never for oneself, alert and audit log; Part A names collusion of two admins as a residual. NIST SP 800-207 section 5.1 (subversion of the decision process): whoever can change the policy rules can bypass them. Our C8 rules are code in the core app, so a developer deployment or direct database access to the roles in D1 bypasses every second-person rule. Part A has no rule for engineers' production access.
- **T10.** Multi-tenancy (scenario question 6, rubric "multi-tenancy"). OWASP Top 10 A01 Broken Access Control (already cited by Part A). Verify the PostgreSQL detail in the official PostgreSQL docs (CREATE POLICY / ALTER TABLE ... FORCE ROW LEVEL SECURITY) before citing it.
- **T11.** Pilot: 2 hours down at the CS2 final. Diagram 6 and section 8: game traffic bypasses the front door, every player knows the address, Part A limits the damage (pause, new server, new address) but cannot prevent it. L3 (cheap DDoS-for-hire, motive at finals, address known to 10 players). I2 thanks to Part A's switch-over.
- **T12.** Part A hand-over: can the C5 → C11 "start check" be abused for other players or to flood the partner? Plus the login service's own public address (C4) and the Riot rate limit at the game connector (C9). Damage: real players cannot sign in or get codes at check-in time, and ID checks cost money each.
- **T13.** Diagram 3 steps 1–2: evidence is hashed when it is stored in D3, not when it is captured, so nothing proves it came unchanged from the player's PC at that time. Part A section 2: "some will dispute every match they lose". Scenario: reputation threats include false cheat accusations and unfair bans; results can go to legal arbitration.
- **T14.** Public brackets and live scores are public by design (C2, P5). Part A does not define which profile fields are public. Evidence includes screenshots and program lists of the player's own PC, kept write-once for at least 6 months, which cannot be erased early (Part A ADR-2 negative). Use the EoP Privacy suit (cards 6, 10) as the source of this angle. Minors are part of the player base (Part A section 2). Coordinate wording with Member C's data classification (Part 1.3).
- **T15.** Pilot: an admin with too many rights deleted a bracket. ADR-3 already makes "nothing hard-deleted, only archived and restorable" and "bracket change after the start needs a referee's OK", so the impact is low: a delay. Keep it to show the accidental perspective and a pilot problem that the design already fixes.

### 3.7 Mitigations for the High threats (T01, T02, T03, T05, T11, T14)

For each: prevent / detect / respond; components changed; trade-off (money, usability, complexity); residual (L x I) and owner. Verify every product claim (rule 6).

- **T01** Prevent: recovery only with a second registered passkey or one-time recovery codes created at sign-up; if both are lost, a slow, human-checked recovery in which the player passes the ID-and-selfie check again with the ID partner (X4, the same partner as ADR-4); a 72-hour cool-down after recovery during which the account cannot check in to prize tournaments or change its linked game accounts; notification to the old email address and every registered device. Detect: alert to the referees when recovery, a new passkey, a link change and a prize check-in happen close together. Respond: freeze the account, restore the owner, and the referees review the matches played in that window. Changes: C4 (recovery flow), C8 (cool-down rule), C11 and X4 (re-verification), C5 and X6 (notifications). Trade-off: a few francs per re-verification; a player who loses the phone just before a match may miss it; more support work. Residual 1x3 = 3: an attacker with the victim's ID documents, or social engineering of support staff. Owner: head of platform (technical lead).
- **T02** Prevent: verify every Steam OpenID 2.0 assertion with Steam itself and check the claimed identity and return address (use a maintained OpenID library rather than hand-written parsing); C13 admits only the linked game accounts of the checked-in roster (the list goes from C5 through C9 when the server starts); LoL tournament codes are created with the allowed participants set to the roster's linked Riot accounts, if the Riot API offers this (verify on developer.riotgames.com; otherwise describe a post-match check that compares the players in Riot's match data with the roster); cool-down and staff alert when a game account is unlinked and linked again. Detect: C9 compares the accounts in the result with the roster; a mismatch makes the result "disputed". Respond: referee review, forfeit under the organizer's rules. Changes: C4, C9, C13, C5. Trade-off: little money; substitutes must be registered before check-in; some development. Residual 1x3 = 3: consenting account sharing at home (the owner logs in and a better friend plays) is not detectable online; this is fraud that STRIDE frames badly (see limitations). Owner: head of competition (lead referee).
- **T03** Prevent: rule that the decisive stages of the international series (e.g. playoffs and final) are played at LAN or with proctoring (organizer's choice, decided per series); the helper (C12) signs each upload with a per-match key issued by C7 at match start and answers random server challenges, so recorded or faked screenshots and heartbeats from another session fail; VM detection stays as one signal among several, never proof. Detect: referees review the server-side replays from C13 (which the player's PC cannot change) for flagged matches and at random for prize matches; cross-check helper data with server events (timestamps, game ticks). Respond: dispute process; sanctions only after a human review by two referees (no automatic bans, to avoid false accusations). No AI anti-cheat (out of scope in Part A). Changes: C12, C7, C13, C6. Trade-off: LAN or proctoring costs money and intrudes on privacy (camera, minors); referee time per replay. Residual 2x3 = 6, stays High for online stages; management accepts this knowingly or moves more stages to LAN. Owner: CEO together with the head of competition.
- **T05** Prevent: shorten the draft window (publish as soon as the schedule is fixed); least privilege on drafts (only the organizer staff assigned to that tournament; referees see only their own matches); reminders to players only after publication; per-viewer marks in drafts (small differences per viewer, e.g. in order or wording, so a leaked copy points to its viewer); confidentiality clause in organizer and volunteer agreements. Detect: under the betting-partner contract, X5 reports suspicious betting patterns (betting operators monitor this); SwissArena matches them against the view log in D3. Respond: revoke access, sanction, inform the betting partner. Changes: C5, C8, D1, X6, C10 (contract channel, no new data flow). Trade-off: organizers lose some flexibility; marks add complexity; contract work. Residual 2x2 = 4: a photo taken by a phone or a verbal leak. Owner: CEO.
- **T11** Prevent: game traffic to C13 enters through an anycast, DDoS-protected entry point instead of a public server address, if AWS offers this for UDP game traffic (verify AWS Global Accelerator and its Shield coverage in the AWS docs; otherwise name the mechanism generically); the server address is handed out only at match start; a hot-standby server for every final. Detect: network alarms on the game server network; the referee watches connection quality. Respond: pause, move to the standby server within minutes (Part A's procedure), status page. Decide on AWS Shield Advanced (USD 3,000 per month, 1-year contract, Part A ADR-1 open point) after the first series, with the logs of the March 2024 attack. Changes: C13 and its game server network in diagram 6. Trade-off: some monthly cost and slight latency; a standby server per final. Residual 2x2 = 4. Owner: CEO (budget decision).
- **T14** Prevent: privacy by default in public pages and profiles (nickname and team only; real name, age, country and photo hidden unless the player opts in; minors cannot opt in); the helper captures only the game window and only the process list it needs; retention set per evidence item (non-flagged matches: the scenario's minimum of 6 months; flagged: until the dispute is closed), coordinated with Member C's classification; rate limits on public pages and API through the front door (C1) against scraping. Detect: alerts on scraping patterns at C1. Respond: takedown requests, a documented data-breach process (Member C covers the legal duties). Changes: C2, C12, C7, D3, C1, D1. Trade-off: less visible profiles for sponsors; screenshots show less context for referees. Residual 1x3 = 3. Owner: CEO as the person responsible for data protection (unless Member C defines another role).

For the Medium threats (T02 is already above; T04, T06, T07, T08, T09, T10, T12, T13) give one short mitigation line each in a table (prevent / detect / respond in one line, components, residual). Use these:
- T04: the referee confirms the LAN score against the server's own scoreboard and replay; per-day keys live only on the venue servers and are revoked after the event day; organizer records who had physical access.
- T06: transaction signing: for payouts and disqualifications, the staff member signs that exact action (payout ID and amount, or match and team) with their security key; C11 (or C8 for disqualifications) verifies the signature with the public keys it holds itself, so a stolen pass or a compromised core app cannot approve anything; managed staff laptops for finance officers; short session lifetime for the staff pool.
- T07: every partner message carries the player reference, a unique message ID and a time; C11 rejects duplicates and old messages; the partner's signing key is pinned and rotated by contract.
- T08: no prize-stage exception for the international series (check before the first prize match); the C5 flag is only a cache, and check-in also asks C11 directly; the age rule from Part 1.3; for LAN events, ID shown at the venue.
- T09: no standing production access for engineers (access granted per task with approval and a time limit, logged in the log and backup account); C8 policy rules and the roles table changed only through reviewed code (two people, Policy as Code from the hybrid cloud unit); alert on direct writes to the roles table.
- T10: force row-level security on all tenant tables, the app connects as a role that is neither owner nor allowed to bypass it; automatic tests in the build that try to read another organizer's data; the scope check in C8 stays as a second line.
- T12: rate limits per user and per address on sign-in (verify that AWS WAF can protect an Amazon Cognito user pool before citing it); the ID check starts once per player, only at the first prize check-in, with a daily budget alert; C9 reserves part of the Riot rate limit for running matches and queues the rest.
- T13: evidence is signed by the helper at capture (per-match key, see T03) and its fingerprint goes into the ledger (D2) and the vault (D3) on arrival, before any processing; the original is never changed, analyses are stored next to it; the server-side replay from C13 is the main evidence; every referee decision cites the fingerprints it relied on.
- T15 (Low): accepted; existing controls (archive and restore, referee's OK after the start) suffice; owner: head of competition.

### 3.8 Attack chains (rubric: "understanding of attack chains")

Write three, each as a short numbered path through components with the threat IDs, where the chain breaks today, and what the mitigations change.
1. **"Playing under a star's name":** phishing of the player's email (outside our system) → lost-passkey recovery by email code (T01, C4) → attacker links a game account he controls or uses the victim's (T02, C4 ↔ X3) → checks in to a prize tournament (C5) → plays or throws matches for a betting syndicate that bought the draft schedule (T05) → wins. Today the chain breaks at the money: C11 pays only the ID-checked owner (ADR-4). After mitigations it breaks at recovery (second passkey or ID re-check, 72-hour cool-down).
2. **"Fixing a match":** a volunteer in an organizer's team sells draft schedules (T05, D1) → a syndicate approaches players → a team throws a match (business logic, outside STRIDE) → the result is "valid" in every technical sense → only betting-pattern alerts from X5 and the view log can link it. Shows the limit of STRIDE (see limitations).
3. **"From a staff laptop to a disqualification and a payout":** infostealer malware on a referee's or finance officer's laptop (outside Part A's scope) steals the session (T06) → the attacker disqualifies the rival team with one referee's rights (C3 → C8) → the accomplice team reaches the final standings (C6, D2) → a payout up to 1,000 CHF needs one officer (C11). Today: the audit log (D3) shows the actions afterwards. After mitigation: transaction signing with the security key stops both steps.

### 3.9 Limitations of STRIDE and of our assumptions

At least: STRIDE gives structure, not completeness (course takeaway), and categories overlap (we name a primary and a secondary letter); it does not cover privacy harms well (we added the EoP Privacy suit; LINDDUN would be the dedicated method); business-logic fraud by legitimate users (match-fixing, consenting account sharing, smurfing) has no natural STRIDE box; collusion and physical threats at LAN venues are hard to express; our ratings are qualitative, made by one person and not calibrated with incident data (only the seven pilot incidents); we rated the design, not an implementation, so implementation bugs beyond the examples are not covered; the model depends on Part A's assumptions (section 2: Riot production access, few LAN events, licensed partners); partner behaviour (Riot revoking access, the ID partner deciding wrongly) is a business risk we name but do not model; threats out of scope with Part A's scope (ticketing, sponsor dashboard, streaming, ELO, mobile app, AI anti-cheat) were not analysed; threat modeling is iterative and must be repeated when Part A changes (course).

## 4. Files to create

```
part-b-threat-model/
├── README.md                    the threat model (structure in 4.1)
├── threats.csv                  threat register, single source of truth for tables and diagrams
├── requests-for-member-a.md     ready-to-send list of requested changes to Part A
├── top5-for-executive-summary.md  plain-language top 5 for Member C
├── diagrams/                    07-risk-matrix.drawio, 08-threat-map.drawio
├── images/                      07-risk-matrix.png, 08-threat-map.png
└── partb/                       small Python package (standard library only)
    ├── __init__.py
    ├── __main__.py              builds both diagrams from threats.csv
    ├── risk_matrix.py
    ├── threat_map.py
    ├── export_png.py            reuses Part A's export helpers with Part B's folders
    └── check.py                 consistency checks (section 6)
```

### 4.1 README.md structure

Follow Part A's style: plain English, short sentences, the same terms (front door, results ledger, evidence vault, pass, access check), the same IDs, "organizer" spelling, a short contents list, and a header note that this is Part 2 by Member B, built on Part A at commit e65e827. Concise beats long: aim for roughly 4,000–6,000 words plus tables. Sections:

1. **What this part covers and how to read it** (3–4 sentences; the threat model goes deep on Part A's four focus areas plus network and hosting; out-of-scope parts are not analysed, and why).
2. **Method: STRIDE in five steps** (why STRIDE and not PASTA; the five steps; inputs and seed lists; threat statement format; "threats first, mitigations later"; how the EoP deck was used).
3. **Steps 1–3: system, assets, trust boundaries** (which Part A diagrams are the DFD; asset table; table of flows F1–F17 with the zones they cross).
4. **Step 4: STRIDE pass** (the coverage matrix from 5.3; how many raw candidates were found, how they were merged, pointer to Appendix A).
5. **Step 5: clusters** (5–6 clusters with their threats, e.g. identity and accounts; match integrity and evidence; insiders and staff power; money and partners; availability and quotas; personal data and tenant isolation; and which STRIDE category dominates in our model, answering the workshop's reflection question).
6. **Rating scales** (3.4, verbatim in meaning, including the ranking rule).
7. **Threat inventory** (summary table generated from threats.csv; then one short card per threat, about 80–130 words: scenario as a threat statement, existing controls in Part A with ADR or diagram references, likelihood reason, impact reason).
8. **Risk matrix** (diagram 7 with a 2–3 sentence caption: before and after; the prioritised list).
9. **Where the threats hit** (diagram 8, the threat map, with a 2–3 sentence caption).
10. **Attack chains** (3.8).
11. **Mitigations for the High threats** (3.7, as a block per threat with prevent / detect / respond, components changed, trade-off, residual and owner).
12. **Mitigations for Medium and Low threats** (one table).
13. **Residual risk and who accepts it** (table: threat, residual L x I, what remains, owner role). Add an assumption line: SwissArena's roles CEO, head of platform, head of competition (lead referee) and finance lead are our assumption; the scenario does not name them.
14. **Top 5 risks for the executive summary** (short, points to the separate file).
15. **Limitations of STRIDE and of our assumptions** (3.9).
16. **Requested changes to Part A** (table: no., what, why, threat IDs, where in Part A, status "proposed"); say clearly that Part B stays valid without them: the mitigations are recommendations, and the matrix shows the risk with Part A as it is and after the recommendations.
17. **Traceability** (three small tables: the seven pilot incidents → threat IDs; Part A's hand-over items (all of them from section 11, both reviews, plus the staff-laptop and account-recovery notes) → threat IDs; the scenario's six threat goals (competitive integrity, operations, financial fraud, privacy and safety, reputation, legal liability) → threat IDs).
18. **Sources** (same format as Part A; at least: Shostack 2014; Tarandach and Coles 2020; Kohnfelder and Garg 1999; Erl and Barceló Monroy ch. 7 (as given on Moodle); the EoP deck (LogMeIn 2018 / Microsoft 2009, CC BY 3.0); NIST SP 800-207 (Rose et al. 2020); OWASP Top 10; NIST SP 800-63B-4; ISO/IEC 27001:2022 Annex A; UcedaVélez and Morana 2015 for PASTA; LINDDUN; plus every official page you used to verify a product or legal claim).
19. **AI use (for the appendix)**: a draft sentence like Part A's, e.g. "Part 2 was prepared with Claude (claude.ai chat, Claude Opus 5.5), which compiled the course material and drafted the threat analysis, and written up with Claude Code (model as shown by /status), which checked the draft against Part A, ran the STRIDE pass with the EoP card deck, built the register, the two diagrams and the checks. Member B checked every threat, rating, mitigation and source and adapted them to the SwissArena scenario." Add: "Only keep this sentence once the checking is really done." (as Part A does).
20. **Folder layout and how to rebuild the diagrams** (commands for Windows).
- **Appendix A: raw threat dump** (every candidate from step 4 with its flow and STRIDE letter, and what happened to it: kept as Txx, merged into Txx, or dropped with a reason such as "covered by ADR-x" or "outside scope").

### 4.2 threats.csv

UTF-8, comma-separated, header row, one row per threat, columns:
`id,title,stride_primary,stride_secondary,components,flows,diagram_refs,agent_type,threat_agent,scenario,existing_controls,likelihood,likelihood_reason,impact,impact_reason,score,band,rank,cluster,mitigation_summary,mitigation_components,residual_likelihood,residual_impact,residual_score,risk_owner,pilot_incident,part_a_handover,eop_cards`
- `components`: IDs separated by spaces (only IDs from Part A's catalog).
- `agent_type`: one of external, insider, accidental (several allowed, separated by spaces).
- `likelihood`, `impact`, residuals: 1, 2 or 3. `score` = likelihood x impact. `band`: High, Medium or Low as in 3.4.
- `eop_cards`: e.g. "Spoofing Q; Tampering 5".

### 4.3 top5-for-executive-summary.md

For Member C. For each of the top 5: a title in plain words, 1–2 sentences that a first-semester business student understands, the business impact in money and reputation (rule 6 for numbers), and the next step in one line. Follow the brief's example ("Attackers could steal all customer data through web form attacks (estimated impact: 500k CHF + reputation damage)"), not technical wording. Add 3–5 recommended next steps for the whole summary, ordered. Add one line on good news: the fake-ID payout case and the deleted bracket are largely covered by the design already (T08, T15).

### 4.4 requests-for-member-a.md

A message David can act on directly: a short greeting line, then a numbered list. Per item: what to change, in which section or diagram of Part A, which threat it comes from, and whether it is a text change only or also a diagram change. Expected items (verify and complete): account recovery design (ADR-3, diagram 4); roster allow-list at C13 and Riot codes (ADR-2, diagram 3); per-match evidence signing in C12 (diagram 3 step 1); protected entry point and standby server for C13 (ADR-1, diagram 6); draft schedule rules and reminders after publication (ADR-5); transaction signing for payouts and disqualifications (ADR-3, role table, note in diagram 2); engineers' production access as an assumption or a person in the component list (section 2 or 6); forced row-level security (ADR-3); privacy defaults for public profiles (with Member C); rate limits in front of the login service (diagram 6). End with: "No new IDs needed. Part B stays valid if you decide against an item; just tell me which ones you adopt so I can update the status column."

## 5. How to do the analysis (do it, do not just copy section 3)

1. **Verify section 3 against Part A** (rule 5). Keep a list of every correction.
2. **Flows:** confirm F1–F17 against diagrams 1, 2, 5 and 6; fix names and directions.
3. **STRIDE pass (coverage matrix):** for each flow F1–F17 and each data store D1–D4, go through S, T, R, I, D, E. Each cell gets one of: a threat ID; "A: <existing Part A control>" (considered, covered by the design, e.g. "A: mTLS + signed messages (ADR-4)"); or "n/a" with a two-word reason. No empty cells. Put the matrix in README section 4.
4. **EoP deck pass:** go through every card of the course deck (all seven suits including Privacy; the full text is in section 7 of the course reference) and note, for each card that applies to at least one flow, which threat it supports or which new candidate it produced. Record the card in `eop_cards` and in Appendix A. Do not pad: cards that do not apply are simply skipped, but say how many applied.
5. **Seed lists:** check that every pilot incident, every Part A hand-over item and every scenario threat goal is covered (section 17 tables). Anything not covered becomes a candidate.
6. **Merge and select** to 12–15 threats; keep the six STRIDE categories, the three agent types and the seven pilot incidents covered.
7. **Rate** with 3.4, write the reasons, rank, pick the top 5.
8. **Mitigate**, check rule 6 for every product or legal claim, and write the requested changes.

## 6. Diagrams and checks (Python, standard library only)

Run from `part-b-threat-model/`: `python -m partb` builds both `.drawio` files; `python -m partb.export_png` writes the PNGs; `python -m partb.check` runs the checks.

- **Imports from Part A without changing it:** add `../part-a-architecture` to `sys.path` and import `generator.drawio` (Page, Box) and, for the threat map, `generator.views.components`. Our package is called `partb` so that the names do not clash.
- **07-risk-matrix.drawio:** two 3x3 grids side by side, "Now (Part A as designed)" and "After the recommended mitigations". Likelihood on the vertical axis (High at the top), impact on the horizontal axis (High on the right). Cell colours from Part A's trust palette (red stroke #C0392B / fill #FDF3F2 for score 6–9, amber #B7770F / #FEF8EC for 3–4, green #1E7E45 / #F0F8F3 for 1–2). Each threat is a small labelled chip ("T03 Cheating hidden from the helper", short names) in its cell; chips must not overlap (stack them in rows inside the cell). Title in Part A's style: "7 · Risk matrix: likelihood x impact, now and after mitigation", a subtitle, and a legend (score bands, how to read). Font Helvetica like Part A.
- **08-threat-map.drawio:** build Part A's diagram 2 in memory with `components.build()` (it returns a C4Page; its shapes are keyed by element ID, e.g. "C4", and "P1,P2,P4,P5" for the combined user box), then add small badges with threat IDs next to each affected component, coloured by band (High red, Medium amber, Low green), stacked so they do not cover text, plus a note that explains the badges. Change the title to "8 · Where the threats hit: threats on the component diagram". Save it under `part-b-threat-model/diagrams/` only. If the C4Page internals make this fragile, use the PNG positions instead or skip diagram 8 and report it; do not edit Part A.
- **export_png.py:** reuse `_viewer_page`, `_rendered_size` and `_screenshot` from Part A's `generator.export_png` with Part B's own `diagrams/` and `images/` folders. Part A's Chrome default path is for macOS; on Windows set the `CHROME` environment variable to the installed Chrome (usually `C:\Program Files\Google\Chrome\Application\chrome.exe`) before importing. The export needs internet (viewer.diagrams.net). Look at both PNGs afterwards and fix overlaps.
- **check.py** must check, and print OK or the list of problems:
  1. every ID in `components` and `mitigation_components` exists in Part A's `catalog.py` (read the Element definitions; do not hard-code the list);
  2. score = likelihood x impact and residual_score = residual_likelihood x residual_impact; band matches 3.4; residual score ≤ score;
  3. all six STRIDE letters appear as `stride_primary`; all three agent types appear;
  4. the ranks follow the rule in 3.4 and the top 5 in `top5-for-executive-summary.md` are the five best-ranked threats;
  5. every threat ID mentioned in README.md, the two .md files and the diagrams exists in threats.csv, and every threat in threats.csv appears in the README inventory with the same L, I and score;
  6. the coverage matrix has no empty cells;
  7. every hand-over item listed in README section 17 has at least one threat ID.

## 7. Final checks before you finish

1. Run `python -m partb`, `python -m partb.export_png` and `python -m partb.check`; all must pass. Open both PNGs and look at them.
2. Read the whole README once as a reviewer: no contradictions with Part A, no generic threats, every mitigation names a mechanism, every number follows rule 6, captions are 2–3 sentences.
3. `git status` and `git diff --stat`: only `part-b-threat-model/` (new) and the Part 2 row in `README.md` may have changed. Note: if Git lists Part A files as modified, it is a line-ending artefact from another machine; do not touch, stage or "fix" them; mention it in the report.

## 8. Final report (your last message)

1. What you created (file list with one line each) and the final threat list with L, I, score and rank, the top 5.
2. Every correction you made to section 3 after checking Part A, and every claim you dropped because you could not verify it.
3. Results of the three commands.
4. Open points Bozhidar must decide or check by hand (at least: the risk owner roles, the money estimates, any product claim with a weak source, anything you were unsure about).
5. The git commands for Bozhidar, exactly in this order, each with a one-line comment above it (Windows, repository root, Git Bash or PowerShell). Bozhidar ran `git pull` before this session.
   - `git status` (expect: new `part-b-threat-model/`, modified `README.md`, untracked or new `ai/part-b-claude-code-prompt.md`; nothing else)
   - `git add part-b-threat-model README.md ai/part-b-claude-code-prompt.md`
   - `git status` (check that no Part A file and nothing from `.idea/` is staged)
   - `git commit -m "Part B (2): threat model with STRIDE, risk matrix and mitigations"`
   - `git pull --rebase` (gets teammates' pushes from today; if Git reports a conflict in README.md, keep both rows of the table, then `git add README.md` and `git rebase --continue`)
   - `git push`
   - `git log --oneline -3` (check that the commit is on origin/main)
6. One sentence reminding Bozhidar to send `requests-for-member-a.md` to David and `top5-for-executive-summary.md` to Member C, and that the AI-use sentence in README section 19 is a draft until he has checked everything.

## 9. Order of work (summary)

9.1 Read all inputs (section 1). 9.2 Verify section 3 against Part A (rule 5). 9.3 Do the analysis (section 5) and write `threats.csv`. 9.4 Write the README, the two .md files, and update the Part 2 row in the root `README.md` to: `| [part-b-threat-model/](part-b-threat-model/) | 2: threat model (STRIDE) | Member B | ready for review, 18 Dec |`. 9.5 Build the package, the diagrams and the checks (section 6). 9.6 Final checks (section 7). 9.7 Final report (section 8).
