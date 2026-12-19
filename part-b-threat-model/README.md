# Part B: Threat model (SwissArena GG)

This is Member B's part of Assignment 2: **Part 2** (threat identification, risk assessment, mitigation strategy).
It builds on Part A at commit `e65e827` ([part-a-architecture/README.md](../part-a-architecture/README.md)) and uses Part A's IDs (P, S, C, D, X) and terms everywhere: front door (C1), access check (C8), pass (the 15-minute token), results ledger (D2), evidence vault (D3), payout service (C11).

> **Status 19 Dec: reviewed by Member C.** `threats.csv` is the single source of truth: both diagrams are built from it, and `python -m partb.check` checks that the tables in this README say the same. The 15 additions to Part A are accepted and listed in [section 16](#16-accepted-additions-to-part-a); details are in [requests-for-member-a.md](requests-for-member-a.md). The top 5 for the executive summary are in [top5-for-executive-summary.md](top5-for-executive-summary.md).

**Contents**

1. [What this part covers and how to read it](#1-what-this-part-covers-and-how-to-read-it)
2. [Method: STRIDE in five steps](#2-method-stride-in-five-steps)
3. [Steps 1 to 3: system, assets, trust boundaries](#3-steps-1-to-3-system-assets-trust-boundaries)
4. [Step 4: STRIDE pass](#4-step-4-stride-pass)
5. [Step 5: clusters](#5-step-5-clusters)
6. [Rating scales](#6-rating-scales)
7. [Threat inventory](#7-threat-inventory)
8. [Risk matrix](#8-risk-matrix)
9. [Where the threats hit](#9-where-the-threats-hit)
10. [Attack chains](#10-attack-chains)
11. [Mitigations for the High threats](#11-mitigations-for-the-high-threats)
12. [Mitigations for Medium and Low threats](#12-mitigations-for-medium-and-low-threats)
13. [Residual risk and who accepts it](#13-residual-risk-and-who-accepts-it)
14. [Top 5 risks for the executive summary](#14-top-5-risks-for-the-executive-summary)
15. [Limitations of STRIDE and of our assumptions](#15-limitations-of-stride-and-of-our-assumptions)
16. [Accepted additions to Part A](#16-accepted-additions-to-part-a)
17. [Traceability](#17-traceability)
18. [Sources](#18-sources)
19. [AI use (for the appendix)](#19-ai-use-for-the-appendix)
20. [Folder layout and how to rebuild the diagrams](#20-folder-layout-and-how-to-rebuild-the-diagrams)

[Appendix A: raw threat dump](#appendix-a-raw-threat-dump)

---

## 1. What this part covers and how to read it

The threat model goes deep where Part A does: accounts and admin rights, match results and cheat evidence, payments and ID checks, outside connections, plus network and hosting. That is where the pilot tournaments went wrong. What Part A leaves out (ticketing, predictions, sponsor dashboard, streams, ELO ranking, mobile app, AI anti-cheat, partners' own systems) is not analysed, because it is not designed and neither changes results nor moves money. Sections 2 to 6 explain the method, section 7 lists the 15 threats, sections 8 to 13 rate and treat them.

---

## 2. Method: STRIDE in five steps

**Why STRIDE and not PASTA.** PASTA (UcedaVélez and Morana 2015) is a seven-stage, risk-centric process that needs business-impact data and attack simulation. A seed-funded start-up with 3 to 5 developers does not have those yet. STRIDE (Kohnfelder and Garg 1999; Shostack 2014) fits a review of a documented design, and it is what the course taught. On its own STRIDE only sorts threats; it becomes a method with the rating and mitigation steps we add (Tarandach and Coles 2020).

**The process** follows the five steps of the workshop on 7 December:

1. **System overview.** Part A's C4 diagrams are our data flow diagram (section 3).
2. **Assets.** What must be protected, each assigned to exactly one element (section 3).
3. **Trust boundaries.** The flows F1 to F18 (section 3).
4. **Threat dump with STRIDE.** We took every flow and every data store through S, T, R, I, D and E (section 4), with the course's Elevation of Privilege (EoP) cards as the list of questions and three seed lists: the seven pilot incidents, Part A's hand-over items and the scenario's six threat goals. Threats came first, mitigations later: where Part A already protects a flow, the matrix still notes it ("A: ...").
5. **Clustering, rating, mitigations.** Similar candidates were merged into 15 threats (section 5), then rated, ranked and treated (sections 6 to 13).

**Threat statements** use one format: *[who] can [do what] to [component] through [path], so that [business harm].* Each had to pass the test from the EoP deck: would we take a bug, a feature request or a design change for it?

**How we used the EoP deck.** As a checklist, not as a game: there is no record of a team game session behind this model. We went through all 87 cards of the course deck (LogMeIn 2018 with the Privacy suit, based on Microsoft 2009, CC BY 3.0) and noted which threat each matching card supports. 70 applied; 17 did not fit the design (for example "default admin password", since nobody has a password with us). The cards are listed per threat in `threats.csv` and per suit in Appendix A.

**Inputs.** Part A at commit `e65e827`, the scenario, the Moodle brief, the team briefing and the course material. We checked product and partner claims that are new in this part on official pages (section 18); what we could not confirm is left out.

---

## 3. Steps 1 to 3: system, assets, trust boundaries

**Step 1: the data flow diagram is Part A's C4 model.** The C4 shapes carry what a data flow diagram needs: processes = containers and components (C1 to C13), data stores = cylinders (D1 to D4), external entities = people and partners (P, X), data flows = labelled arrows, trust boundaries = the coloured zones (red not trusted, orange partly trusted, green trusted). Diagram 2 is the main view; diagrams 3 (game result to payout, 14 steps) and 3b (ID and age check, 11 steps) are the dynamic data-flow views; diagrams 5 and 6 add the outside connections and the network.

**Step 2: assets** (each on exactly one element):

| Asset | Element | Why it matters |
|---|---|---|
| Official match results and referee decisions | D2 | Basis of brackets, prizes and arbitration |
| Cheat evidence (screenshots, program lists, replays) and the audit log | D3 | Proof in disputes; kept at least 6 months |
| Player, organizer and staff accounts (passkeys, security keys, passes) | C4 | Identity behind every action; the pilot takeover |
| Links between SwissArena accounts and game accounts | D1 | Decide who may play in a roster slot |
| ID-check status, date of birth, winners' tax details | D4 | Protection of minors, anti-money-laundering, tax above 1,000 CHF |
| Draft schedules before publication | D1 | Valuable to betting syndicates (pilot leak) |
| Each organizer's tournament data | D1 | Organizers must not see each other's data |
| API keys and CS2 signing keys (per match, per event day) | C9 | Whoever holds them speaks for Riot or for our match servers; C9 holds them and hands each server its key |
| Prize money and payout orders | C11 | 50,000 EUR series |
| Availability of running matches, above all finals | C13 | March 2024 DDoS |
| Competitive integrity and reputation | S1 | The business model itself |

**Step 3: flows that cross a trust boundary.** Checked against diagrams 1, 2, 3, 3b, 5 and 6. F9 and F10 stay inside the trusted zone but cross from the app subnets into the data subnets and into separate database rights (diagram 6, ADR-1, ADR-2); they are included because the data stores hold most of the assets.

| Flow | What crosses | Zones crossed | Where in Part A |
|---|---|---|---|
| F1 | Browsers of players, organizers, sponsors, spectators (P1, P2, P4, P5) → front door (C1) → web app (C2) and API calls with pass → access check (C8) | Not trusted → trusted | Diagrams 2 and 6 |
| F2 | Browser → login service (C4) at its own public address: passkey sign-in, account recovery (not designed yet), staff sign-in with security key | Not trusted → trusted | ADR-3, diagrams 2, 4, 6 |
| F3 | Login service (C4) ↔ game-account login (X3): linking a game account (Steam through our own OpenID 2.0 adapter; Riot and Battle.net with OpenID Connect / OAuth 2.0) | Trusted ↔ partly trusted | ADR-3, diagram 5 |
| F4 | Anti-cheat helper (C12) → front door (C1) → access check (C8) → anti-cheat module (C7): screenshots, program lists, heartbeat | Not trusted (player's PC) → trusted | Diagrams 2, 3 (step 1), 6; section 7 question 5 |
| F5 | Player's game client (P1) → CS2 match server (C13): game traffic, directly, not through the front door | Not trusted → trusted (AWS) or partly trusted (LAN venue) | Diagram 6, section 8 |
| F6 | Game connector (C9) → C13: signing key at server start; C13 → front door (C1) → C9: signed score and replay (AWS: key per match; LAN: key per event day plus the on-site referee's confirmation) | Game server network or venue network → platform | ADR-2, diagrams 3 (step 3b) and 6 |
| F7 | Riot (X1) → C9: result callback; C9 → X1: tournament codes, reading the match again | Partly trusted ↔ trusted | ADR-2, ADR-5, diagram 5 |
| F8 | C9 → Steam Web API (X2): ban check | Trusted → partly trusted | Diagram 5 |
| F9 | Match results (C6) → ledger (D2): new entries; C6, C7 and the audit log (C8) → evidence vault (D3): write-once copies | App subnets → data subnets and vault (inside trusted) | ADR-2, diagrams 2, 3, 4 |
| F10 | Tournaments (C5) and access check (C8) ↔ main database (D1): tenant data, roles and scopes, game-account links, draft schedules, ID flag | App subnets → data subnets (inside trusted) | ADR-3, ADR-5, diagrams 2, 3b, 4 |
| F11 | Staff (P3) → staff console (C3) → front door (C1) → access check (C8): decisions, disqualifications, approvals, role changes | Staff laptops (outside Part A's scope) → platform | ADR-3, role table, diagrams 4 and 6 |
| F12 | C5 → C11: "start ID check" (player reference only); C11 → C5: "passed: yes / no" | Platform account → payments account | ADR-4, diagrams 2 and 3b |
| F13 | C6 → C11: final standings (read-only); staff console → core app → C11: finance approvals (C11 checks the officer's own pass) | Platform account → payments account | ADR-1, diagrams 2 (note) and 3 |
| F14 | C11 → payment and ID partner (X4): ID checks, payout orders; X4 → C11: check results, confirmations (mutual TLS, signed, fixed IP addresses) | Trusted ↔ partly trusted | ADR-4, diagrams 3, 3b, 5 |
| F15 | C5 → partner feed (C10) → betting partner (X5): published schedules and results (mutual TLS, API key, fixed IP address) | Trusted → partly trusted | ADR-5, diagram 5 |
| F16 | C5 → email service (X6) → players' inboxes: reminders (match time, opponent) | Trusted → partly trusted → not trusted | Diagram 5 |
| F17 | Engineers and operators → AWS accounts: deployments, database access. *Not drawn in Part A;* diagram 6 only says that production admins cannot change the log and backup account. Our assumption, see section 16 | Staff → AWS control plane | Section 2 (team size), diagram 6 |
| F18 | Player (P1) → X4's own page: ID, selfie, bank details, never through SwissArena | Not trusted → partly trusted (outside our platform) | Diagram 3b (step 6) |

---

## 4. Step 4: STRIDE pass

Every flow and every data store was taken through the six STRIDE categories. **Txx** = a threat in the register; **A:** = considered, covered by Part A's design (with the reference); **n/a:** = does not apply (with the reason). No cell is empty; `python -m partb.check` checks this.

<!-- coverage:start -->
| Flow / store | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| F1 browsers → C1 → C2, C8 | A: pass checked by C8 on every request (ADR-3) | A: core app checks everything C2 sends (diagram 2) | A: every change in the audit log (ADR-3) | T14, T10 | A: front door, cache, Shield Standard (ADR-1) | T10 |
| F2 browser → C4 | T01 | A: passkey signs each sign-in (ADR-3) | T01 (recovery steps not recorded in the design) | T01 (account enumeration) | T12 | A: separate staff pool, invite only (ADR-3) |
| F3 C4 ↔ X3 | T02 | T02 (non-canonical game-account IDs) | A: links logged as changes (ADR-3) | A: account ID and name only, never a password (diagram 5) | A: sign-in works without X3 (diagram 5) | T02 |
| F4 C12 → C1 → C8 → C7 | T03 | T03 | T13 | T14 | T12 | A: upload checked by C8 like any request (diagram 2) |
| F5 P1 → C13 | T02 | T03 | A: server-side CS2 replay (ADR-2) | T11 (address known to every player) | T11 | n/a: the game server grants no platform rights |
| F6 C9 ↔ C13 | A: per-match key on AWS (ADR-2); T04 at LAN | T04 | T04 (day key shared by a server's matches) | n/a: the score is published anyway | A: LAN servers keep results until online; manual entry (ADR-2, diagram 6) | A: results only from servers C9 started (ADR-5) |
| F7 X1 ↔ C9 | T07 | A: result read again from Riot (ADR-2) | A: one ledger entry per step (ADR-2) | A: API key in Secrets Manager (ADR-5) | T12 | A: callback only for codes we created (ADR-5) |
| F8 C9 → X2 | A: HTTPS and API key (diagram 5) | n/a: read-only ban data | n/a: no action to deny | A: API key in Secrets Manager (diagram 5) | A: registration goes on, check repeats (diagram 5) | n/a: read-only call |
| F9 C6, C7, C8 → D2, D3 | A: own database user per module (ADR-1) | A: insert-only user, vault copies (ADR-2); T13 before storage | T13 | A: no internet, private access (diagram 6) | T12 (junk in write-once storage) | T09 |
| F10 C5, C8 ↔ D1 | A: own database rights per module (ADR-1) | T15, T08 | A: every change audited (ADR-3); T05 (shared logins) | T05, T10 | A: standby copy and backups (diagram 6) | T10, T09 |
| F11 P3 → C3 → C8 | T06 | T06 (script in player-written text) | A: decisions signed with the referee's name (ADR-2, ADR-3); T06 | T05 (referees see drafts) | A: front door (ADR-1) | T09, T06 |
| F12 C5 ↔ C11 | T08 | T08 | A: C11 keeps its own record (ADR-4) | A: player reference and yes / no only (diagram 3b) | T12 | T12 (checks for other players) |
| F13 C6, C3 → C11 | T06 (relayed pass) | A: amounts checked against the ledger (diagram 5) | T06 | n/a: standings are public results | A: payouts are not urgent (ADR-4) | T06 |
| F14 C11 ↔ X4 | T07 | T07 (replay) | A: signed messages both ways (diagram 5) | A: mutual TLS, reference and result only (ADR-4) | A: checks and payouts wait (diagram 5); T12 (cost) | A: only checks C11 opened (diagram 3b step 7) |
| F15 C5 → C10 → X5 | A: mutual TLS, API key, fixed IP (ADR-5) | A: numbered, logged messages (ADR-5) | A: numbered, logged messages (ADR-5) | A: published data only (ADR-5); the leak path is T05 | A: partner catches up from history (diagram 5) | A: partner cannot ask for anything (ADR-5) |
| F16 C5 → X6 → inboxes | A: SPF, DKIM, DMARC on our domain (diagram 5) | n/a: same information in the web app | n/a: reminders carry no decisions | T05 (reminders before publication) | A: queue; information in the web app (diagram 5) | n/a: an email grants no rights |
| F17 engineers → AWS | T09 | T09 | A: AWS activity logs copied to the log account (diagram 6) | T09 | A: backups in the log and backup account (diagram 6) | T09 |
| F18 P1 → X4 page | T08 (an adult's ID for a younger player) | A: the partner's check (ADR-4) | A: the partner signs its result (diagram 3b) | A: never passes through SwissArena (diagram 3b) | A: checks wait (diagram 5) | n/a: grants no rights with us |
| D1 main database | A: own database rights per module (ADR-1) | T08 (ID flag), T09 (roles) | A: audit log (ADR-3) | T10, T05 | A: standby and point-in-time backups (diagram 6) | T09, T10 |
| D2 results ledger | A: own database, own rights (diagram 6) | A: chain plus vault copies (ADR-2); T04 (false LAN entry) | A: entries signed with the referee's name (ADR-2) | n/a: results are public | A: same setup as D1 (diagram 6) | T09 |
| D3 evidence vault | A: reached only privately (diagram 6) | A: Object Lock, compliance mode (ADR-2); T13 before storage | T13 | T14 | T12 | A: nobody can delete early, not even the root user (ADR-2) |
| D4 payout database | A: own AWS account (ADR-1) | T07 (status from forged messages) | A: payout points to its ledger entry (diagram 3) | A: encrypted, no ID copies or bank details (ADR-4) | A: payouts are not urgent (ADR-4) | T06 (approval through a relayed pass) |
<!-- coverage:end -->

**What the pass produced.** 58 raw candidates (R01 to R58, Appendix A). 15 were kept as threats, 28 were merged into one of them (same entry point, same fix), and 15 were dropped with a reason: covered by Part A (R48, an edited ledger entry shows up against the vault copies), outside our system (R37, a DDoS on a player's home connection), or a legal or business risk instead of a STRIDE threat (R55 match-fixing, R57 Riot's betting policy; both in section 15). The matrix found every kept threat. The seed lists added R55 to R57 and the pilot evidence behind several likelihood ratings.

---

## 5. Step 5: clusters

| Cluster | Threats | Dominant STRIDE | What ties them together |
|---|---|---|---|
| Identity and accounts | T01, T02, T08 | S | Who is really behind an account or a roster slot |
| Match integrity and evidence | T03, T04, T13 | T, R | Whether a result and its evidence can be trusted and proved |
| Insiders and staff power | T05, T06, T09, T15 | E, I | People with legitimate access who leak, misuse or slip |
| Partner doors, quotas and money | T07, T12 | S, D | The incoming partner messages and the entry points we pay for |
| Availability of live matches | T11 | D | Running matches, above all finals |
| Personal data and tenant isolation | T10, T14 | I | Data that leaves its owner or its organizer |

**Which STRIDE category dominates?** (reflection question from the workshop) Spoofing, with four of the 15 threats. That fits a platform whose value is "the right person played and the result is real". Repudiation is almost gone: Part A's ledger and vault cover it, and only the short stretch before evidence reaches the vault is left (T13).

---

## 6. Rating scales

**Likelihood** (for the first international series and the next 12 months, with Part A's design as it is now):

- **High (3):** it already happened in a pilot, or it needs only cheap tools or low skill and someone has a clear motive (prize money, betting, rank), and the entry point is reachable from the internet or by every player.
- **Medium (2):** plausible, but it needs specific skill, an insider position, or several conditions at once; Part A's design covers part of it.
- **Low (1):** it needs rare conditions (stolen partner keys, two colluding staff members, physical access at a LAN event) and Part A's controls cover most of it.

**Impact** (worst realistic case for SwissArena):

- **High (3):** any of: loss or liability above about 10,000 CHF; a wrong or unprovable result in a prize match; personal data of many players or of any minors exposed; a final unavailable for more than 30 minutes; a breach of anti-money-laundering, gambling or data-protection duties.
- **Medium (2):** loss of 1,000 to 10,000 CHF; one match or tournament disrupted but recoverable (pause, replay, reschedule); limited personal data of a few people; visible damage in the community.
- **Low (1):** below 1,000 CHF, quickly fixed, no personal data, no lasting effect.

**Score** = likelihood x impact (1 to 9). **Bands:** 6 to 9 **High** (act before the first international series), 3 to 4 **Medium** (plan within the next months), 1 to 2 **Low** (accept and monitor).

**Ranking rule.** Ties are frequent on a 3x3 scale, so we rank by score first; then by likelihood, because a threat that already happened in a pilot is proven while the others are predictions; then by exposure, meaning how many potential attackers can reach the entry point. This matches the course slides, which name impact, exploitability and exposure as the criteria. The money limits (1,000 and 10,000 CHF) are our choice, oriented on the 1,000 CHF tax mark and the 2,000 CHF pilot case.

---

## 7. Threat inventory

Summary of `threats.csv` (L = likelihood, I = impact). The full reasons for every rating are in that file.

<!-- inventory:start -->
| Rank | ID | Threat | STRIDE | Components | Agent | L | I | Score | Band |
|---|---|---|---|---|---|---|---|---|---|
| 1 | T01 | Account takeover through recovery | S (E) | P1 C2 C4 | external | 3 | 3 | 9 | High |
| 2 | T03 | Cheating hidden from the helper | T (S) | P1 C12 C7 C13 | external | 3 | 3 | 9 | High |
| 3 | T11 | DDoS on the server of a CS2 final | D | P1 C13 | external | 3 | 2 | 6 | High |
| 4 | T05 | Draft schedules leak to bettors | I (R) | P2 P3 C5 D1 X6 | insider | 3 | 2 | 6 | High |
| 5 | T14 | Players' personal data exposed | I | P5 C2 D1 C12 D3 | external, accidental | 2 | 3 | 6 | High |
| 6 | T02 | Wrong game account in a roster slot | S (E) | P1 C4 X3 C9 C13 X1 | external | 2 | 3 | 6 | High |
| 7 | T12 | Quota and cost exhaustion | D (E) | C4 C5 C11 X4 C7 D3 C9 X1 | external, accidental | 2 | 2 | 4 | Medium |
| 8 | T08 | A minor plays prize matches | S (T) | P1 C5 D1 C11 X4 | external, insider | 2 | 2 | 4 | Medium |
| 9 | T13 | Player repudiates cheat evidence | R (T) | P1 C12 C7 C6 D3 | external, accidental | 2 | 2 | 4 | Medium |
| 10 | T10 | Organizer sees another's data | I (E) | P2 C2 C8 C5 D1 | accidental, external | 2 | 2 | 4 | Medium |
| 11 | T06 | Hijacked or misused staff session | E (S) | P3 C3 C8 C11 | external, insider | 2 | 2 | 4 | Medium |
| 12 | T04 | Forged LAN result with a copied key | T (S) | C13 C9 C6 | insider | 1 | 3 | 3 | Medium |
| 13 | T09 | Insiders bypass second-person rules | E (R) | C3 C8 D1 C12 | insider | 1 | 3 | 3 | Medium |
| 14 | T15 | Wrong bulk change to a bracket | T | P2 C5 D1 | accidental | 2 | 1 | 2 | Low |
| 15 | T07 | Forged or replayed partner messages | S (T) | X1 C9 X4 C11 D4 | external | 1 | 2 | 2 | Low |
<!-- inventory:end -->

All six STRIDE letters appear as a primary category, and external, insider and accidental agents all appear. The agent names follow Erl and Barceló Monroy ch. 7.

### T01 Account takeover through recovery · S (E) · 3 x 3 = 9, High

An attacker who controls a player's email account can claim a lost phone, recover the account at the login service (C4) if recovery falls back to a code by email, and register a new passkey, so that they play prize tournaments under a top player's name. Flow F2.

- **Part A today:** passkeys cannot be phished (ADR-3) and prize money goes only to the ID-checked person (ADR-4). The recovery path itself is not designed; ADR-3 only says it must be slow and checked by a person.
- **Likelihood 3:** it happened in a pilot, and Part A expects players to reuse passwords and fall for phishing.
- **Impact 3:** a wrong result in a prize match. The money is safe, fair play is not.

### T02 Wrong game account in a roster slot · S (E) · 2 x 3 = 6, High

A player, for example one banned for cheating, can link a star's Steam account before its owner does, slip a forged answer past our own Steam adapter (C4), or join the match (C13, or the LoL lobby through X1) with an account that is not on the roster, so that someone we never checked plays. Flows F3, F5, F7.

- **Part A today:** one game account per SwissArena account, every answer checked with the provider (ADR-3, diagram 5), server address only for checked-in players (diagram 6).
- **Likelihood 2:** it needs a bug in the adapter (Part A: "extra code to secure") or the open gap that nothing checks who enters a running match.
- **Impact 3:** a banned player can win a prize match.

### T03 Cheating hidden from the helper · T (S) · 3 x 3 = 9, High

A player can run cheats in a virtual machine or on a second device, or use a patched helper (C12) that sends old screenshots, a clean program list and a steady heartbeat to C7, so that they win prize matches unfairly. Flows F4, F5.

- **Part A today:** detection of virtual machines and known cheats, "not monitored" flag when the heartbeat stops, replays and referee review as the backstop (sections 7 and 8).
- **Likelihood 3:** it happened in a pilot, the helper runs on a PC the cheater controls, and every player can try.
- **Impact 3:** a cheater can win the series, which breaks the platform's core promise.

### T04 Forged LAN result with a copied key · T (S) · 1 x 3 = 3, Medium

Someone with physical access at a LAN venue can copy the day's signing key from a match server (C13) and send a false signed score to C9, so that a forged result enters the ledger if the on-site referee confirms it without looking. Flow F6.

- **Part A today:** keys valid for one event day, confirmation by the on-site referee, "LAN" mark in the ledger, replay in the vault (ADR-2).
- **Likelihood 1:** it needs physical access, skill and a careless or colluding referee at the same time. Part A's controls work here.
- **Impact 3:** a wrong result in a prize match. We assume that LAN events are mostly late stages.

### T05 Draft schedules leak to bettors · I (R) · 3 x 2 = 6, High

A member of an organizer's team, a volunteer or an assigned referee can read draft schedules in C5 (D1), or get them early through a reminder email (X6), and pass them to a betting syndicate, so that it bets with inside knowledge or approaches players. Flows F10, F11, F16.

- **Part A today:** drafts only for that tournament's organizers and referees, every view logged (ADR-5). That makes a leak "traceable, not impossible". Part A does not say whether reminders can go out before publication.
- **Likelihood 3:** suspected in a pilot, and normal access is enough.
- **Impact 2:** it damages trust and helps match-fixing, but one leak changes no result by itself.

### T06 Hijacked or misused staff session · E (S) · 2 x 2 = 4, Medium

Malware on a staff laptop, a script hidden in player-written text that runs in the staff console (C3), or a compromised core app passing on a finance officer's pass to C11 can act with that person's rights, so that a rival team is disqualified or a payout up to 1,000 CHF is approved. One dishonest referee can use the same gap. Flows F11, F13.

- **Part A today:** security keys, 15-minute passes, C11 checks the officer's pass itself, a second officer above 1,000 CHF, audit log (ADR-1, ADR-3).
- **Likelihood 2:** it needs an infected laptop or a script flaw. After that a valid pass is enough, because a security key protects the sign-in, not the session.
- **Impact 2:** one wrong decision or payout, which can be corrected.

### T07 Forged or replayed partner messages · S (T) · 1 x 2 = 2, Low

Someone with a stolen partner key, or with an old signed message, can send a fake Riot result to C9 or a fake "check passed" or "payment confirmed" to C11, so that a wrong result or status is recorded. Flows F7, F14.

- **Part A today:** C9 reads every result again from Riot (ADR-2). C11 accepts only signed messages over mutual TLS, only for checks it opened itself, and compares amounts with the ledger (diagrams 3b and 5).
- **Likelihood 1:** it needs a stolen key or a replay that gets past all of these checks.
- **Impact 2:** one payout or tournament is disrupted; the partner still pays only checked players.

### T08 A minor plays prize matches · S (T) · 2 x 2 = 4, Medium

A player under 18 can use an adult's checked account, play a big qualifier where the check waits until the prize stage, or profit from an insider who changes the yes/no flag in D1, so that a minor competes for prize money against the rules. Flows F12, F18.

- **Part A today:** the partner checks ID and age before the first prize match, and C11 checks its own record again before paying (ADR-4). This already fixes most of the pilot case.
- **Likelihood 2:** sharing an account is easy, but it needs a willing adult; the flag needs an insider.
- **Impact 2:** it breaks the rules for minors (Part 1.3) and can void one tournament's results. The money is protected.

### T09 Insiders bypass second-person rules · E (R) · 1 x 3 = 3, Medium

Two platform admins can grant a staff role together (C3, C8), or an engineer with production access can change C8's rules, write to the roles table in D1 or ship a changed helper (C12), so that every second-person rule is bypassed. Flows F11, F17.

- **Part A today:** second admin, alert and audit log for role grants (ADR-3); AWS logs in an account that production admins cannot change (diagram 6). There is no rule for engineers' production access.
- **Likelihood 1:** it needs two colluding admins or one dishonest engineer in a very small team.
- **Impact 3:** whoever can change the rules can get around all of them (NIST SP 800-207 section 5.1).

### T10 Organizer sees another's data · I (E) · 2 x 2 = 4, Medium

A developer mistake, such as a query that runs as the table owner or a missing scope check, can let an organizer read another organizer's tournaments, players or drafts in D1 through the web app (C2), so that organizers stop trusting the platform. Flows F1, F10.

- **Part A today:** row-level security per organizer plus the scope check in C8 (ADR-3). But PostgreSQL lets table owners bypass row-level security unless it is forced.
- **Likelihood 2:** broken access control is A01 in the OWASP Top 10, and one mistake in one module is enough.
- **Impact 2:** data of one or a few organizers, with limited personal data.

### T11 DDoS on the server of a CS2 final · D · 3 x 2 = 6, High

A player, or anyone they give the address to, can hire a DDoS service against the match server (C13), which is not behind the front door, so that the final stops as in March 2024, and the attack can follow the match to its new server. Flow F5.

- **Part A today:** game servers apart from the website, address only for checked-in players, pause and move to a new server (diagram 6). Section 8 says openly that "we cannot prevent it".
- **Likelihood 3:** a CS2 final was already hit by a DDoS in a pilot, such services are cheap, and every player in the match knows the address.
- **Impact 2:** thanks to the move it is a pause, not a cancelled final.

### T12 Quota and cost exhaustion · D (E) · 2 x 2 = 4, Medium

A troll with many accounts can flood the login service (C4), start ID checks that cost a few francs each (C5 → C11 → X4) and fill the write-once vault (D3) with junk, and a 5,000-player qualifier can use up Riot's 20 requests per second (C9), so that real players miss check-in and SwissArena pays for nothing. Flows F2, F4, F7, F12.

- **Part A today:** one check per player (ADR-4), queue and cache in C9 (ADR-5), rate limits at the front door. The login service has its own address outside it (diagram 6).
- **Likelihood 2:** the attack needs scripting; the Riot limit can be reached by normal load.
- **Impact 2:** one check-in disrupted, plus low thousands of CHF (our estimate: a few francs times hundreds to a few thousand fake accounts).

### T13 Player repudiates cheat evidence · R (T) · 2 x 2 = 4, Medium

A sanctioned player can claim that SwissArena faked the screenshots, because evidence gets its fingerprint when it is stored in D3 (diagram 3 step 2) and not when the helper (C12) captures it, so that we cannot prove where and when it was taken and lose the dispute. Flows F4, F9.

- **Part A today:** write-once storage, signed referee decisions, replays from our own servers, no automatic bans (ADR-2).
- **Likelihood 2:** Part A expects some players to dispute every match they lose, and the gap is easy to point at.
- **Impact 2:** one sanction or arbitration lost, not a platform-wide problem.

### T14 Players' personal data exposed · I · 2 x 3 = 6, High

Harassers or scrapers can collect names, teams and linked game accounts from public pages (C2), and the helper (C12) collects screenshots and program lists that can show more than the game and must stay in the vault (D3) for at least 6 months, so that young players are doxxed and we hold more data than we need. Flows F1, F4.

- **Part A today:** no ID copies or bank details (ADR-4), retention set in Part 1.3 (184 days). Part A does not say which profile fields are public, and data in the vault cannot be deleted early (ADR-2).
- **Likelihood 2:** scraping needs no skill and the scenario names doxxing, but this is a design gap, not a proven leak.
- **Impact 3:** personal data of many players, some of them minors.

### T15 Wrong bulk change to a bracket · T · 2 x 1 = 2, Low

An organizer under time pressure can make a wrong bulk change to a running bracket in C5 (D1), such as a wrong re-seed, so that matches start with the wrong pairings and the tournament is delayed. Flow F10.

- **Part A today:** nothing is hard-deleted, brackets can be restored, and changes after the start need a referee's OK (ADR-3). This already fixes the pilot case of the deleted bracket.
- **Likelihood 2:** Part A expects mistakes under time pressure.
- **Impact 1:** a short delay.

---

## 8. Risk matrix

![Diagram 7: risk matrix](images/07-risk-matrix.png)

**Diagram 7. Risk matrix, now and after mitigation.** The left grid places the 15 threats by likelihood and impact with Part A's design as it is: six are High, seven Medium, two Low. The right grid shows the residual risk after the recommended mitigations: only T03 (cheating hidden from the helper) stays High, because without kernel access no online control fully reaches it, so management must accept it knowingly or move decisive stages to LAN.

**Priorities.** Ranks 1 to 6 (High) need action before the first international series; ranks 1 to 5 are the top 5 for the executive summary. Where score and likelihood are equal, exposure decides: anyone on the internet can try T01, only players can try T03; anyone who learns a server address can start T11, T05 needs an insider; public pages (T14) are easier to reach than a roster slot (T02). The Medium threats follow the same rule, from internet-facing entry points (T12) down to a few admins and engineers (T09).

---

## 9. Where the threats hit

![Diagram 8: threat map](images/08-threat-map.png)

**Diagram 8. Threat map.** Part A's component diagram, unchanged, with a badge for every threat on the part it hits, coloured by its risk band now. The badges gather where identity, money and data meet: the main database (D1, six threats), the tournament module (C5, five) and the edges of the platform (login service, game connector, payout service, match servers and the anti-cheat helper on the player's PC). The email service (X6) is not part of diagram 2, so T05's reminder path is named in the note.

---

## 10. Attack chains

Threats rarely come alone (Erl and Barceló Monroy ch. 7). Three chains show how they combine:

**Chain 1: playing under a star's name**
1. The attacker phishes the player's email account (outside our system).
2. They claim a lost phone and recover the SwissArena account, if recovery falls back to an email code (T01, C4).
3. They link a game account they control, or use the victim's (T02, C4 ↔ X3).
4. They check in to a prize tournament (C5) and win or throw matches, maybe for a syndicate that bought the draft schedule (T05).

*Today* the chain only breaks at the money: C11 pays the ID-checked owner (ADR-4), so the prize is safe but the results are not. *With the mitigations* it breaks at step 2, and the 72-hour cool-down blocks steps 3 and 4.

**Chain 2: fixing a match**
1. A volunteer in an organizer's team sells draft schedules (T05, D1).
2. A syndicate approaches players and a team loses on purpose (fraud outside STRIDE).
3. The result is technically valid and is chained in the ledger (D2).

Part A's ledger proves that a result was not changed, not that it was played honestly. Only reports of unusual bets from X5, compared with the view log in D3, can connect the leak to the match. A suspicion is reported at once to Gespa, and for CS2 also to Valve (Part 1.3). This is where STRIDE ends (section 15).

**Chain 3: from a staff laptop to a disqualification and a payout**
1. Malware on a referee's laptop (outside Part A's scope) steals the session (T06, C3).
2. The attacker disqualifies the rival team with one referee's rights (C3 → C8).
3. The accomplice team moves up in the final standings (C6, D2).
4. With a stolen finance session as well, a payout up to 1,000 CHF needs only one officer (C11).

*Today* the audit log (D3) only shows this afterwards. *With the mitigations* steps 2 and 4 fail, because the security key has to sign that exact disqualification and that exact payout.

---

## 11. Mitigations for the High threats

"Components changed" uses Part A's IDs only; what we ask Part A to change is in section 16.

### T01 Account takeover through recovery (residual 1 x 3 = 3, owner: head of platform)

- **Prevent:** at sign-up every player registers a second passkey or saves one-time recovery codes, and recovery uses those. If both are lost, a person checks the request and the player passes the ID-and-selfie check at the partner (X4) again. For 72 hours after a recovery the account cannot check in to prize tournaments or change its linked game accounts.
- **Detect:** C4 notifies every registered device and the old email address (NIST SP 800-63B-4 section 4.6 requires such notifications). C8 alerts the referees when recovery, link change and prize check-in come close together.
- **Respond:** freeze the account, return it to its owner, review the matches played in that window.
- **Components changed:** C4, C8, C11 and X4 (new check), C5 and X6 (notifications).
- **Trade-off:** a few francs per new check, more support work, and a player who loses the phone just before a match may miss it.
- **Residual:** an attacker with the victim's ID documents, or one who talks support into a shortcut.

### T03 Cheating hidden from the helper (residual 2 x 3 = 6, owner: CEO with head of competition)

- **Prevent:** the decisive stages of the series (for example playoffs and final) are played at LAN or with proctoring. The helper (C12) signs each upload with a per-match key from C7 and answers random challenges, so old recordings fail. A patched helper can still copy that key, so this raises the bar but does not close the gap.
- **Detect:** referees review the server-side CS2 replays from C13 for every flagged match and for random prize matches; C7 compares helper data with server events. For LoL the server-side record is Riot's match data.
- **Respond:** the dispute process. Sanctions only after two referees have reviewed the case, never automatically, and a virtual-machine signal alone is no proof.
- **Components changed:** C12, C7, C13, C6, C3.
- **Trade-off:** LAN or proctoring costs money and privacy (cameras, minors), and every replay costs referee time.
- **Residual:** stays **High for online stages**. Without kernel access, which the client rules out, a skilled cheater can still hide. Management accepts this knowingly or moves more stages to LAN.

### T11 DDoS on the server of a CS2 final (residual 2 x 2 = 4, owner: CEO)

- **Prevent:** players connect to a static anycast address on the AWS edge network instead of the server's own address, and the edge forwards the traffic. AWS Global Accelerator offers this with EC2 servers as endpoints, for UDP and in the Zurich region. A leaked address then points to the edge, and a move to another server needs no new address. Every final gets a hot-standby server.
- **Detect:** network alarms on the game server network; the referee watches the connection quality.
- **Respond:** pause, switch to the standby server, status page.
- **Decision:** no AWS Shield Advanced (USD 3,000 per month, ADR-1). The free Shield Standard already protects a *standard* accelerator against all known network and transport layer attacks, the layers game traffic uses. Review after the first series, with the logs of the March 2024 attack.
- **Components changed:** C13 and its network (diagram 6).
- **Trade-off:** about 18 USD per month for each entry point plus 0.015 USD per GB of traffic within Europe, possibly some extra latency, and one standby server per final.
- **Residual:** a very large attack on the entry point, or attacks on the players' home connections.

### T05 Draft schedules leak to bettors (residual 2 x 2 = 4, owner: CEO)

- **Prevent:** publish as soon as a schedule is fixed; show drafts only to the organizer staff assigned to that tournament, and to referees only their own matches; send reminders only after publication; give every viewer a slightly different draft (order or wording), so a leaked copy points to its source; add a confidentiality clause to organizer and volunteer agreements; ban staff, players and teams from betting on SwissArena tournaments.
- **Detect:** the betting contract asks X5 to report unusual bets on our matches, and we compare those reports with the view log in D3.
- **Respond:** revoke access, sanction under the agreement, inform the betting partner; report suspected match-fixing at once to the gambling authority Gespa, and for CS2 also to Valve (Part 1.3).
- **Components changed:** C5, C8, D1, X6; C10 only for the contract, no new data flow.
- **Trade-off:** less flexibility for organizers, some extra code, contract work.
- **Residual:** a phone photo of the screen, or someone simply telling.

### T14 Players' personal data exposed (residual 1 x 3 = 3, owner: CEO)

- **Prevent:** only nickname and team are public by default. Adults can opt in to show more, minors cannot. The helper captures only the game window and the program information it needs. Each piece of evidence gets the shortest end date the rules allow (6 months, longer only for open disputes; Part 1.3). C1 limits requests to public pages.
- **Detect:** alerts on scraping patterns at C1.
- **Respond:** takedown requests and a written data-breach process (legal duties in Part 1.3).
- **Components changed:** C2, D1, C12, C7, D3, C1.
- **Trade-off:** less visible profiles for sponsors, less context in screenshots for referees.
- **Residual:** what players publish elsewhere, and evidence kept for open disputes.

### T02 Wrong game account in a roster slot (residual 1 x 3 = 3, owner: head of competition)

- **Prevent:** the Steam adapter uses a maintained library and checks every answer as OpenID 2.0 section 11 requires (return address, discovered information, nonce, signature). C4 stores one standard ID per game account. C13 admits only the linked accounts of the checked-in roster, which C5 sends through C9 at server start. Unlinking and relinking triggers a cool-down and a staff alert.
- **Detect:** after each LoL game C9 compares the players in Riot's match data with the roster; a mismatch marks the result "disputed". This backs up Riot's own limit: a tournament code can carry a list of allowed players (`allowedParticipants`), which C9 fills from the roster. Riot checks the list for the lobby as a whole, not per team.
- **Respond:** referee review, forfeit under the organizer's rules.
- **Components changed:** C4, C5, C9, C13, C6.
- **Trade-off:** little money, some development work, and substitutes must be registered before check-in.
- **Residual:** the owner signs in and a better friend plays. Nobody can see that online (section 15).

---

## 12. Mitigations for Medium and Low threats

| ID | Mitigation (prevent / detect / respond) | Components changed | Residual (L x I) | Owner |
|---|---|---|---|---|
| T12 | Prevent: an AWS WAF web ACL on the Cognito user pool with rate limits per address (AWS supports one web ACL per user pool, in every Cognito plan); the ID check starts once per player, only at the first prize check-in and only for the signed-in player; upload size and rate limits per match in C7; C9 keeps part of the Riot limit for running matches and queues the rest. Detect: daily budget alert on ID checks. Respond: block the accounts, pause new checks. | C4, C5, C11, C7, C9 | 1 x 2 = 2 | Head of platform |
| T08 | Prevent: no prize-stage exception for the international series; check-in asks C11 directly, the flag in D1 is only a copy; the age rule from Part 1.3. Detect: at LAN events the player shows ID at the venue. Respond: disqualify, withhold the prize. | C5, C11, D1, C3 | 1 x 2 = 2 | CEO |
| T13 | Prevent: the helper signs each item at capture with the per-match key (see T03); its fingerprint goes into D2 and D3 on arrival, before processing; originals are never changed, analyses are stored next to them. Detect: every referee decision names the fingerprints it relied on. Respond: the server-side CS2 replay is the main evidence in a dispute. | C12, C7, C6, D2, D3 | 1 x 2 = 2 | Head of competition |
| T10 | Prevent: `ALTER TABLE ... FORCE ROW LEVEL SECURITY` on every tenant table; the app connects as a role that is neither the table owner nor BYPASSRLS. Detect: automated tests in the build try to read another organizer's data. Respond: the scope check in C8 stays as a second line; audit log shows what was read. | D1, C8, C5 | 1 x 2 = 2 | Head of platform |
| T06 | Prevent: transaction signing: for payouts and disqualifications the staff member signs that exact action (payout ID and amount, or match and team) with their security key, and C11 (payouts) or C8 (disqualifications) checks the signature with public keys it holds itself, so a stolen pass or a compromised core app cannot approve anything; a second referee confirms disqualifications in prize tournaments; player-written text is escaped and C3 runs with a strict content security policy; managed laptops for finance officers. Detect: alert on approvals outside working patterns. Respond: revoke the staff account, reverse through the audit log. | C3, C8, C11, P3 | 1 x 2 = 2 | Head of platform |
| T04 | Prevent: the referee confirms the LAN score only after comparing it with the server's own scoreboard and the replay; each venue server gets its own day key, kept only on that server and revoked after the event day; the organizer records who had physical access. Detect: replay review for disputed LAN results. Respond: overturn by two referees (ADR-3). | C13, C9, C3, C6 | 1 x 2 = 2 | Head of competition |
| T09 | Prevent: no standing production access: engineers get access per task, approved by a second person and time-limited; C8's rules, the roles table and helper releases change only through reviewed code (two people, policy as code), and helper releases are signed. Detect: access sessions logged in the log and backup account; alert on any direct write to the roles table. Respond: revoke access, restore from the log account's backups. | C8, D1, C3, C12 | 1 x 2 = 2 | CEO |
| T15 | Accepted: archive and restore and the referee's OK after the start already cover it (ADR-3). Referees watch for it on match day. | C5, C8 (no change) | 2 x 1 = 2 | Head of competition |
| T07 | Prevent: every partner message carries the player reference, a unique message ID and a time; C11 rejects duplicates and old messages; the partner's signing key is pinned in C11 and rotated by contract; C9 never accepts a Riot result it could not read again. Detect: alert on rejected messages. Respond: ask the partner to confirm by its own channel. | C11, D4, X4, C9 | 1 x 2 = 2 | Finance lead |

---

## 13. Residual risk and who accepts it

| Threat | Residual L x I | What remains | Owner |
|---|---|---|---|
| T01 | 1 x 3 = 3 | Attacker with the victim's ID documents; social engineering of support | Head of platform |
| T02 | 1 x 3 = 3 | Consenting account sharing at home | Head of competition |
| T03 | **2 x 3 = 6 (High)** | Skilled cheaters in online stages without kernel access | CEO with head of competition |
| T04 | 1 x 2 = 2 | Venue insider plus a careless referee | Head of competition |
| T05 | 2 x 2 = 4 | Phone photos and verbal leaks | CEO |
| T06 | 1 x 2 = 2 | A staff member tricked into signing a real but unwanted action | Head of platform |
| T07 | 1 x 2 = 2 | A stolen partner key used before rotation | Finance lead |
| T08 | 1 x 2 = 2 | An adult's account used by a minor in online play | CEO |
| T09 | 1 x 2 = 2 | Two colluding admins, now detected quickly | CEO |
| T10 | 1 x 2 = 2 | A mistake that passes review and tests | Head of platform |
| T11 | 2 x 2 = 4 | Large attacks on the entry point; attacks on players' home connections | CEO |
| T12 | 1 x 2 = 2 | Large botnets; Riot changing its limits | Head of platform |
| T13 | 1 x 2 = 2 | Disputes about what the evidence means, not where it came from | Head of competition |
| T14 | 1 x 3 = 3 | Data players publish elsewhere; evidence kept for open disputes | CEO |
| T15 | 2 x 1 = 2 | Short delays on match day | Head of competition |

*Assumption:* the roles CEO, head of platform (technical lead), head of competition (lead referee) and finance lead are our assumption; the scenario does not name SwissArena's roles. The owner accepts the residual risk and decides on the budget for its mitigation.

---

## 14. Top 5 risks for the executive summary

By the ranking rule: **T01** account takeover, **T03** hidden cheating, **T11** DDoS on a final, **T05** schedule leaks to betting syndicates, **T14** exposure of young players' data. The plain-language version with business impact and next steps for Member C is in [top5-for-executive-summary.md](top5-for-executive-summary.md). Good news for the summary: two of the seven pilot cases, the 16-year-old with a fake ID and the deleted bracket, are already largely fixed by Part A's design (T08, T15).

---

## 15. Limitations of STRIDE and of our assumptions

- **Structure, not completeness.** STRIDE gives structure, not a guarantee that we found everything. The categories also overlap, so some threats have a second letter.
- **Privacy.** STRIDE covers over-collection, linkability and retention badly. We added the EoP Privacy suit, which led to T14 and the legal items in Part 1.3 (R54). LINDDUN would be the proper method for more depth.
- **Fraud by legitimate users.** Match-fixing (R55, chain 2), sharing an account by agreement (T02) and smurfing have no STRIDE box, because the system works as designed. The same goes for money laundering and for splitting prizes below 1,000 CHF (R56): the partner carries the anti-money-laundering duties (ADR-4), the tax rule is in Part 1.3.
- **Collusion and physical access.** Two people working together (T09) or access at a LAN venue (T04) are hard to express per element; we modelled them as insider threats.
- **Our ratings.** They are qualitative, made by one person with AI support, and based on no incident data beyond the seven pilot incidents. Someone else might move a few threats by one step.
- **Design, not code.** We rated Part A's design. Bugs in the later code need code review and testing.
- **Part A's assumptions** (its section 2: Riot production access, few LAN events, licensed partners, team size). If they change, the affected threats must be rated again.
- **Partners we cannot control.** Riot can end our access, and the ID partner can decide wrongly (R31). We name these business risks but do not model them. One is concrete: **Riot's developer policies say that a product cannot feature betting or gambling functionality, and that tournaments must not include gambling** (last updated 29 May 2025). So LoL results do not go to the betting partner: the feed (ADR-5, C10) carries CS2 data only (R57, Part 1.3).
- **Scope and time.** What Part A leaves out was not analysed. The model is a snapshot and must be repeated when Part A changes, at the latest before the second series.

---

## 16. Accepted additions to Part A

These 15 items were accepted on 19 Dec and are part of the design. The risk matrix shows the risk before and after them. No new IDs are needed; every item is part of an existing ID. The details are in [requests-for-member-a.md](requests-for-member-a.md).

| No. | What | Why | Threats | Where in Part A | Status |
|---|---|---|---|---|---|
| 1 | Design account recovery: second passkey or recovery codes at sign-up; human-checked recovery with a new ID check at X4; 72-hour cool-down; notifications | Recovery is the easiest way in and not designed yet | T01 | ADR-3 (decision and security), diagram 4 note | accepted |
| 2 | Roster allow-list at C13; post-match roster comparison for LoL in C9; canonical game-account IDs; Steam answers verified as OpenID 2.0 section 11 requires | Nothing says who may enter a running match | T02 | ADR-2, ADR-3, diagram 3 (step 4 text) | accepted |
| 3 | Per-match signing of evidence by the helper (C12) at capture; fingerprint into D2 and D3 on arrival | Evidence is fingerprinted only when stored | T03, T13 | Diagram 3 (steps 1 and 2) | accepted |
| 4 | Decisive stages of the series at LAN or proctored; referee replay review for flagged and random prize matches | Online anti-cheat without kernel access cannot reach Low | T03 | Section 2 (assumptions) or section 8 | accepted |
| 5 | Static anycast entry point for C13 instead of the server's own address; hot-standby server per final | The match server address is the open DDoS target | T11 | ADR-1, diagram 6 (game server network, DDoS note) | accepted |
| 6 | Draft-schedule rules: short draft window, assigned staff only, reminders only after publication | Reminders and broad draft access widen the leak path | T05 | ADR-5, diagram 5 (X6 card) | accepted |
| 7 | Transaction signing for payouts and disqualifications; a second referee confirms disqualifications in prize tournaments; escaping and content security policy in C3 | A stolen or relayed pass is still a valid pass | T06 | ADR-3, role table, diagram 2 note | accepted |
| 8 | Engineers' production access as an assumption and a rule: per task, approved, time-limited, logged; C8 rules and helper releases only through reviewed, signed changes | Part A has no rule for production access (F17) | T09 | Section 2 or section 6 (P3 description), diagram 6 log account note | accepted |
| 9 | `FORCE ROW LEVEL SECURITY` and an app role that is not the table owner | Table owners bypass row-level security by default | T10 | ADR-3, section 7 question 6 | accepted |
| 10 | Privacy defaults for public profiles; the helper captures only the game window (with Member C) | Public fields and capture scope are not defined | T14 | Section 2 or ADR-3, C12 description in catalog.py | accepted |
| 11 | AWS WAF web ACL with rate limits on the Cognito user pool | The login service has its own public address outside the front door | T12 | Diagram 6 (DDoS note point 3), section 6 (C4) | accepted |
| 12 | Partner messages carry player reference, unique message ID and time; C11 rejects duplicates and old messages | Replays are not excluded in the text | T07 | Diagram 5 (X4 card), diagram 3b step 7 | accepted |
| 13 | No prize-stage exception for the international series; check-in asks C11 directly | Removes the remaining minor path | T08 | ADR-4, diagram 3b note | accepted |
| 14 | One day key per venue server; the referee compares with the server's scoreboard and replay before confirming | Narrows what a copied key can sign | T04 | ADR-2 | accepted |
| 15 | Name Riot's betting and gambling policy under "Partners we cannot control" | Possible conflict with the LoL part of the betting feed | none (R57) | Section 8 | accepted |

---

## 17. Traceability

**Pilot incidents → threats**

| Pilot incident (scenario) | Threats | Note |
|---|---|---|
| DDoS during the CS2 finals, 2 hours down (March 2024) | T11 (T12) | Part A protects the website; the match server stays the target |
| Match-fixing suspicion, no audit trail | T13, T05 | Part A's ledger gives the audit trail; match-fixing itself is outside STRIDE (chain 2, section 15) |
| Cheat-detection bypass with a virtual machine | T03 | Residual stays High online |
| Payment fraud: 16-year-old with a fake ID won 2,000 CHF | T08 (T07) | Largely fixed by ADR-4 |
| Account takeover of a high-ranked player | T01 (T02) | The recovery path is the new weak point |
| Admin with too many rights deleted a bracket | T15, T09 | Largely fixed by ADR-3 |
| Suspected leak of match schedules by an insider | T05 | Traceable today, not prevented |

**Part A's hand-over items → threats** (Part A section 11, both reviews, plus the notes on staff laptops, account recovery and draft schedules)

<!-- handover:start -->
| No. | Hand-over item | Where in Part A | Threats |
|---|---|---|---|
| H1 | Account recovery after a lost passkey (C4): now the easiest way in | Section 11, first review | T01 |
| H2 | The game-account link step (C4 ↔ X3): someone else's account, or one account for two people | Section 11, first review | T02 |
| H3 | The yes/no ID flag from C11 to C5, changed by an insider in D1 | Section 11, first review | T08 |
| H4 | DDoS on a single match server (C13) | Section 11, first review | T11 |
| H5 | A compromised core app passing on finance officers' passes to C11 | Section 11, first review | T06 |
| H6 | The two incoming partner connections: a fake Riot result to C9, a fake check result or confirmation to C11 | Section 11, first review | T07 |
| H7 | Two platform admins working together to give out a staff role | Section 11, second review | T09 |
| H8 | A copied signing key at a LAN venue | Section 11, second review | T04 |
| H9 | The C5 → C11 "start check" call abused for other players or to flood the partner | Section 11, second review | T12 |
| H10 | Players' direct game traffic to C13 | Section 11, second review | T11, T02 |
| H11 | Staff laptops are not designed: a security key protects the login, not an infected laptop | Section 1 (Out) | T06 |
| H12 | Account recovery must be slow and checked by a person | ADR-3 (security) | T01 |
| H13 | An insider with normal access can still leak a draft schedule | ADR-5 (security) | T05 |
<!-- handover:end -->

Part A's diagram 5 also names Riot ending our API access as a business risk for Part 2; it is handled in section 15, not as a STRIDE threat.

**Scenario threat goals → threats**

| Threat goal (scenario "Your Task") | Threats |
|---|---|
| Competitive integrity (cheating, match-fixing, result manipulation) | T03, T02, T04, T13, T05, T01 |
| Tournament operations (DDoS, failures during live matches) | T11, T12, T15 |
| Financial fraud (payment manipulation, money laundering, tax evasion) | T06, T07, T08; laundering and tax splitting in section 15 (R56) |
| Privacy and safety (doxxing, harassment, minor protection) | T14, T10, T08 |
| Reputation (false cheat accusations, unfair bans, data breaches) | T13, T03, T14, T10, T06 |
| Legal liability (gambling integration, IP with publishers) | T05, T08, T14; Riot's betting policy in section 15 (R57) |

---

## 18. Sources

Method and course

- Shostack, A. (2014). *Threat Modeling: Designing for Security.* Wiley.
- Tarandach, I., & Coles, M. J. (2020). *Threat Modeling: A Practical Guide for Development Teams.* O'Reilly.
- Kohnfelder, L., & Garg, P. (1999). *The Threats To Our Products.* Microsoft (origin of STRIDE).
- Erl, T., & Barceló Monroy, E. Chapter 7 (cloud security: threat agents, common threats, risk management), as provided on the SDA4 Moodle page.
- LogMeIn (2018). *Elevation of Privilege* card game, edition with Privacy suit; based on Microsoft (2009), *Elevation of Privilege*; licensed CC BY 3.0 US.
- UcedaVélez, T., & Morana, M. M. (2015). *Risk Centric Threat Modeling: Process for Attack Simulation and Threat Analysis.* Wiley.
- LINDDUN privacy threat modeling framework (KU Leuven). <https://linddun.org>
- Höhn, S. (2026). SDA4 Hands-on Architecture: Cyber Monday unit "Threat Modeling" (30.11.) and workshop slides "2026 - Threat Modeling" (07.12.), BFH Moodle.

Standards

- Rose, S., Borchert, O., Mitchell, S., & Connelly, S. (2020). *NIST SP 800-207: Zero Trust Architecture*, section 5.1 (subversion of the decision process). <https://doi.org/10.6028/NIST.SP.800-207>
- NIST. *SP 800-63B-4, Digital Identity Guidelines: Authentication and Authenticator Management* (2025), section 4.6 (account notifications, including after account recovery). <https://pages.nist.gov/800-63-4/sp800-63b.html>
- OWASP Foundation. *OWASP Top 10* (A01 Broken Access Control). <https://owasp.org/www-project-top-ten/>
- ISO/IEC 27001:2022, Annex A: 5.3 Segregation of duties, 8.2 Privileged access rights, 8.15 Logging.
- OpenID Foundation (2007). *OpenID Authentication 2.0 – Final*, section 11 (Verifying Assertions: return URL, discovered information, nonce, signature). <https://openid.net/specs/openid-authentication-2_0.html>

Products and partners (opened on 18 Dec 2026, except the two marked as taken over from Part A)

- PostgreSQL Global Development Group. *Row Security Policies* (documentation, section 5.10): table owners normally bypass row security unless `FORCE ROW LEVEL SECURITY` is set; superusers and BYPASSRLS roles always bypass it. <https://www.postgresql.org/docs/current/ddl-rowsecurity.html>
- AWS. *What is AWS Global Accelerator?* (static anycast IP addresses from the AWS edge network; EC2 instances as endpoints). <https://docs.aws.amazon.com/global-accelerator/latest/dg/what-is-global-accelerator.html>
- AWS. *How AWS Global Accelerator works* (UDP connections). <https://docs.aws.amazon.com/global-accelerator/latest/dg/introduction-how-it-works.html>
- AWS. *AWS Region availability for AWS Global Accelerator* (Europe (Zurich) eu-central-2). <https://docs.aws.amazon.com/global-accelerator/latest/dg/preserve-client-ip-address.regions.html>
- AWS. *Associate an AWS WAF web ACL with a user pool* (Amazon Cognito Developer Guide; one web ACL per user pool, all feature plans). <https://docs.aws.amazon.com/cognito/latest/developerguide/user-pool-waf.html>
- AWS. *AWS Shield pricing* (Shield Advanced USD 3,000 per month; taken over from Part A). <https://aws.amazon.com/shield/pricing/>
- AWS. *AWS Shield Standard overview* (full network and transport layer protection for Global Accelerator standard accelerators; accessed 19 Dec 2026). <https://docs.aws.amazon.com/waf/latest/developerguide/ddos-standard-summary.html>
- Riot Games. *Developer Portal, tournament-v5: create tournament code* (`allowedParticipants`; accessed 19 Dec 2026). <https://developer.riotgames.com/api-details/tournament-v5>
- AWS. *AWS Global Accelerator pricing* (accessed 19 Dec 2026). <https://aws.amazon.com/global-accelerator/pricing/>
- Riot Games. *Developer Portal: Policies* (general policies, last updated 29 May 2025: no betting or gambling functionality; tournaments must not include gambling). <https://developer.riotgames.com/policies/general>
- Riot Games. *League of Legends developer documentation: Tournament API.* <https://developer.riotgames.com/docs/lol>
- Valve. *Steamworks: User authentication and ownership* (Steam as OpenID 2.0 provider; taken over from Part A). <https://partner.steamgames.com/doc/features/auth>

## 19. AI use (for the appendix)

Part 2 was prepared with Claude (claude.ai chat, Claude Opus 5.5), which compiled the course material and drafted the threat analysis, and written up with Claude Code (Anthropic, model Claude Opus 5.5), which checked the draft against Part A, ran the STRIDE pass with the EoP card deck, checked product and legal claims against official pages, and built the threat register, the two diagrams and the consistency checks. Member B checked every threat, rating, mitigation and source and adapted them to the SwissArena scenario. On 19 Dec Claude Code also added the changes from Part 1.3 and closed the open points, which Member C reviewed.

---

## 20. Folder layout and how to rebuild the diagrams

```
part-b-threat-model/
├── README.md                        this file
├── threats.csv                      threat register: single source of truth for tables and diagrams
├── requests-for-member-a.md         accepted additions to Part A, in detail
├── top5-for-executive-summary.md    plain-language top 5 for Member C
├── diagrams/                        07-risk-matrix.drawio, 08-threat-map.drawio (open with draw.io)
├── images/                          PNG exports for this README and the final PDF
└── partb/                           small Python package, standard library only
    ├── __main__.py                  builds both diagrams from threats.csv
    ├── risk_matrix.py               diagram 7
    ├── threat_map.py                diagram 8 (Part A's diagram 2, built in memory, plus badges)
    ├── export_png.py                PNG export with Part A's helpers and Part B's folders
    └── check.py                     consistency checks
```

Python 3.10 or newer, no extra packages. From the `part-b-threat-model` folder (Windows PowerShell; use `py -3` instead of `python` if needed):

```powershell
python -m partb               # writes diagrams/*.drawio from threats.csv
python -m partb.export_png    # writes images/*.png (needs Google Chrome and internet)
python -m partb.check         # checks threats.csv, the README, the two notes and the diagrams
```

The package imports Part A's generator from `../part-a-architecture` and never writes there (it also stops Python from creating `__pycache__` folders in Part A). The PNG export looks for Chrome at `C:\Program Files\Google\Chrome\Application\chrome.exe`; set the `CHROME` environment variable if it lives elsewhere. To change a threat, edit `threats.csv`, update the README text, then run the three commands.

---

## Appendix A: raw threat dump

Every candidate from step 4, with the flow, the STRIDE letter, how it was found (M = coverage matrix cell, EoP card, P = pilot incident, H = Part A hand-over item, G = scenario threat goal) and what happened to it.

| No. | Candidate | Flow | STRIDE | Found through | Outcome |
|---|---|---|---|---|---|
| R01 | Recovery by email code lets an attacker register a new passkey | F2 | S | M; Spoofing Q; P account takeover; H1, H12 | Kept as T01 |
| R02 | Sign-in or recovery pages reveal whether an email belongs to a star player | F2 | I | Information disclosure 3 | Merged into T01 |
| R03 | Recovery codes guessed with nothing slowing down | F2 | S | Spoofing 3 | Merged into T01 |
| R04 | Player's email password reused elsewhere | F2 | S | Spoofing 9 | Merged into T01 |
| R05 | Recovery offers a weaker way in than the passkey | F2 | S | Spoofing 10 | Merged into T01 |
| R06 | Someone links a star's game account before its owner | F3 | S | Spoofing A; H2 | Kept as T02 |
| R07 | Our Steam OpenID 2.0 adapter accepts a forged answer | F3 | S | M; Tampering 3 | Merged into T02 |
| R08 | The same game account linked twice through different ID formats | F3 | T | Tampering 7 | Merged into T02 |
| R09 | A game account not on the roster joins the CS2 server or LoL lobby | F5 | S | M; Spoofing 4; H10 | Merged into T02 |
| R10 | Game account unlinked and linked again after check-in | F3 | E | Elevation of privilege 8 | Merged into T02 |
| R11 | Cheats hidden in a virtual machine or on a second device | F4, F5 | T | M; P cheat bypass | Kept as T03 |
| R12 | Patched helper sends recorded screenshots and a fake heartbeat | F4 | S | Spoofing 6; Tampering 5; Tampering 9 | Merged into T03 |
| R13 | A secret inside the helper copied from the player's PC | F4 | I | Information disclosure J; Spoofing J | Merged into T03 |
| R14 | Cheat code loaded into the game or the helper | F5 | T | Tampering K | Merged into T03 |
| R15 | Gaps in the heartbeat hide unmonitored play | F4 | R | Repudiation 8 | Merged into T03 (Part A already flags "not monitored") |
| R16 | A copied LAN day key signs a false score | F6 | T | M; Spoofing 8; H8 | Kept as T04 |
| R17 | Venue results travel over a network others control | F6 | S, I | Spoofing 7; Information disclosure 7 | Merged into T04 (results are signed, ADR-2) |
| R18 | A day key covers all of a server's matches that day, so it proves less | F6 | R | Repudiation 9 | Merged into T04 |
| R19 | A fake CS2 server on AWS signs results | F6 | S | M | Dropped: the per-match key is known only to the server C9 started (ADR-2) |
| R20 | A fake Riot result sent to the callback | F7 | S | M; Spoofing 4; H6 | Merged into T07 (re-read from Riot, ADR-2) |
| R21 | A fake or replayed "check passed" or "payment confirmed" sent to C11 | F14 | S, T | M; Tampering 5; Spoofing 8; H6 | Kept as T07 |
| R22 | An insider passes draft schedules to a betting syndicate | F10 | I | M; P betting data leak; H13 | Kept as T05 |
| R23 | Reminder emails reveal match times before publication | F16 | I | M; Information disclosure 4 | Merged into T05 |
| R24 | Drafts copied into spreadsheets or chats outside the platform | F10 | I | Information disclosure 9; Privacy 9 | Merged into T05 |
| R25 | An organizer team shares one login, so the view log cannot say who looked | F10 | R | Repudiation 9 | Merged into T05 |
| R26 | Infostealer malware on a staff laptop steals the session | F11 | S, E | M; Spoofing J; H11 | Kept as T06 |
| R27 | A script in a team name or dispute text runs in the staff console | F11 | E | Elevation of privilege J; Elevation of privilege Q; Repudiation 2 | Merged into T06 |
| R28 | A compromised core app relays a finance officer's pass to C11 | F13 | S | M; H5 | Merged into T06 |
| R29 | One referee disqualifies a team in bad faith, then denies it | F11 | R | Repudiation Q | Merged into T06 |
| R30 | A minor plays with an adult's checked account, or the flag is set in D1 | F12, F18 | S, T | M; Tampering 6; Elevation of privilege 8; P payment fraud; H3 | Kept as T08 |
| R31 | The partner accepts a fake ID | F18 | S | M; P payment fraud | Dropped: the partner's job, re-checked before paying (ADR-4); named in section 15 |
| R32 | Two platform admins grant a staff role together | F11 | E | M; H7 | Kept as T09 |
| R33 | An engineer changes C8's rules or writes to the roles table | F17 | E, T | M; Tampering 6; Elevation of privilege A; Repudiation J; Repudiation K | Merged into T09 |
| R34 | A compromised build pipeline ships a changed helper to every player's PC | F17 | T | M | Merged into T09 |
| R35 | A query as table owner or a missing scope check shows another organizer's data | F10 | I, E | M; Tampering 4; Tampering 10; Information disclosure A; Elevation of privilege 5; Elevation of privilege 6; G multi-tenancy | Kept as T10 |
| R36 | DDoS on a CS2 match server | F5 | D | M; Denial of service 4; Denial of service 6; P DDoS; H4 | Kept as T11 |
| R37 | DDoS on a player's home connection during a match | (outside) | D | Denial of service 5 | Dropped: outside our system; organizer rules on disconnects; section 15 |
| R38 | DDoS on the website at a final | F1 | D | M | Dropped: front door, caching, Shield Standard (ADR-1); Shield Advanced not bought (ADR-1) |
| R39 | Flood of sign-in requests at the login service's own address | F2 | D | M; Denial of service 2; Spoofing 3 | Kept as T12 |
| R40 | ID checks started for other players or in bulk | F12 | D, E | M; Tampering Q; Elevation of privilege 7; Denial of service 8; Denial of service Q; H9 | Merged into T12 |
| R41 | A 5,000-player round uses up Riot's 20 requests per second | F7 | D | M; Denial of service K | Merged into T12 |
| R42 | Junk evidence uploads fill write-once storage that cannot be emptied early | F4, F9 | D | M; Denial of service J | Merged into T12 |
| R43 | A player denies the evidence; no proof of capture time or origin | F4, F9 | R | M; Repudiation 4; Repudiation 6; Repudiation Q; Repudiation A; Tampering 8; P match-fixing (no audit trail) | Kept as T13 |
| R44 | Doxxing from public profiles and linked game IDs | F1 | I | M; Information disclosure 8; Privacy 2; Privacy A; G privacy and safety | Kept as T14 |
| R45 | Screenshots and program lists collect more than needed and are kept write-once | F4 | I | M; Information disclosure 6; Privacy 3; Privacy 5; Privacy 6; Privacy 10; Elevation of privilege 6 | Merged into T14 |
| R46 | An organizer's wrong bulk change to a running bracket | F10 | T | M; Tampering A | Kept as T15 |
| R47 | An admin deletes a whole bracket | F10 | T | P bracket manipulation | Merged into T15 (nothing is hard-deleted, ADR-3) |
| R48 | An old ledger entry edited with full database access | F9 | T | M | Dropped: the vault copies show it (ADR-2) |
| R49 | The betting partner receives unpublished data | F15 | I | M | Dropped: C10 gets only published data and has no database access (ADR-5) |
| R50 | ID documents or bank details leak from our systems | F14 | I | M | Dropped: never stored with us (ADR-4) |
| R51 | Fake SwissArena emails or a fake "ID check" page phish players for ID documents | F16, F18 | S | Spoofing 5 | Dropped: outside our system; SPF, DKIM, DMARC on our sender domain (diagram 5); player guidance in Part 1.3 |
| R52 | Final standings changed between C6 and C11 | F13 | T | M | Dropped: C11 checks amounts against the ledger (diagram 5) |
| R53 | The evidence vault or the logs readable or editable | F9 | T, R | Tampering J; Repudiation 5; Repudiation 7 | Dropped: vault reached only privately, Object Lock, AWS activity logs copied to the log account (ADR-2, diagram 6) |
| R54 | Privacy duties: consent records, purposes, privacy notice, processing abroad, deletion at partners, reuse for betting or sponsors | F14, F15, F16 | I | Privacy 4; Privacy 7; Privacy 8; Privacy J; Privacy Q; Privacy K | Dropped from the register: legal duties, covered in Part 1.3 |
| R55 | A team throws a match for a betting syndicate | (none) | none | P match-fixing; G competitive integrity | Dropped as a threat: business-logic fraud outside STRIDE; chain 2, section 15 |
| R56 | Money laundering through prize money; prizes split below the 1,000 CHF tax mark | F13, F14 | none | G financial fraud | Dropped: the partner's anti-money-laundering duties (ADR-4), tax rule in Part 1.3; section 15 |
| R57 | LoL results from the Riot API in the betting feed may conflict with Riot's policies | F15 | none | G legal liability | Dropped as a threat: legal and contract risk; section 15, item 15 in section 16 |
| R58 | The Steam API is down during registration | F8 | D | M | Dropped: registration goes on, the check repeats (diagram 5) |

**EoP cards per suit** (87 cards; a card "applied" when it matched at least one flow; → threat or candidate it supported):

| Suit | Cards that applied | Did not apply |
|---|---|---|
| Spoofing (11 of 13) | 3 → T01, T12; 4 → T02, T07; 5 → R51; 6 → T03; 7 → T04; 8 → T04, T07; 9 → T01; 10 → T01; J → T03, T06; Q → T01; A → T02 | 2 (no own ports to squat), K (no passwords anywhere) |
| Tampering (12 of 12) | 3 → T02; 4 → T10; 5 → T03, T07; 6 → T08, T09; 7 → T02; 8 → T13; 9 → T03; 10 → T10; J → R53; Q → T12; K → T03; A → T15 | none |
| Repudiation (11 of 13) | 2 → T06; 4 → T13; 5 → R53; 6 → T13; 7 → R53; 8 → T03; 9 → T04, T05; J → T09; Q → T06, T13; K → T09; A → T13 | 3 (players cannot read the audit log), 10 (no outsider writes into security logs) |
| Information disclosure (8 of 13) | 3 → T01; 4 → T05; 6 → T14; 7 → T04; 8 → T14; 9 → T05; J → T03; A → T10 | 2, 5, 10, Q, K (no own file encryption or custom crypto; channels use TLS per Part A) |
| Denial of service (8 of 13) | 2 → T12; 4 → T11; 5 → R37; 6 → T11; 8 → T12; J → T12; Q → T12; K → T12 | 3, 7, 9, 10, A (no further client or persistent attack beyond those above) |
| Elevation of privilege (7 of 10) | 5 → T10; 6 → T10, T14; 7 → T12; 8 → T02, T08; J → T06; Q → T06; A → T09 | 9, 10, K (no command execution or undocumented validation in the design) |
| Privacy (13 of 13) | 2 → T14; 3 → T14; 4 → R54; 5 → T14; 6 → T14; 7 → R54; 8 → R54; 9 → T05; 10 → T14; J → R54; Q → R54; K → R54; A → T14 | none |

70 of 87 cards applied.
