# Top 5 security risks for the executive summary (for Member C)

From Part 2, the threat model ([README](README.md), sections 7 to 14). Ranked by the rule in README section 6. Written so that a first-semester business student understands it: what could happen, what it costs in money and reputation, what to do next. Money figures come from the scenario or Part A, or are marked as our estimate with the reason.

### 1. Someone could take over a star player's account and play under that name (T01)

If a player loses their phone, the way back into the account is not designed yet. If it ends up as "we send you a code by email", anyone who has broken into the player's email can take over the account; a top player's account was already hacked in a pilot tournament.
**Business impact:** the prize money stays safe, because it is paid only to the person whose ID was checked. The damage is to fair play and trust: a hijacked star account in the 50,000 EUR series means disputed results, replayed matches and headlines about stolen accounts (our estimate: several thousand CHF in staff and referee time per case; the larger cost is the trust of players and sponsors).
**Next step:** design a safe way back into an account (a backup key or recovery codes, otherwise a new ID check by a person) before the series starts.

### 2. Cheaters could win prize money without being caught (T03)

Our anti-cheat program runs on the player's own computer and, as players demand, has no deep access to it, so a skilled cheater can hide from it. In a pilot, a cheater hiding in a virtual computer was caught only by hand.
**Business impact:** a cheater could take a stage prize from the 50,000 EUR series; the real loss is trust in fair results, which is what organizers, sponsors and the betting partner pay for. For matches played from home this risk cannot be removed, only reduced.
**Next step:** play the decisive stages at a LAN event or under supervision, and let referees review match recordings.

### 3. Attackers could knock the final offline while it is being played (T11)

In March 2024 an attack took the CS2 final down for 2 hours. The website is now protected, but every player in a match knows the address of the game server, and anyone can rent an attack on it cheaply.
**Business impact:** a final that stops in front of up to 50,000 online viewers (scenario): sponsors and viewers lose patience and event costs run on (our estimate: a few thousand CHF for extra staff and venue hours if the final has to be finished later; the scenario gives no figure). Extra DDoS protection from AWS would cost USD 3,000 per month with a 1-year contract (Part A).
**Next step:** hide the match servers behind a protected address and keep a standby server for every final; decide on the extra protection after the first series, using the logs of the March 2024 attack.

### 4. Insiders could sell match schedules to betting syndicates (T05)

Volunteers and organizer staff see match schedules before they are public. In a pilot, someone with internal access is suspected of having leaked schedules; today the platform can trace such a leak, but not prevent it.
**Business impact:** inside knowledge for betting syndicates invites match-fixing and puts the licensed betting partnership and the trust of players at risk; we cannot put a reliable figure on it, the damage is mainly to reputation.
**Next step:** publish schedules as early as possible, show drafts only to the people who need them, and agree with the betting partner that it reports unusual bets on our matches.

### 5. Young players' personal data could be exposed (T14)

Public tournament pages show players and their teams, and the anti-cheat program takes screenshots that can show more than the game and must be kept unchanged for at least 6 months. Some players are under 18.
**Business impact:** harassment of young players and a breach of data-protection law involving minors: possible fines under EU and Swiss data-protection law (amounts in Part 1.3), the cost of handling the incident (our estimate: at least 10,000 CHF for outside legal and technical help over a few days), and lasting damage with parents and sponsors.
**Next step:** make profiles private by default (nickname and team only) and capture only the game window.

## Recommended next steps (in this order)

1. **Before the first international series:** design the way back into a lost account (T01).
2. Decide which stages of the series are played at a LAN event or under supervision, and plan referee time for reviewing recordings (T03).
3. Protect the game servers of every final and keep a standby server ready; decide on extra DDoS protection after the first series (T11).
4. Shorten the time schedules stay private, limit who sees them, and add a reporting clause to the betting-partner contract (T05).
5. Make player profiles private by default and limit what the anti-cheat program records (T14).

## Good news

Two of the seven pilot cases are already largely fixed by the design: a 16-year-old with a fake ID can no longer play prize matches before the ID check (T08), and one admin can no longer delete a bracket, because nothing is deleted and changes after the start need a referee's OK (T15).

## One open question for management (not in the top 5)

Riot's developer rules say that products using Riot's data must not offer betting or gambling. Whether SwissArena may send League of Legends results to its betting partner should be clarified with Riot and a lawyer (Part 1.3); if not, the betting feed carries CS2 data only (README section 15).
