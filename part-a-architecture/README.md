# Part A: Architecture blueprint (SwissArena GG)

This is Member A's part of Assignment 2: **Part 1.1** (context, scope, assumptions, key decisions) and **Part 1.2** (the detailed diagrams 2 to 6, with two data flows: 3 and 3b).
Part 2 (threat model, Member B) and Part 1.3 (data and legal rules, Member C) build on it.

**One notation, used the same way everywhere:** C4 model ([c4model.com](https://c4model.com)).
Every part has an ID (P = person, S = our whole system, C = part we run, D = data store, X = outside system). The same ID shows up in every diagram, in this file and in the threat model, so every threat can point to a part.

> **Updated 16 Dec after review.** Login design (ADR-3) corrected, two missing data paths added, some claims made more precise. A second review the same day added diagram 3b (ID and age check), the rules for who gives out roles, signing keys for CS2 results and the missing arrows in diagram 6. No ID was added, removed or renamed. What changed and what it means for Parts 2 and 1.3: [section 11](#11-changes-after-review-16-dec).

**Contents**

1. [Scope: what we design and what we leave out](#1-scope)
2. [Assumptions](#2-assumptions)
3. [Diagram 1: system context and trust boundaries](#3-system-context-and-trust-boundaries)
4. [Key decisions (ADR 1 to 5)](#4-key-decisions)
5. [Diagrams 2 to 6](#5-diagrams-2-to-6)
6. [Component list (for the threat model)](#6-component-list)
7. [Answers to the eight scenario questions](#7-answers-to-the-eight-scenario-questions)
8. [What this design cannot do](#8-what-this-design-cannot-do)
9. [Sources](#9-sources) and [AI use](#ai-use-for-the-appendix)
10. [Folder layout and how to rebuild the diagrams](#10-folder-layout-and-how-to-rebuild-the-diagrams)
11. [Changes after review (16 Dec)](#11-changes-after-review-16-dec)

---

## 1. Scope

### In: designed in detail

We go deep where the pilot tournaments already went wrong. Everything else stays short.

| Focus area | Why (pilot problem) | Where to look |
|---|---|---|
| 1. Accounts, logins and admin rights | A top player's account was hacked. An admin with too many rights deleted a whole bracket. | ADR-3, diagrams 2 and 4 |
| 2. Match results and cheat evidence, from game to prize payout | Match-fixing claim with no audit trail. Results must hold up in legal arbitration. A cheater hid in a virtual machine. | ADR-2, diagrams 2 and 3 |
| 3. Payments and identity checks (KYC, age, tax above 1,000 CHF) | A 16-year-old with a fake ID won 2,000 CHF. | ADR-4, diagrams 3, 3b, 4 and 5 |
| 4. Outside connections: game publisher APIs, betting partner | Match schedules possibly leaked to a betting syndicate. Publisher API limits and access can change. | ADR-5, diagram 5 |
| Network and hosting | DDoS attack took the CS2 finals down for 2 hours (March 2024). | ADR-1, diagram 6 |

### In: kept high-level

Tournament setup and brackets, team registration, scheduling, reminders and the live scoreboard are part of the platform (component **C5**), but we do not design them in detail. Their main risk is "who may change what", and that is covered by focus area 1.

### Out: named, not designed

| Left out | Why it is safe to leave out for now |
|---|---|
| Spectator ticketing | Not live yet. Not linked to match results or prize money. |
| Spectator predictions | We assume they are free, use only public data and pay out no money, so they add no new way to leak or change results. If predictions ever involve money or prizes, they count as gambling and must go through the licensed betting partner (Part 1.3). |
| Sponsor dashboard | Read-only marketing numbers, low risk. Shown dashed in the diagrams. |
| Stream embedding and chat moderation | Streams run on Twitch and YouTube; we only embed their player (X7). |
| ELO ranking | Calculated from the results ledger, so it adds no new way to change results. |
| Mobile app | Planned. It would use the same login and the same access check, so the same protection applies. |
| AI anti-cheat | Planned. It would read the same evidence vault (D3). We do not add AI just because it sounds modern. |
| Inside of games, partners' systems | Run by others. We only design the border to them (diagram 5). |
| Staff and referee laptops, venue buildings | Device and building security are not designed here. Staff sign in with a security key; that protects the login, not an infected laptop (Part B, T06). |

---

## 2. Assumptions

Numbers marked "scenario" come from the client. Everything else is our assumption.

**Scale**

- 100 tournaments at the same time within 12 months (scenario). A typical tournament has 50 to 500 players, the biggest 5,000 (scenario: 100 to 5,000).
- About 50 users on a quiet day, about 5,000 on a busy evening, up to 50,000 at a big final (scenario: 10x spikes within minutes).
- Peak at a final: about 10,000 requests per second (50,000 viewers whose live score refreshes every 5 seconds). More than 95% of them only read public pages, so they can be served from a cache.
- Writes are small: results, check-ins and disputes come in at a few per second at most.
- Riot API limit: 20 requests per second (scenario). We design for this limit even if a production key allows more.
- Evidence is mostly CS2 replay files (around 100 MB per map). This adds up to terabytes per half year. Cloud storage costs cents per GB per month, so cost does not limit how long we keep evidence.

**Budget and team**

- Seed-funded start-up: 3 to 5 developers, one person part-time on operations and security, no 24/7 security team. So we pick managed cloud services and a simple design.
- Cloud budget in the low thousands of CHF per month; finals cost more for a few hours.
- One ID check costs a few francs per player (our estimate).

**Technology**

- AWS in Europe (scenario). We use the Zurich region (eu-central-2) for all data, Frankfurt (eu-central-1) only for backup copies.
- No kernel-level anti-cheat (scenario). Our anti-cheat helper runs with normal user rights.
- SwissArena gets approved Riot production access (Tournament API and Riot sign-in). Without it, LoL results would have to be entered by hand.
- Valve offers no public API that reports results from tournament servers. So for CS2 we run our own match servers and take results from them.
- The payment and ID partner is a licensed Swiss provider. It does ID, selfie and age checks (KYC) and payouts, holds the prize money, and signs its messages.
- The betting partner holds a Swiss licence, so it is Swisslos or Loterie Romande (Part 1.3).
- Players and organizers have a phone or PC that supports passkeys (needed for sign-in, ADR-3).
- Most matches are played online from home. LAN events happen a few times a year.

**People and behaviour**

- Many players are young, and some are under 18. Some will try to cheat (virtual machines, second accounts). Some will dispute every match they lose.
- Players reuse passwords and fall for phishing, so account takeovers will happen again.
- Organizers are small companies or volunteers with little security knowledge. They make mistakes under time pressure.
- Most staff are honest. But with 50,000 EUR in prizes and a betting partner, one insider may be tempted (see the pilot leak).
- Spectators arrive all at once when a final starts.
- Likely attackers: angry players, cheat sellers, betting syndicates, cheap DDoS-for-hire services.

---

## 3. System context and trust boundaries

![Diagram 1: system context](images/01-context.png)

**Diagram 1. System context.** Shows who uses SwissArena GG and which outside systems it depends on. The colours show how far we trust each side: nothing from player devices or the internet is trusted, partners are trusted only for their own job, and inside the company every staff action is logged. Arrows point from the side that starts the exchange; Riot and the payment partner also contact us on their own, so they have an arrow in each direction.

| Zone | Who is in it | How far we trust it | What we do about it |
|---|---|---|---|
| Not trusted (red) | Players, organizers, sponsors, spectators, their PCs and browsers, our anti-cheat helper (C12) on the player's PC | Not at all. Anything they send is a claim, not a fact. | Every request is checked (login, role, scope). Player screenshots are evidence, not proof. |
| Partly trusted (orange) | Riot, Steam, game-account login, payment and ID partner, betting partner, email service | Only for their own job, by contract | Every message is checked (keys, signatures, our own records). A partner outage must never stop a running match. |
| Trusted (green) | Our platform on AWS and our staff | Trusted, but with limits | Least rights, every action logged, a second person for dangerous actions. |

---

## 4. Key decisions

Each decision: what we chose, what else we looked at, why, and what it means for security. The 15 additions in [Part B, section 16](../part-b-threat-model/README.md#16-accepted-additions-to-part-a) are accepted and part of the design; where they go further than the text here, they apply.

### ADR-1: One core app with modules on managed AWS services in Zurich. Only the money part and the partner feed run apart.

- **Decision:** The core of the platform is one program, split into clear modules (C5 to C9). It runs as containers (Amazon ECS on AWS Fargate) in the AWS Zurich region, spread over its 3 data centres (availability zones). Only two parts run on their own: the payout service (C11, in its own AWS account with its own database) and the partner feed for the betting partner (C10). All traffic to our website and app servers passes a front door (C1: Amazon CloudFront, AWS WAF, AWS Shield).
- **Other options:**
  - *Microservices for every feature.* More parts to secure, monitor and connect. Too much for a 3 to 5 person team.
  - *Own servers in Bern.* Cannot absorb a DDoS or a 10x spike, and the client wants AWS.
  - *Frankfurt region only.* A bit cheaper and offers a few more services. We still chose Zurich so personal and tax data stays in Switzerland. Frankfurt holds the backup copies.
- **Why:** Few moving parts are easier to keep safe. Managed services handle patching, backups and scaling. We split only where the risk is high (money, betting).
- **Security:** (+) Fewer internal connections to attack. (+) A bug in the core app cannot reach payout data, because it lives in another AWS account. Finance approvals pass through the core app, but the payout service checks the finance officer's own pass itself, so the core app cannot approve a payout on its own. (+) Our app servers are reachable only through the front door. Only the AWS-run login service and the CS2 match servers have their own public address (section 8). (−) One bug in the core app can touch all of its modules. So each module gets its own database rights, and the results ledger has its own database. (−) We depend on AWS.
- **No AWS Shield Advanced** (USD 3,000 per month, 1-year contract). The front door with caching, firewall rate limits and the free AWS Shield Standard protects the website, and Shield Standard also covers the entry point for the match servers (Part B, T11). We do not know what kind of attack hit the March 2024 final, so SwissArena reviews this decision after the first international series with the logs of that attack.

### ADR-2: Results come from the game, not from players, and are kept in an add-only, chained ledger plus a write-once vault.

- **Decision:**
  - Official results come only from a source we can check: for League of Legends, Riot's Tournament API (Riot calls us when a game ends, then we read the match again from Riot); for CS2, our own match servers, which sign their report and upload the replay file.
  - Players only confirm or dispute. Their answer is a cross-check, not the source.
  - **Signing keys for CS2 results.** When a match server is started, the game connector (C9) gives it its own signing key, valid for that one match only, and remembers which key belongs to which server. A result signed with any other key, or for another match, is refused. On AWS the key exists only on the running server and is gone when the server stops. Servers at a LAN venue get their keys at the start of each event day, valid only for that day's matches, because the venue may lose its internet connection. Other people have physical access there, so a copied key cannot be ruled out: a LAN result counts only after the on-site referee also confirms the score in the staff console, and the ledger marks it "LAN".
  - Every result, dispute and referee decision is a **new entry** in the results ledger (D2). Each entry contains a fingerprint (SHA-256 hash) of itself and of the entry before it. Changing an old entry breaks every later fingerprint, so it shows.
  - The app's database user may only add rows. It has no right to change or delete them.
  - **IDs, not names.** Ledger, vault copies and audit log hold only player, team and staff IDs. For a referee decision the ledger holds the outcome and a fingerprint of the written reasons; the reasons themselves are in the vault (Part 1.3).
  - Every entry, and every piece of evidence (screenshots, program lists, replays), is also copied into the evidence vault (D3: Amazon S3 with Object Lock in compliance mode). In this mode nobody can delete or change a file before its end date, not even the AWS root user. Evidence stays at least 6 months (scenario); exact retention times are set in Part 1.3.
  - The vault copies are what make the chain hold: someone with full database access could recalculate every fingerprint after a change, but the result would no longer match the copies in the vault.
  - If a game API is down, a referee can enter a result by hand. It is marked "manual" and checked again later.
- **Other options:**
  - *Players report results (today's way).* Easy, but it caused the match-fixing dispute.
  - *A normal table with an edit history.* Anyone with database access could change it without a trace.
  - *Blockchain.* No real benefit: SwissArena is the only one writing, and it adds cost and complexity.
  - *Amazon QLDB (a ledger database).* AWS ended this service on 31 July 2025.
- **Why:** Disputes can go to legal arbitration, so we must prove that a result was not changed afterwards (chain of custody, see diagram 3). Fingerprint chains and write-once storage do this with standard, cheap tools.
- **Security:** (+) History cannot be changed silently. (+) The payout points back to the ledger entry it pays. (−) This is *tamper-evident*, not magic: someone with the right role could still add a false entry. But it carries their staff ID and needs a second referee to overturn a result (ADR-3). (−) At a LAN venue a copied signing key cannot be ruled out; the on-site referee's confirmation and the replay in the vault are the backstop (section 8). (−) Write-once storage also means wrong data cannot be deleted early; personal data in evidence needs a clear end date (Part 1.3).

### ADR-3: Sign in with a passkey; the game account is linked, not used to sign in. Staff sign in apart. Every right is a role plus a scope. Dangerous actions need a second person.

- **Decision:**
  - Players and organizers have their own SwissArena account in our login service (C4, Amazon Cognito) and sign in with a passkey: their phone or PC plus fingerprint, face or PIN. With user verification set to "required", Cognito counts a passkey sign-in as two factors (MFA), and a passkey cannot be phished. Nobody creates a password with us.
  - They link their Steam, Riot or Battle.net account once (the scenario's "accounts link to Steam, Riot ID or Battle.net"). The game provider confirms that the account is theirs. One game account can be linked to only one SwissArena account. The link shows who plays; it is not a way to sign in.
  - Staff (referees, platform admins, finance) use a separate account pool, invite only, with security keys, on a separate staff console (C3).
  - Every request is checked by the access check (C8): valid pass (token, 15 minutes)? Does the role allow this action? Is it inside the user's own organizer, team or tournament (scope)?
  - Organizers are kept apart in the database too: every row carries the organizer's ID and PostgreSQL row-level security only returns rows of that organizer.
  - Dangerous actions need a second person: changing a bracket after the start, overturning a result, payouts above 1,000 CHF (counted per player and year, ADR-4), granting or changing a staff role, emergency admin access.
  - Nothing is hard-deleted. Brackets and tournaments are archived and can be restored.
  - Separation of duties: referees decide results, finance approves money, admins run the platform. Nobody can do two of these.
  - **Who gives out roles.** Staff roles (referee, finance officer, platform admin) are granted only in the staff console, by a platform admin, and only after a second platform admin approves. Nobody can change their own roles. One person holds only one staff role, so the access check refuses a grant that would give someone a second duty. Platform admins also assign referees to tournaments (the referee's scope). Organizers invite co-organizers only into their own organization and cannot give out staff roles. Every role change goes to the audit log and raises an alert.
  - Every change goes to the audit log in the evidence vault (D3).
- **Other options:**
  - *Own usernames and passwords.* One more password database to protect and to phish.
  - *Sign in with the game account, plus a second factor in our login service.* Does not work: for users who sign in through an outside provider, Cognito leaves all checks to that provider and adds no second factor of its own. We also cannot see whether a player protects their Steam, Riot or Battle.net account. A hacked game account would be a hacked SwissArena account, as in the pilot.
  - *One global "admin" role.* This is how a whole bracket got deleted.
  - *A separate database per organizer.* Stronger separation, but 100+ databases to run. Too costly now; can be offered later to big customers.
- **Why:** Fixes the two pilot problems directly (account takeover, deleted bracket) and answers "who can change what".
- **Security:** (+) A hacked game account or a phished password is not enough to take over a SwissArena account. (+) If Steam, Riot or Battle.net is down, sign-in still works; only new links wait. (+) Mistakes can be undone. (+) One person or one stolen account cannot fix a match *and* pay for it. (−) Two platform admins working together could still give out a role; the alert and the audit log make it visible, not impossible (Part B, T09). (−) Players need a device that supports passkeys, and approvals slow organizers down on match day, so a referee must always be on duty. (−) A lost phone means a lost passkey. Account recovery then becomes the easiest way in for an attacker, so it must be slow and checked by a person (designed in Part B, T01). (−) Passkeys as a second factor need Cognito's paid Essentials plan and the right settings; we test this before launch. (−) Linking needs some code of our own, including a small adapter for Steam, which still uses the old OpenID 2.0 standard that Cognito does not support. That is extra code to secure.

### ADR-4: ID and age checks and payouts are done by a licensed partner, before the first prize match. We keep only the result.

- **Decision:**
  - The payment and ID partner (X4) checks ID, selfie and age (KYC) and sends the money. Organizers pay the prize money straight to the partner; SwissArena never holds it.
  - Players show their ID and enter their bank details on the partner's own page, never with us. We store only: check passed or failed, date of birth, the partner's reference, and, for winners above 1,000 CHF, the tax details (D4, encrypted, payments account). No ID copies, no bank details.
  - The check happens **once per player, before their first match in a prize tournament**, not at payout. Organizers of very big open qualifiers may move it to the prize stage (for example the last 64), but not in the international series. Rules for players under 18 are set in Part 1.3.
  - The tournament module (C5) asks the payout service to start a check and sends only the player's reference. The payout service tells the tournament module only "ID and age check passed: yes / no" (diagrams 2 and 3b). Check-in for a prize tournament stays closed until the answer is yes. The payout service checks the status again before it pays, so a flag changed in the main database alone does not release money.
  - The payout service (C11) adds up each player's prizes per calendar year and marks the player for tax reporting once the sum is above 1,000 CHF. The second finance approval uses the same sum, so splitting a prize does not help.
- **Other options:**
  - *We check IDs ourselves (upload plus staff review).* We would store ID copies, a big data breach risk, and staff cannot spot good fakes.
  - *Check only at payout.* Too late: in the pilot the 16-year-old had already played and won.
- **Why:** The pilot fake-ID case. Licensed partners are better at spotting fake IDs and carry the anti-money-laundering duties for the payment itself.
- **Security:** (+) A breach of our system does not leak ID documents or bank details. (+) Fake IDs are caught before the player can win. (−) Cost per check and extra steps for players. (−) We depend on the partner: if it is down, payouts and new checks wait (payouts are not urgent). (−) We must trust its answer, so its messages must be signed and checked.

### ADR-5: Only two doors to the outside world: the game connector and the partner feed. The betting partner gets public data only.

- **Decision:**
  - **Game connector (C9)** is the only module that talks to Riot and Steam and receives results from our CS2 servers. It holds the API keys (in AWS Secrets Manager), queues and caches calls to stay under the rate limit, and accepts a result only for a tournament code we created or a match server we started.
  - **Partner feed (C10)** is a small separate service with no access to the main database. It only receives schedules and results *after* they are published to everyone, and pushes them to the betting partner within seconds over mutual TLS with an API key and a fixed IP address. Every message is numbered and logged. The partner cannot ask us for anything. The feed carries only CS2 tournaments with the 18+ rule (Part 1.3).
  - Draft schedules are visible only to the organizers and referees of that tournament, and every view is logged, so a leak can be traced.
- **Other options:**
  - *Each module calls the APIs itself.* Keys spread everywhere, rate limits broken.
  - *Let the betting partner read our normal API.* One bug or wrong setting and it sees unpublished data.
  - *Send data to the betting partner with a delay.* Breaks the "real-time" requirement.
- **Why:** The suspected schedule leak and the fact that publisher APIs can change or be switched off at any time.
- **Security:** (+) One place to watch and to cut off per side. (+) A betting partner cannot see anything the public cannot. (−) The game connector is a single point of failure, so we keep the manual fallback (ADR-2). (−) An insider with normal access can still leak a draft schedule; logging makes it traceable, not impossible (Part B, T05).

---

## 5. Diagrams 2 to 6

All diagrams are in [diagrams/](diagrams/) (open them in draw.io) and as pictures in [images/](images/).

### Diagram 2: Components

![Diagram 2: components](images/02-components.png)

**Caption.** The platform is one core app split into five modules (C5 to C9), plus a few separate parts where risk or scale needs it: the staff console (C3), the partner feed (C10) and the payout service (C11) in its own AWS account. Every request into the core app passes the access check (C8) first, and only the game connector (C9) talks to the game world. The web app and staff console are our code but run in the user's browser, so the real trust boundary for requests is the access check, not the browser.

### Diagram 3: Data flow from game result to prize payout

![Diagram 3: data flow](images/03-data-flow-result-to-payout.png)

**Caption.** The chain of custody from the end of a game to the prize payment, in 14 numbered steps. A result is accepted only from a source we can check (Riot or our own CS2 server), every step adds an entry to the add-only results ledger, and the payout points back to the ledger entry it pays, so an arbitrator can follow every step.

### Diagram 3b: Data flow for the ID and age check

![Diagram 3b: ID and age check](images/03b-data-flow-id-and-age-check.png)

**Caption.** How a player's ID and age are checked before their first prize match, in 11 numbered steps. ID documents, selfies and bank details go straight from the player to the licensed partner and never pass through SwissArena; the platform only learns "passed: yes / no", and the payout service checks its own record again before any money moves. This is the fix for the pilot case of the 16-year-old with a fake ID.

### Diagram 4: Logins and roles

![Diagram 4: logins and roles](images/04-logins-and-roles.png)

**Caption.** Three separate doors: players and organizers sign in with a passkey and link their game account once, staff with a security key on their own console, partner systems with certificates (mutual TLS). After that, every request is checked by role *and* by scope (which organizer, team or tournament), and dangerous actions need a second person. The table below shows who may do what.

**Who may do what**

| Role | May do | Only within (scope) | Extra protection |
|---|---|---|---|
| Spectator | See public brackets, schedules and live scores | Public pages | No account needed |
| Player | Join a team, check in, see own matches, confirm own results | Own account and own matches | Passkey. ID and age check before the first prize match (ADR-4, diagram 3b) |
| Team captain | Register the team, manage the roster, confirm or dispute results | Own team | Roster is locked at check-in |
| Sponsor | See reach numbers (out of scope) | Tournaments they sponsor | Read-only |
| Organizer | Create and run tournaments: rules, schedule, brackets. Invite co-organizers | Own organization only | Passkey. After the start, bracket changes need a referee's OK. Nothing is deleted, only archived and restorable. Cannot give out staff roles |
| Referee | Confirm results, view evidence, decide disputes, disqualify | Assigned tournaments, during the event | Security key. Overturning a result needs a second referee and a written reason |
| Platform admin | Manage organizer accounts, support, settings. Give out staff roles, assign referees to tournaments | Whole platform, but cannot change results or payouts | Security key. A staff role change needs a second admin, never for oneself; one staff role per person. Emergency access needs a second admin, is time-limited and raises an alert |
| Finance officer | Approve payouts, see ID-check status | Payout service only | Security key. Payouts above 1,000 CHF need a second finance officer. Cannot change results |
| Betting partner (system) | Receive published schedules and results | Published data only | Mutual TLS + API key + fixed IP address. Cannot ask us for anything |
| Payment partner (system) | Send ID-check results and payment confirmations | Payout service only | Mutual TLS + signed messages |

### Diagram 5: Outside connections

![Diagram 5: outside connections](images/05-outside-connections.png)

**Caption.** Every connection to an outside party: what crosses it, how it is protected and what happens when it fails. The rule behind it: partners are trusted only for their own job, and no partner failure may stop a running match.

### Diagram 6: Network and hosting

![Diagram 6: network and hosting](images/06-network-and-hosting.png)

**Caption.** Where everything runs. All traffic to our website and app servers passes the front door (content delivery network, web firewall, DDoS protection), the databases sit in network zones without internet access, and money and logs live in separate AWS accounts. CS2 game servers run apart from the website and players connect to them directly, so an attack on the website no longer stops a running match; an attack aimed at a match server itself is still possible (section 8).

---

## 6. Component list

For Member B: every threat in Part 2 should point to one of these IDs.

| ID | Name | What it does | Zone | Focus area |
|---|---|---|---|---|
| P1 | Players & team captains | Join tournaments, play, confirm results, get prizes | Not trusted | 1, 2, 3 |
| P2 | Tournament organizers | Set up and run their own tournaments | Not trusted | 1 |
| P3 | Referees & admins | SwissArena staff: judge disputes, run the platform, approve payouts (roles: referee, platform admin, finance officer) | Trusted, logged | 1, 2, 3 |
| P4 | Sponsors | See reach numbers (dashboard out of scope) | Not trusted | – |
| P5 | Spectators | Follow brackets and live scores | Not trusted | network |
| S1 | SwissArena GG platform | The whole system (diagram 1) | Trusted | all |
| C1 | Front door | CDN, web firewall, DDoS protection; entry for all website and app traffic | Trusted | network |
| C2 | Web app | Website for players, organizers, sponsors, spectators | Our code, but it runs in the user's browser, so the core app checks everything it sends | 1 |
| C3 | Staff console | Separate website for staff | Our code, runs in the staff browser; checked like C2 | 1 |
| C4 | Login service | Passkey sign-in, game-account linking, short-lived passes | Trusted | 1 |
| C5 | Tournaments & brackets | Setup, sign-up, check-in, schedule, brackets, live scores, reminders | Trusted | 1, 4 |
| C6 | Match results | Takes checked results, runs disputes, writes the ledger | Trusted | 2 |
| C7 | Anti-cheat & evidence | Collects screenshots, program lists, replays; flags matches | Trusted | 2 |
| C8 | Access check & audit log | Role + scope check on every request, second-person approvals, audit log | Trusted | 1 |
| C9 | Game connector | Only door to Riot, Steam and our CS2 servers | Trusted | 2, 4 |
| C10 | Partner feed | Pushes published data to the betting partner | Trusted | 4 |
| C11 | Payout service | Prizes from final standings, ID status, tax marks, payout orders | Trusted, own AWS account | 3 |
| C12 | Anti-cheat helper | Small program on the player's PC, no kernel access | **Not trusted** (our code, their PC) | 2 |
| C13 | CS2 match servers | Our game servers (AWS or LAN venue); results signed with a key per match (AWS) or per event day (LAN), plus replays | Trusted on AWS (separate network); only partly trusted at a LAN venue, where others have physical access | 2 |
| D1 | Main database | Tournaments, teams, brackets, profiles, roles; organizers kept apart row by row | Trusted, no internet | 1 |
| D2 | Results ledger | Add-only, chained list of all results and decisions | Trusted, no internet | 2 |
| D3 | Evidence vault | Write-once storage: evidence, ledger copies, audit log | Trusted | 1, 2 |
| D4 | Payout database | ID-check result, tax details of winners, payout status | Trusted, own AWS account | 3 |
| X1 | Riot Games API | LoL tournament codes, results, match details | Partly trusted | 2, 4 |
| X2 | Steam Web API (Valve) | CS2 player profiles and ban history | Partly trusted | 4 |
| X3 | Game-account login | Steam, Riot, Battle.net confirm which game account a player owns (linked once) | Partly trusted | 1 |
| X4 | Payment & ID partner | KYC checks and payouts | Partly trusted | 3 |
| X5 | Betting partner | Receives published schedules and results | Partly trusted | 4 |
| X6 | Email service | Sends reminders | Partly trusted | – |
| X7 | Streaming platforms | Twitch, YouTube (out of scope) | Partly trusted | – |

---

## 7. Answers to the eight scenario questions

**1. Trust boundaries: where do we trust player clients, game APIs, payment partners?**
Player clients: never. What they send is a claim we check; screenshots are evidence, not proof. Game publisher APIs: trusted as the source of results for their own game, but only through the game connector, only for codes we created, and read twice. Payment partner: trusted for ID decisions and payments, but only with signed messages, and every amount must match our ledger. Betting partner: trusted least; it gets public data only. See section 3 and diagram 1.

**2. Match integrity: how is the chain of custody kept from game result to payout?**
Result from a checkable source (at a LAN venue also confirmed by the on-site referee), a new chained ledger entry for every step, a write-once copy in the vault, referee decisions as new entries, payout linked to the ledger entry. See ADR-2 and diagram 3.

**3. Access patterns: who can change tournament data, when, and under what conditions?**
Organizers change their own tournaments freely before the start. After the start, bracket changes need a referee's OK. Results come from the game; only referees can confirm or overturn them (overturn = two referees plus a reason). Admins cannot change results or payouts. Finance approves payouts (two people above 1,000 CHF). Staff roles are given out only by a platform admin with a second admin's approval, never to oneself, one staff role per person. Everything is logged. See ADR-3 and the table under diagram 4.

**4. Integration points: game APIs, payment, streaming, betting.**
Every connection, its protection and its fallback is in diagram 5.

**5. Failure scenarios.**
- *DDoS:* the front door absorbs it and serves cached pages. Our app servers only accept traffic from the front door. Game servers are separate, so an attack on the website does not stop matches. If a match server itself is attacked, the referee pauses the match and it continues on a new server with a new address. A status page on separate hosting keeps players informed.
- *Game API down mid-tournament:* matches still run (CS2 on our servers, LoL on Riot's game servers with codes made in advance). Results wait in the queue, or a referee enters them by hand from screenshots, marked "manual" and checked again later.
- *Anti-cheat fails* (helper crashes or is closed): the helper sends a heartbeat; if it stops, the match is flagged "not monitored" for the referee. The organizer's rules decide whether to pause or to review the replay afterwards. Nobody is banned automatically, to avoid false accusations.
- *Database fails:* a standby copy in another data centre takes over within minutes. *Whole Zurich region fails:* we restore in Frankfurt (hours).
- *Payment partner down:* payouts wait; nothing else stops.

**6. Multi-tenancy: is data kept apart between organizers?**
Yes. Every row carries the organizer's ID; the database itself (row-level security) only shows rows of the user's organizer, and the access check checks the scope again. Evidence files are stored per organizer and tournament. Organizers never see each other's data; referees see only tournaments they are assigned to.

**7. Scale: 50-player vs 5,000-player tournament.**
Same design, different numbers. The core app grows from 2 to about 20 copies, and more copies start before finals on a schedule. Brackets are small data even for 5,000 players. The real load comes from spectators, and the cache handles it. A 5,000-player CS2 tournament has 1,000 teams, so the first round needs up to 500 match servers. They start on demand and rounds start in waves. In LoL, 500 games per round means about 1,000 Riot API calls, which the queue spreads out in under a minute. ID checks for 5,000 players cost money, so big open qualifiers can check only from the prize stage on (ADR-4).

**8. Real-time vs. can wait.**
- *Real-time (seconds):* sign-in, check-in, accepting results and moving the bracket, live scores, anti-cheat alerts to referees, the betting feed after publication.
- *Can wait (minutes to days):* write-once copies to the vault (seconds to minutes), statistics, ELO ranking, sponsor numbers, emails, payouts (days), tax reports, backups to Frankfurt.

---

## 8. What this design cannot do

Honest limits; Part B rates the threats behind them:

- **Cheating without kernel access.** The helper can spot signs of a virtual machine and known cheat programs, but a skilled cheater can hide from it. Replays and referee review are the backstop; prize matches on virtual machines are not allowed by the rules.
- **Attacks on a match server.** Game traffic cannot pass the front door, and every player in a match knows the server's address. Someone who leaks it can attack that one match. We limit the damage (new server, new address), but we cannot prevent it.
- **Insiders with normal access.** Logs, second-person rules and the publish-first feed make leaks and fraud traceable and harder, not impossible. Two platform admins working together could also give out a staff role.
- **LAN venues.** Other people have physical access to the match servers there, so a signing key could be copied. The on-site referee's confirmation and the replay make a forged LAN result hard to hide, not impossible.
- **Partners we cannot control.** If Riot ends our API access, LoL results become manual. Riot also bans betting functions, so the betting feed carries CS2 only (ADR-5). If the ID partner makes a wrong decision, we inherit it.
- **Our assumptions.** If the numbers in section 2 are wrong (for example many more LAN events, or no Riot production access), parts of this design must be checked again.

---

## 9. Sources

- Brown, S. *The C4 model for visualising software architecture.* <https://c4model.com>
- OWASP Foundation. *OWASP Top 10* (A01 Broken Access Control). <https://owasp.org/www-project-top-ten/>
- OWASP Foundation. *Application Security Verification Standard (ASVS).* <https://owasp.org/www-project-application-security-verification-standard/>
- NIST. *SP 800-63B-4, Digital Identity Guidelines: Authentication and Authenticator Management* (2025), phishing-resistant authenticators. <https://pages.nist.gov/800-63-4/sp800-63b.html>
- NIST. *Cybersecurity Framework 2.0* (2024). <https://www.nist.gov/cyberframework>
- ISO/IEC 27001:2022, Annex A: 5.3 Segregation of duties, 8.2 Privileged access rights, 8.15 Logging.
- AWS. *Well-Architected Framework: Security Pillar.* <https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html>
- AWS. *Locking objects with Object Lock* (Amazon S3 User Guide). <https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html>
- AWS. *AWS Shield pricing.* <https://aws.amazon.com/shield/pricing/>
- AWS. *A new AWS Region opens in Switzerland* (2022). <https://aws.amazon.com/blogs/aws/a-new-aws-region-opens-in-switzerland/>
- AWS. *Amazon Cognito is now available in Europe (Zurich) Region* (2024). <https://aws.amazon.com/about-aws/whats-new/2024/03/amazon-cognito-europe-zurich-region>
- AWS. *Adding MFA to a user pool* (Amazon Cognito Developer Guide): no Cognito MFA for users who sign in through an outside provider. <https://docs.aws.amazon.com/cognito/latest/developerguide/user-pool-settings-mfa.html>
- AWS. *Authentication flows* (Amazon Cognito Developer Guide): passkey sign-in with user verification as MFA. <https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-authentication-flow-methods.html>
- InfoQ. *AWS discontinues Amazon QLDB* (2024; end of support 31 July 2025). <https://www.infoq.com/news/2024/07/aws-kill-qldb>
- Riot Games. *Developer Portal, API reference (tournament-v5).* <https://developer.riotgames.com/apis>
- Riot Games. *Tournament-V5 is coming* (2023). <https://www.riotgames.com/en/DevRel/tournament-v5-is-coming>
- Valve. *Steamworks: User authentication and ownership* (Steam as OpenID 2.0 provider). <https://partner.steamgames.com/doc/features/auth>
- Valve. *Steamworks Web API: ISteamUser (GetPlayerBans).* <https://partner.steamgames.com/doc/webapi/ISteamUser>
- Crosby, S. A., & Wallach, D. S. (2009). *Efficient Data Structures for Tamper-Evident Logging.* USENIX Security Symposium.

### AI use (for the appendix)

Part A was drafted with Claude Code (Anthropic, model Claude Opus 5.5): it helped write the diagram generator, the diagram layouts and the first version of this text, and on 16 Dec it reviewed Part A against the assignment and corrected errors (among them a wrong claim about Amazon Cognito); in a second review it added the ID and age check data flow (diagram 3b), the rules for who gives out roles and the signing keys for CS2 results. Member A checked every statement, number and source and adapted them to the SwissArena scenario. On 19 Dec Claude Code also added the changes from Parts 1.3 and 2, which Member C reviewed.

---

## 10. Folder layout and how to rebuild the diagrams

```
part-a-architecture/
├── README.md               this file
├── diagrams/               the seven .drawio files (hand-in, open with draw.io)
├── images/                 PNG exports for this README and the final PDF
└── generator/              small Python program that draws the diagrams
    ├── __main__.py         builds every diagram
    ├── drawio.py           writes draw.io files (shapes, arrows)
    ├── c4.py               C4 shapes, colours, trust zones, automatic legend
    ├── catalog.py          every part with its ID, defined once
    ├── export_png.py       turns the .drawio files into PNGs
    └── views/              one file per diagram
```

Python 3.10 or newer, no extra packages. From this folder:

```bash
python3 -m generator              # writes diagrams/*.drawio
python3 -m generator.export_png   # writes images/*.png (needs Google Chrome and internet)
```

The PNG export uses the official draw.io viewer in headless Chrome, so draw.io does not have to be installed. Another option: open a `.drawio` file in draw.io and use *File → Export as → PNG*.

To change a name or description, edit `generator/catalog.py`; it changes in every diagram at once. To move boxes, edit the file in `generator/views/`. If you edit a `.drawio` file by hand in draw.io instead, do not run the generator again, or your changes get overwritten.

---

## 11. Changes after review (16 Dec)

For the team only: leave this section and the note at the top out of the final PDF. **No ID was added, removed or renamed**, so every threat that already points to an ID stays valid.

| What changed | Why | Where |
|---|---|---|
| **Login (biggest change).** Players and organizers sign in with a passkey on their own SwissArena account. Steam, Riot or Battle.net is only *linked* once and is no longer a way to sign in. | The first version relied on Cognito asking for a second factor after a game-account login. Cognito does not do that for users who sign in through an outside provider, so the fix for the pilot account takeover would not have worked. | ADR-3, section 2, section 6 (C4, X3), diagrams 1, 2, 4, 5 |
| **ID check now reaches check-in.** New arrow C11 → C5: "ID and age check passed: yes / no only". | "Check before the first prize match" (the fix for the fake-ID case) had no data path in the architecture. | ADR-4, diagram 2 |
| **Finance approvals defined.** They pass through the core app; the payout service checks the finance officer's own pass itself. | The way into the payout service was not defined, so "a core-app bug cannot reach payout data" was not backed up. | ADR-1, note in diagram 2 |
| **DDoS claims made accurate.** "Only the front door is public" and "covers the March 2024 attack type" removed; attacks on a match server added as a limit. | The login service and the CS2 match servers have their own public addresses, and the scenario does not say what kind of attack hit in March 2024. | ADR-1, section 7 (question 5), section 8, diagram 6 (caption and note) |
| **Consistency fixes.** C13 at a LAN venue is only partly trusted. C11 has one *outside* connection (it was "outgoing", but the partner also sends to it). Bank details are entered at the partner. "Changing payout details" left the second-person list (no role could approve it). Diagram 4 says "bracket change after the start" instead of "delete" (nothing is deleted). Staff laptops are no longer called "run by others". | Text and diagrams said different things. | Sections 1 and 6, ADR-3, ADR-4, diagrams 4, 5, 6 |
| **Hash chain.** Says why the chain holds: the vault copies, not the fingerprints alone. | Someone with full database access could recalculate every fingerprint. | ADR-2 |
| **Incoming arrows in diagrams 1 and 2.** Riot (X1) now has a second arrow pointing in ("game result when a game ends", to C9), and so does the payment and ID partner (X4: "check results, confirmations", to C11). In diagram 2 the partner column moved right to make room. | Both partners contact us on their own, as diagram 5 and the text already said, but diagrams 1 and 2 showed only arrows going out. An arrow pointing in is an entry point that an attacker can try to fake. | Diagrams 1 (and its caption) and 2 |
| **Smaller items.** "S = our whole system" added to the ID list; diagram 2 caption says the browser is not the trust boundary; assumption "organizers have a game account" replaced by "players and organizers have a passkey-capable device". | Clarity. | Top of file, section 2, section 5 |

**For Member B (threat model), new or changed points to cover:**

- Account recovery after a lost passkey (C4): now the easiest way into an account.
- The game-account link step (C4 ↔ X3): linking someone else's game account, or one account to two people.
- The yes/no ID flag from C11 to C5: an insider could change it in D1, but C11 checks again before paying.
- DDoS on a single match server (C13), whose address every player in the match knows.
- A compromised core app passing on finance officers' passes to C11 within their 15 minutes.
- The two incoming partner connections, now drawn in diagrams 1 and 2 as well: a fake Riot result sent to C9, and a fake check result or payout confirmation sent to C11 (spoofing, tampering). Existing defences: C9 reads the match again from Riot (ADR-2); C11 accepts only signed messages whose amounts match the ledger (section 7).

**For Member C (data and rules):** the login service (C4) holds email addresses and passkey public keys, no passwords. The player profile (D1) holds the linked game-account IDs and the yes/no ID-check flag, but no ID data. D4 is unchanged.

### Second review (16 Dec)

Same rule: **no ID was added, removed or renamed.** Diagram numbers 1 to 6 stay the same; the new diagram is 3b.

| What changed | Why | Where |
|---|---|---|
| **New diagram 3b: ID and age check.** Sign-up → payout service → partner → yes/no flag → check-in, in 11 steps. New arrow C5 → C11 "Start ID check (player reference only)" in diagram 2. | The ID check is the fix for the fake-ID case (focus area 3) but had no data-flow diagram, and nothing in diagram 2 started a check. | ADR-4, diagrams 2 and 3b |
| **Who gives out roles.** Staff roles only by a platform admin with a second admin's approval, never to oneself, one staff role per person, logged with an alert. Role changes added to the second-person list. | "Nobody can do two duties" had no rule behind it: nothing said who grants roles. | ADR-3, section 7 (question 3), diagram 4 |
| **Role table moved out of diagram 4 into the text** (with the new rules). | The table was the hardest part of diagram 4 to read once shrunk to a page; as text it prints at normal size. | Section 5 (under diagram 4), diagram 4 |
| **Signing keys for CS2 results.** One key per match on AWS, per event day at a LAN venue; LAN results also need the on-site referee's confirmation. | ADR-2 trusted signed CS2 results but said nothing about the key, and at a LAN venue others can touch the server. | ADR-2, sections 6, 7 and 8, diagram 3 (step 3b and zone label) |
| **Diagram 6: CS2 match servers on AWS now have arrows.** Players connect to them directly (around the front door); signed results go through the front door. | The diagram showed the servers with no connections, although section 8 names them as a DDoS target. | Diagram 6 (and its caption) |
| **"All web traffic passes the front door" corrected everywhere.** | The login service and the CS2 match servers have their own public address; some places still said otherwise. | ADR-1, section 6 (C1), diagrams 2 and 6 |
| **Diagram 3: write-once copy to the vault drawn as its own arrow (step 6); CS2 zone label says "at a LAN venue: only partly trusted".** | Matched the text and the component list. | Diagram 3 |
| **Spectator predictions** added to "Out". | Named in the scenario but missing from the scope. | Section 1 |

**For Member B (threat model), new points to cover:**

- Two platform admins working together to give out a staff role (C8, C3).
- A copied signing key at a LAN venue used to send a false CS2 result (C13, C9).
- The new C5 → C11 "start check" call: can it be abused to start checks for other players, or flood the partner?
- Players' direct game traffic to C13 (now drawn in diagram 6).

**For Member C (final report):**

- The role table under diagram 4 is now text: put it in the report as a normal table.
- Diagrams are about 1,600 units wide (diagram 1: about 1,230). At full A4 text width their smallest text prints at about 3.5 pt, so put each diagram on its own page at full width. The PNGs are exported at 2x, so they stay sharp when the PDF is zoomed on screen. Landscape pages do not help because the diagrams are almost square; A3 pages would, if a printed copy is needed.

### Changes from Part 1.3 (19 Dec)

Text only: no diagram and no ID changed.

| What changed | Why | Where |
|---|---|---|
| Ledger, vault copies and audit log hold IDs, not names; the reasons of a decision are in the vault | The ledger cannot be deleted, but players can ask for deletion | ADR-2 |
| The payment partner holds the prize money | Holding it ourselves could fall under anti-money-laundering law | Section 2, ADR-4 |
| Prizes are added up per player and calendar year | Stops prizes being split below 1,000 CHF | ADR-3, ADR-4 |
| The betting feed carries only CS2 tournaments with the 18+ rule | Riot bans betting functions; no bets on events with mostly minors | ADR-5, section 8 |
| All 15 additions from Part B are accepted | They close the gaps the threat model found | Section 4 |
| No AWS Shield Advanced | The free Shield Standard covers the website and the match-server entry point | ADR-1 |
