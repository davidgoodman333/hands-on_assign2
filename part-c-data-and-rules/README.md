# Part C (1.3): Data classification, storage and rules (SwissArena GG)

**Part 1.3** of Assignment 2: data inventory, classification, storage decisions and compliance mapping.
It builds on [Part A](../part-a-architecture/README.md) and [Part B](../part-b-threat-model/README.md) and uses their IDs (P, S, C, D, X for parts of the system, T for threats). New here: **I01 to I20 for information**.

**Contents**

1. [What we protect and why](#1-what-we-protect-and-why)
2. [Information inventory](#2-information-inventory)
3. [Classification scheme](#3-classification-scheme)
4. [Data classification matrix](#4-data-classification-matrix)
5. [Storage decisions](#5-storage-decisions)
6. [Rule for players under 18](#6-rule-for-players-under-18)
7. [Compliance mapping](#7-compliance-mapping)
8. [If data leaks: who must be told, and what it can cost](#8-if-data-leaks-who-must-be-told-and-what-it-can-cost)
9. [Answers, added rules and legal positions](#9-answers-added-rules-and-legal-positions)
10. [Sources](#10-sources) and [AI use](#ai-use-for-the-appendix)

---

## 1. What we protect and why

Part A shows *how* the platform is built, Part B *what can go wrong*. This part shows *what information* the platform holds, how much harm it does if it leaks, is changed or is missing, and which rules apply to it. We start from the information, because servers only matter for what they hold (Buckwell et al. 2024, ch. 5).

Three kinds of information are SwissArena's "crown jewels":

1. **Official match results** (I08): the basis for brackets, prizes and arbitration. The risk is a change, not a leak, because results are public.
2. **Draft schedules** (I06): worth money to betting syndicates for a few days, worthless once published.
3. **Data about young players** (I02, I10, I13): the largest legal and reputational risk.

---

## 2. Information inventory

Volumes come from Part A section 2 unless marked "estimate".

| ID | Information | What it represents | Why it matters | Volume and change | From creation to end |
|---|---|---|---|---|---|
| **People and accounts** | | | | | |
| I01 | Public player profile | Nickname and team, shown in brackets | Fans and organizers recognise players | Up to 5,000 players per tournament; changes rarely | Sign-up → account closed |
| I02 | Private player profile | Real name, country, linked Steam, Riot or Battle.net IDs, "ID check passed: yes / no" | Decides who may play in a roster slot (T02) | One per player; changes rarely | Sign-up → account closed |
| I03 | Login data | Email address, public part of the passkey, sign-in and recovery history | Whoever controls it is the player (T01) | One per account; history grows with each sign-in | Sign-up → account closed |
| I04 | Roles and scopes | Who is organizer, referee, admin or finance officer, and for which tournament | Decides who may change what (pilot: deleted bracket) | Small; changes per event | Role granted → role withdrawn |
| **Tournaments** | | | | | |
| I05 | Published tournament data | Rules, teams, published schedule, bracket, live scores | The product spectators see | Up to 100 tournaments at once; live scores change every few seconds | Publication → stays as an archive |
| I06 | Draft schedules and brackets | Who will play whom and when, before anyone else knows | Valuable to bettors (pilot: suspected leak, T05) | Small; changes daily before an event | Created → published, then worthless |
| I07 | Organizer's internal data | Contact people, helper lists, settings, notes of one organizer | Organizers compete with each other (T10) | Small per organizer | Contract start → contract end |
| **Results and evidence** | | | | | |
| I08 | Official results and final standings | Who won each match, with its source (Riot, our server, referee) | Basis of brackets, prizes and arbitration | A few entries per second at most; never changed, only added | Match ends → 10 years |
| I09 | Disputes, cheat flags, referee decisions with reasons | Who was accused of what, and how it was decided | A false or leaked accusation can ruin a player's name | Few per tournament | Dispute opened → reasons 12 months after the case is closed, outcome 10 years |
| I10 | Cheat evidence from the player's PC | Screenshots, list of running programs, "still running" signal | Proof in disputes (T03, T13); can show private things (T14) | Every monitored match; the most personal data we hold | Match starts → 6 months after it |
| I11 | CS2 replays | Recording of the match on our own server | The strongest evidence, because the player cannot touch it | About 100 MB per map, terabytes per half year | Match ends → 6 months after it |
| **Money and identity** | | | | | |
| I12 | ID documents, selfies, bank details | Proof of identity and where to send the money | Enables identity theft | One set per checked player | **Never reaches SwissArena.** Partner X4 only |
| I13 | ID-check record | Passed or failed, date of birth, the partner's reference | Stops minors and fake IDs (pilot: 16-year-old, T08) | One per checked player | Check done → account closed, or with I15 |
| I14 | Tax details of winners | Name, address, country of tax residence and prize total of winners above 1,000 CHF | Needed for tax reporting | A few per tournament (estimate) | Prize won → 10 years |
| I15 | Payout records | Amount, who approved, which ledger entry was paid, the partner's confirmation | Proves that the right person got the right amount | A few to some dozens per tournament (estimate) | Prize won → 10 years |
| **Running the platform** | | | | | |
| I16 | Audit and view log | Who changed or looked at what, and when | Traces leaks and misuse (T05, T06, T09) | Every change and every view of a draft | Action → 12 months |
| I17 | Technical logs | IP addresses, requests, activity in our AWS accounts | Detects and explains attacks (T11, T12) | Large at finals (about 10,000 requests per second) | Request → 90 days; AWS activity 12 months |
| I18 | Keys and secrets | API keys, CS2 signing keys, certificates for partners | Whoever holds them speaks for us (T04, T07) | Few; signing keys change per match or per event day | Created → replaced or match over |
| I19 | Reminder emails | Email address, match time, opponent | Players show up on time | Thousands per event (estimate) | Sent → 30 days at the email service |
| I20 | Betting feed and its message log | Published schedules and results sent to the betting partner, numbered | Proves what we sent and when | Every result of the tournaments in the feed | Sent → 12 months |

### Information that becomes more sensitive when combined

Combined data can be more sensitive than its parts (Buckwell et al. 2024, ch. 5). Four cases matter here:

- **Nickname + linked game account + LAN schedule** tells a stalker where a 17-year-old will be on Saturday. So linked game accounts stay private (I02).
- **Program lists over many matches** show a person's habits: chat apps, health apps, work tools. So I10 is kept per match, deleted after 6 months and never analysed across matches without a concrete suspicion.
- **The view log (I16)** shows which drafts are worth stealing and who can see them. It needs the same protection as the drafts.
- **Cheat flags per player (I09)** become a "cheater list" if someone collects them. Only a decided case counts, never a flag.

---

## 3. Classification scheme

**Confidentiality.** The brief asks for public, internal and confidential. We split off a stricter level inside "confidential", because a leaked ID-check record is a different problem from a leaked contact list. The idea follows Buckwell et al. (Table 5-2, "highly confidential").

| Label | Meaning | Handling |
|---|---|---|
| **Public** | Meant for everyone | No access limits, but protected against changes |
| **Internal** | No big harm if it leaks, but not meant for everyone | Signed-in users who need it |
| **Confidential** | A leak hurts people, SwissArena or a partner | Only named roles within their scope (C8); encrypted when stored and sent; access logged |
| **Confidential, strict** | A leak can break the law, or lets someone forge results or payouts | As above, plus its own encryption key or its own AWS account, or we do not store it at all |

**Integrity** (how bad is an unnoticed change?), after Buckwell et al. (Table 5-3):

| Level | Meaning | Protection |
|---|---|---|
| **Low** | Annoying, quickly fixed | Backup |
| **Moderate** | Disturbs one tournament | Access check and history |
| **High** | Wrong decision about a person | Fingerprint (hash) that shows changes |
| **Critical** | Wrong winner or wrong payment | Signature or chained entries, plus a write-once copy |

**Availability** belongs to the process, not to the single data item: Part A section 7 (questions 5 and 8) says what must work live and what can wait.

---

## 4. Data classification matrix

**PD** = personal data. "Who may read" always means *within the own scope* (own account, own organization, assigned tournament; Part A, diagram 4).

| ID | Information | Label | Integrity | PD | Stored in | Who may read | Deleted |
|---|---|---|---|---|---|---|---|
| I01 | Public player profile | Public | Moderate | Yes | D1; cached in C1 | Everyone | When the account is closed (results then show "former player") |
| I02 | Private player profile | Confidential | High | Yes | D1 | Player; referee of the match | 30 days after the account is closed |
| I03 | Login data | Confidential | Critical | Yes | C4 | Player; platform admin for recovery | 30 days after the account is closed |
| I04 | Roles and scopes | Internal | Critical | Yes | D1 | Platform admin | Role history stays in I16 |
| I05 | Published tournament data | Public | Moderate | Nicknames | D1; cached in C1 | Everyone | Archive, no fixed end |
| I06 | Draft schedules and brackets | Confidential | Moderate | Nicknames | D1 | Assigned organizer staff; referees only their own matches | Becomes I05 when published; old drafts 30 days after the event |
| I07 | Organizer's internal data | Confidential | Moderate | Yes | D1, kept apart row by row | That organizer only | 12 months after the contract ends |
| I08 | Official results, final standings | Public | Critical | Player and team IDs only | D2, copy in D3 | Everyone | 10 years |
| I09 | Disputes, cheat flags, decisions | Confidential | Critical | Yes, by ID | Outcome in D2 (copy in D3); flags and written reasons in D3 | Teams concerned, referees; the public sees only the outcome | Outcome 10 years; flags and reasons 12 months after the case is closed |
| I10 | Cheat evidence from the PC | Confidential, strict | High | Yes | D3 | Referees of that match, only if flagged or disputed | 184 days after the match; open disputes: when closed |
| I11 | CS2 replays | Internal | Critical | By game ID | D3 | Referees; teams of that match | 184 days after the match; open disputes: when closed |
| I12 | ID documents, selfies, bank details | Confidential, strict | Critical | Yes | **Not with us.** X4 only | Nobody at SwissArena | By X4 under its own legal duties |
| I13 | ID-check record | Confidential, strict | Critical | Yes | D4 | Finance officer sees the status; C5 gets only yes / no | 30 days after the account is closed; for winners with I15 |
| I14 | Tax details of winners | Confidential, strict | High | Yes | D4, fields encrypted | Finance officer | 10 years after the business year |
| I15 | Payout records | Confidential | Critical | Yes | D4 | Finance officer; player sees their own | 10 years after the business year |
| I16 | Audit and view log | Confidential | Critical | Yes, by ID | D3 | Platform admin, only with a reason | 12 months |
| I17 | Technical logs | Confidential | High | IP addresses | Log and backup account | Engineer on duty | 90 days; AWS activity 12 months |
| I18 | Keys and secrets | Confidential, strict | Critical | No | AWS Secrets Manager; signing keys only on the running match server | Only the service that uses them (C9, C10, C11) | Replaced yearly; signing keys after the match or event day |
| I19 | Reminder emails | Confidential | Low | Yes | X6 | Recipient | 30 days |
| I20 | Betting feed and log | Internal | High | Nicknames | C10 (own log) | Platform admin; X5 gets the feed | 12 months |

**Where the times come from.** 6 months for evidence is the scenario's minimum; 184 days is the longest possible half year, so we never fall short. 10 years for I14 and I15 is the Swiss rule for accounting records (Code of Obligations, Art. 958f). Results and the outcome of decisions share that time, because a payout points to its ledger entry and because single entries cannot be removed from a chained ledger. The written reasons of a cheating case do not need 10 years, so they are stored apart (section 5, decision 6). All other times are as short as the purpose allows.

---

## 5. Storage decisions

### Where the sensitive data lives

| Store | Holds | Protection | If someone breaks in, they do **not** get |
|---|---|---|---|
| C4 login service (Cognito) | I03 | Run by AWS; no passwords exist | Private passkeys (they stay on the player's device) |
| D1 main database | I01, I02, I04 to I07 | Encrypted; no internet access; rows kept apart per organizer | Results history, evidence, tax data, ID data |
| D2 results ledger | I08, outcomes of I09 | Own database and rights; add-only; chained | Names and accusations: entries hold only IDs and outcomes |
| D3 evidence vault | I10, I11, I16, flags and reasons of I09, copies of the ledger | Write-once; reached only privately; own key for I10 | A way to delete or change evidence |
| D4 payout database | I13, I14, I15 | Own AWS account; own key; tax fields encrypted once more | ID copies and bank details |
| Log and backup account | I17, all backups | Own AWS account; production admins cannot change it | Readable content without the keys |

### Six decisions

1. **What we do not store cannot leak.** ID documents, selfies and bank details stay with the licensed partner (Part A, ADR-4). *Alternative:* our own ID upload. *Price:* we depend on the partner.
2. **One store per kind of information.** A break-in at one store does not open the others (table above). *Alternative:* one big database. *Price:* four stores to run instead of one, still manageable for a small team because AWS runs them.
3. **Live data in Zurich, only encrypted backups in Frankfurt.** Germany is on the Swiss list of countries with adequate protection (Data Protection Ordinance, Annex 1), so the backups need no extra contract clauses. Only public pages (I01, I05) are cached at AWS locations worldwide.
4. **Strict data gets its own keys.** D4 and the cheat evidence in D3 each have their own encryption key. The payout service (C11) also encrypts the tax fields itself before it writes them, so a database administrator sees only unreadable text. *Price:* nobody can search by these fields, and a lost key means lost data, so the keys need a protected backup.
5. **Write-once only with an end date.** Object Lock means that nobody, not even we, can delete a file early. That is good for evidence and bad for privacy, so each kind of file gets its own lock time: evidence 184 days, audit log 12 months, ledger copies 10 years. The reasons of a decision are locked for 12 months once the case is closed. If a dispute is open, a *legal hold* keeps only the files of that match until the case is closed. An automatic rule deletes files once the lock has ended, and the Frankfurt copies follow the same times.
   *Price:* after 184 days we can no longer re-examine an undisputed match. So the tournament rules say that disputes must be raised within 30 days.
6. **Only IDs and outcomes in what must stay for 10 years.** D2 and D3 hold player, team and staff IDs; the names are only in D1 and D4. For a cheating case the ledger keeps the outcome ("result overturned") and the fingerprint of the written reasons; the reasons themselves are in D3 and are deleted 12 months after the case is closed. An accusation against a 17-year-old does not have to follow them for 10 years. When an account is deleted, the ledger stays complete, but nobody can tell from it alone who the player was. This is how "results must be tamper-proof" and "players can ask for deletion" fit together. Screenshots are the exception, because a picture can show anything: that is why they have the shortest lock time.

### Life of the two most sensitive kinds of data

| Stage | Cheat evidence (I10) | Tax details of winners (I14) |
|---|---|---|
| Creation | Helper (C12) captures only the game window and the program names it needs | Winner enters them after winning more than 1,000 CHF |
| Transmission | Encrypted through C1 and C8 to C7; signed at capture (Part B, T13) | Encrypted to C11, not through D1 |
| Storage | D3, write-once, own key | D4, own account, fields encrypted |
| Access | Referee of that match, only if flagged or disputed; every view logged | Finance officer; every view logged |
| Combination | Never across matches without a concrete suspicion | Added up per player for the 1,000 CHF limit |
| Backup | Frankfurt, same end date | Log and backup account and Frankfurt, encrypted |
| Deletion | Automatic after 184 days; open disputes when closed | Automatic after 10 years |

---

## 6. Rule for players under 18

The rule for the first international series:

| Age | May do | Checked how |
|---|---|---|
| Under 16 | No account | Age stated at sign-up |
| 16 and 17 | Play in tournaments **without** prize money. The profile shows nickname and team only and cannot be opened further | Age stated at sign-up |
| 18 and over | Everything, including prize tournaments | ID, selfie and age check at X4 before the first prize match |

**Why 18 for prize money**

- Minors can take on obligations only with the consent of their legal representative (Swiss Civil Code, Art. 19; adulthood at 18, Art. 14). Without it, the tournament contract of a 17-year-old is uncertain.
- Sports bets may not be offered on events in which mostly minors take part (Money Gaming Act, Art. 25 para. 2). If everyone in a prize tournament is 18 or over, the betting feed is safe without counting ages.
- It closes the pilot case (a 16-year-old won 2,000 CHF) with one clear rule that a referee can apply.

**Why 16 for an account**

- Under the GDPR a child can consent alone from 16; countries may go down to 13 (Art. 8). Austria chose 14. One limit for all countries is simpler, so we take the strict one.
- Germany's rating board (USK) rates Counter-Strike 2 from 16.

**Alternative.** Prize money from 16 with the parents' consent is fairer to young talent, but it needs a checked consent, a payout to a minor and a check of the share of minors for every bet. Too much for a small team.

**Remaining risk (accepted by the CEO).** The age at sign-up is only a claim, so a 15-year-old can lie and play for free. With an adult's checked account a minor can still play online (T08).

---

## 7. Compliance mapping

| Rule | Why it applies | What it demands here | How the design meets it | Action before launch |
|---|---|---|---|---|
| **GDPR** (EU) | We offer our service to people in Germany and Austria (Art. 3 para. 2) | Only necessary data; deletion on request, except what we need for legal claims (Art. 17 para. 3); breach notice within 72 hours (Art. 33); no purely automatic decisions with serious effects (Art. 22) | Sections 4 and 5; nobody is banned automatically (Part A, section 7) | Name a representative in the EU (Art. 27); do a data protection impact assessment for the anti-cheat helper (Art. 35) |
| **Swiss Data Protection Act** (FADP) | SwissArena is based in Bern | Privacy by design and by default (Art. 7); delete or anonymise what is no longer needed (Art. 6); tell people what we collect, why, and where it goes abroad (Art. 19); contracts with service providers (Art. 9) | Only nickname and team are public by default (T14); live data in Switzerland | Publish the privacy notice; sign contracts with AWS and X6. The impact assessment above also covers Art. 22 |
| **Data sent abroad** (FADP Art. 16) | Riot, Valve and Battle.net are US companies; backups are in Germany | Only to countries or companies with adequate protection, or with contract clauses | Germany is on the list. Steam gets only a game ID, Riot only tournament codes and match queries | Use standard contract clauses for every US company that is not certified under the Swiss-US framework; choose an email service (X6) in Switzerland or the EU |
| **Reading data on the player's PC** (Germany: § 25 TDDDG) | The helper (C12) reads the list of running programs on the player's own computer | Clear information and consent | Helper runs only during matches and with normal rights | The helper asks for consent when it is installed and lists exactly what it reads |
| **Anti-money-laundering** (AMLA) | Someone moves prize money for others. Who does this professionally becomes a financial intermediary (Art. 2 para. 3) | Identify the person (Art. 3); keep records for 10 years (Art. 7) | The licensed partner X4 does both (ADR-4) | Prize money goes from the organizer straight to X4. SwissArena never holds it |
| **Money Gaming Act: betting** | Betting partner X5 | Large-scale games need a licence from the authority Gespa (Art. 21); online sports bets in Switzerland may be offered only by Swisslos and Loterie Romande (Gespa). No bets on events with mostly minors (Art. 25) | Feed is one-way, only published data (ADR-5); only tournaments with the 18+ rule (section 6) | Choose Swisslos or Loterie Romande. SwissArena itself never takes bets |
| **Money Gaming Act: contracts with teams** | Betting partner X5 | A betting operator may not sponsor or cooperate with teams or players in competitions it offers bets on (Art. 63 para. 2) | SwissArena organises and does not take part; the contract with X5 covers data only | X5 is not a sponsor of teams or players; write this into the team rules |
| **Money Gaming Act: match-fixing** | We organise competitions on which people can bet | Report a suspicion of manipulation **immediately** to Gespa (Art. 64 para. 2) | Evidence for the report is in D2 and D3 | The head of competition is responsible and has a one-page procedure |
| **Money Gaming Act: our own tournaments** | Cash prizes, played online | A money game needs a stake or the conclusion of a contract, such as a purchase (Art. 3 a), and then a licence (Art. 21) | Players pay no entry fee and buy nothing to take part, so there is no stake | Ban entry fees in the organizer contract |
| **Money Gaming Act: spectator predictions** | Planned feature | As above: a stake or contract *and* a prize of value | Free and without prizes, so not a money game | Keep predictions free and without prizes |
| **Tax above 1,000 CHF** | Scenario requirement | Report prizes above 1,000 CHF | C11 marks the case, D4 keeps the details (note below) | The finance lead gets a tax ruling before the first payout |
| **Protection of minors** (Film and Video Games Act, JSFVG) | Someone who makes video games accessible at a public event counts as an organiser (Art. 5), so LAN events fall under it | Age labels and age checks once the industry rules are binding | Accounts from 16, prize money from 18 (section 6) | Check ID at the venue door (T08) |
| **Accounting records** (Code of Obligations, Art. 958f) | Swiss company | Keep records for 10 years | D4 keeps I14 and I15 for 10 years | None |
| **Riot's developer rules** | We use the Riot API (X1) | No betting or gambling functions in the product; no gambling in tournaments | LoL results never go into the betting feed | C10 lets only CS2 tournaments through |
| **Valve's tournament licence** | We run CS2 tournaments | Staff, players and teams must not bet on the tournament; report strong suspicions of cheating to Valve; betting sponsors only with a licence; at most 100,000 USD per unranked tournament | Total prize money is 50,000 EUR (scenario); results and evidence are in D2 and D3 | Put the betting ban into staff and team contracts. It also lowers T05 |

**PCI DSS** (card payments) does not apply: we never see or store card data.

**Note on tax.** We keep the scenario's limit of 1,000 CHF. It is slightly stricter than the federal limit for prizes from promotional games of skill (1,100 CHF since 2024). To stop prizes being split (Part B, R56), C11 adds up **all prizes per player and calendar year** and marks the player once the *sum* is above 1,000 CHF. The second finance approval uses the same sum.

---

## 8. If data leaks: who must be told, and what it can cost

| When | What | Who |
|---|---|---|
| At once | Stop the leak, secure the logs (I16, I17), write down what is known | Head of platform |
| Same day | Decide: which data, how many people, any minors? Was the data encrypted and is the key safe? | CEO with head of platform |
| As quickly as possible | Report to the Swiss data protection commissioner (FDPIC) if the risk for the people is likely to be high (FADP Art. 24) | CEO |
| Within 72 hours | Report to the EU data protection authority, unless a risk for the people is unlikely (GDPR Art. 33) | CEO, with the EU representative |
| Without delay | Tell the players (for minors also the parents) if the risk is high | Head of competition |
| Afterwards | Record every breach, also those we did not report | Head of platform |

**Two rules of thumb.** A breach with data of minors counts as high risk until shown otherwise, because the FDPIC names minors as vulnerable persons. Lost data that was properly encrypted usually does not have to be reported in Switzerland if the key is safe (FDPIC guidelines), which is one more reason for decision 4 in section 5.

**What it can cost**

| Law | Maximum fine | Who pays |
|---|---|---|
| GDPR Art. 83 | 20 million EUR or 4% of worldwide yearly turnover, whichever is higher (basic principles, players' rights); 10 million EUR or 2% (security, breach notice, consent of children) | The company |
| FADP Art. 60 to 64 | 250,000 CHF, only if done on purpose | The **responsible person**; the company only for fines up to 50,000 CHF (Art. 64) |

For a start-up, losing the trust of parents, sponsors and the betting partner can cost even more.

---

## 9. Answers, added rules and legal positions

### Questions from Parts A and B

| Question | From | Answer |
|---|---|---|
| How long is evidence kept? | Part A, ADR-2; Part B, T14 | 184 days, open disputes until closed (sections 4 and 5) |
| End date for personal data in write-once storage | Part A, ADR-2 | Own lock time per kind of file, IDs instead of names (section 5) |
| Rule for players under 18 | Part A, ADR-4; Part B, T08 | Account from 16, prize money from 18 (section 6) |
| Are free predictions gambling? | Part A, section 1 | No, because nothing can be won (section 7) |
| Legal check of the betting partner | Part A, section 2 | Swisslos or Loterie Romande; data contract only; 18+ tournaments only (section 7) |
| May LoL results go into the betting feed? | Part B, R57 | No, CS2 only (section 7) |
| Tax limit and split prizes | Part B, R56 | Add up per player and year (section 7) |
| Duties after a breach, possible fines | Part B, T14 and top 5 | Section 8 |
| Privacy duties: notice, consent, data abroad, partners, reuse | Part B, R54 | Section 7. Player data is **not** reused for betting or sponsors; sponsors get only totals |
| Advice for players against fake SwissArena emails | Part B, R51 | One sentence in every email and at sign-up: "We never ask for your ID or bank details by email. You enter them only on our partner's page, which you open from your account." |

### Rules this part adds to the design

None of them needs a new component.

| No. | Rule | Belongs to |
|---|---|---|
| 1 | Ledger, vault and audit log hold player, team and staff IDs, not names. For decisions the ledger holds the outcome and the fingerprint of the reasons; the reasons are in the vault | ADR-2 |
| 2 | The payment partner holds the prize money, never SwissArena | ADR-4 |
| 3 | C11 adds up prizes per player and calendar year for the tax mark and the second approval | ADR-4 |
| 4 | The betting feed carries only CS2 tournaments with the 18+ rule | ADR-5 |
| 5 | Suspected match-fixing is reported at once to Gespa, and for CS2 also to Valve | T05, attack chain 2 |
| 6 | Staff, players and teams must not bet on SwissArena tournaments | T05, attack chain 2 |

### Legal positions

The Money Gaming Act does not name e-sports. The design is built on these positions:

| Point | Our position | Reason |
|---|---|---|
| Are our tournaments money games? | No | No entry fee and nothing to buy, so no stake (Money Gaming Act, Art. 3 a) |
| Do the rules for sports competitions apply to e-sports? | We follow them in full: 18+ rule, reporting, data-only contract | If they apply, we comply; if not, we lose little |
| Is withholding tax due on prizes? | No. We report prizes above 1,000 CHF, also for winners abroad, and the tax ruling confirms this before the first payout | The tax covers money games and promotional games (Withholding Tax Act, Art. 13); our tournaments are neither |
| Who is responsible for player data? | SwissArena for accounts, evidence and payouts; the organizer for its own internal data (I07), which we process for them under a contract (FADP Art. 9) | Each is responsible for the data whose purpose it decides |

---

## 10. Sources

All web pages accessed on 19 December 2026.

**Swiss law and authorities**

- Federal Act on Data Protection (FADP), SR 235.1, Art. 5, 6, 7, 9, 16, 19, 22, 24, 60 to 64. <https://www.fedlex.admin.ch/eli/cc/2022/491/en>
- Data Protection Ordinance (DPO), SR 235.11, Annex 1. <https://www.fedlex.admin.ch/eli/cc/2022/568/en>
- FDPIC. *Guidelines on reporting data security breaches and informing data subjects in accordance with Article 24 FADP* (version 1.2, 23 April 2025). <https://www.edoeb.admin.ch/en/guidelines-data-breach>
- Geldspielgesetz (BGS, Money Gaming Act), SR 935.51, Art. 3, 21, 25, 63, 64. <https://www.fedlex.admin.ch/eli/cc/2018/795/de>
- Gespa (gambling authority). *Illegale Spielangebote.* <https://www.gespa.ch/de/bekaempfung-illegaler-aktivitaeten/illegale-spielangebote>
- Geldwäschereigesetz (GwG, Anti-Money Laundering Act), SR 955.0, Art. 2, 3, 7. <https://www.fedlex.admin.ch/eli/cc/1998/892_892_892/de>
- Verrechnungssteuergesetz (VStG, Withholding Tax Act), SR 642.21, Art. 13. <https://www.fedlex.admin.ch/eli/cc/1966/371_385_384/de>
- Federal Tax Administration (ESTV). *Geldspielgesetz: verrechnungssteuerliche Behandlung der Gewinne* (2026). <https://www.estv.admin.ch/de/geldspielgewinne-und-geldspielgesetz>
- Obligationenrecht (Code of Obligations), SR 220, Art. 958f. <https://www.fedlex.admin.ch/eli/cc/27/317_321_377/de>
- Zivilgesetzbuch (Civil Code), SR 210, Art. 14 and 19. <https://www.fedlex.admin.ch/eli/cc/24/233_245_233/de>
- Jugendschutzgesetz Film und Videospiele (JSFVG), SR 446.2, Art. 5, 9 to 19, 41. <https://www.fedlex.admin.ch/eli/cc/2024/331/de>

**EU, Germany, Austria**

- Regulation (EU) 2016/679 (GDPR), Art. 3, 8, 17, 22, 27, 33 to 35, 83. Read at <https://gdpr-info.eu>
- Austria: Datenschutzgesetz (DSG), § 4 para. 4. <https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=10001597>
- Germany: TDDDG, § 25. <https://www.gesetze-im-internet.de/ttdsg/__25.html>
- USK. Rating of *Counter-Strike 2* (PC): from 16, 5 October 2023. <https://usk.de/?s=counter-strike+2>

**Partners and products**

- Riot Games. *Developer Portal: General Policies* (last updated 29 May 2025). <https://developer.riotgames.com/policies/general>
- Valve. *Limited Game Tournament License*, sections 2.4 and 3.4. <https://store.steampowered.com/tourney/limited_license>
- Valve. *Counter-Strike Tournament Operation Requirements*, section 2.3. <https://github.com/ValveSoftware/counter-strike_rules_and_regs/blob/main/tournament-operation-requirements.md>
- AWS. *Locking objects with Object Lock* and *Object Lock considerations* (Amazon S3 User Guide). <https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html>, <https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock-managing.html>

**Course**

- Buckwell, M., Van Daele, S., & Horst, C. (2024). *Security Architecture for Hybrid Cloud.* O'Reilly, ch. 5 (asset classes, data security lifecycle, metadata, Tables 5-2, 5-3 and 5-7).
- Höhn, S. (2026). SDA4 Hands-on Architecture: workshop slides *Information Architecture* (23.11.), BFH Moodle (inventory method).

### AI use (for the appendix)

Part 1.3 was drafted with Claude Code (Anthropic, model Claude Opus 5.5), which compiled the inventory from Parts A and B, looked up the legal texts at the sources named above, and wrote the first version. Member C reviewed the text and approved its decisions.
