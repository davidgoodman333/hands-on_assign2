"""Every person, part and partner of SwissArena GG, defined once.

The ids (P = person, S = our whole system, C = component we run, D = data store, X = external system)
are the same in all diagrams, in the README and in the threat model (Part 2).
"""

from .c4 import Element, Kind

# People -----------------------------------------------------------------------------------------

PLAYERS = Element(
    "P1", "Players & team captains", Kind.PERSON,
    "Link their game account, join tournaments, play, confirm results, receive prizes. "
    "100-5,000 per tournament.",
)
ORGANIZERS = Element(
    "P2", "Tournament organizers", Kind.PERSON,
    "Customers who set up and run their own tournaments: rules, brackets, schedule. 5-20 per event.",
)
STAFF = Element(
    "P3", "Referees & admins", Kind.PERSON,
    "SwissArena staff and contracted referees: watch matches, judge cheating claims and disputes, "
    "approve payouts. 10-50 people.",
)
SPONSORS = Element(
    "P4", "Sponsors", Kind.PERSON,
    "Companies that pay for visibility and check reach numbers. 3-8 per event.",
)
SPECTATORS = Element(
    "P5", "Spectators", Kind.PERSON,
    "Follow brackets and live scores, no account needed. 1,000-50,000 online at finals.",
)

# Our system -----------------------------------------------------------------------------------

PLATFORM = Element(
    "S1", "SwissArena GG platform", Kind.SYSTEM,
    "Runs e-sports tournaments end to end: sign-up, brackets, match results, cheat evidence and prize payouts.",
    "Hosted on AWS, region Zurich",
)

FRONT_DOOR = Element(
    "C1", "Front door", Kind.CONTAINER,
    "Website and app traffic enters here. Caches public pages, filters attacks, absorbs DDoS floods.",
    "Amazon CloudFront + AWS WAF + AWS Shield",
)
WEB_APP = Element(
    "C2", "Web app", Kind.CONTAINER,
    "Website for players, organizers, sponsors and spectators. Public pages are cached.",
    "Single-page web app",
)
STAFF_CONSOLE = Element(
    "C3", "Staff console", Kind.CONTAINER,
    "Separate website for referees, admins and finance. Staff login only.",
    "Single-page web app",
)
LOGIN = Element(
    "C4", "Login service", Kind.CONTAINER,
    "Passkey sign-in (no passwords), links game accounts, hands out short-lived access passes (tokens).",
    "Amazon Cognito",
)
TOURNAMENTS = Element(
    "C5", "Tournaments & brackets", Kind.COMPONENT,
    "Setup, team sign-up, check-in, schedule, brackets, live scores, reminders.",
)
RESULTS = Element(
    "C6", "Match results", Kind.COMPONENT,
    "Takes verified results, cross-checks them, runs disputes, writes the results ledger.",
)
ANTI_CHEAT = Element(
    "C7", "Anti-cheat & evidence", Kind.COMPONENT,
    "Collects screenshots, program lists and replays, flags suspicious matches for referees.",
)
ACCESS = Element(
    "C8", "Access check & audit log", Kind.COMPONENT,
    "Checks every request: who, which role, which organizer and tournament. Logs every change.",
)
GAME_CONNECTOR = Element(
    "C9", "Game connector", Kind.COMPONENT,
    "Only door to the game world: Riot and Steam APIs and our CS2 servers. Holds API keys, respects rate limits.",
)
PARTNER_FEED = Element(
    "C10", "Partner feed", Kind.CONTAINER,
    "Pushes already published schedules and results to the betting partner. Never unpublished data.",
    "Small separate service",
)
PAYOUTS = Element(
    "C11", "Payout service", Kind.CONTAINER,
    "Turns final standings into prizes, checks ID and age status, marks tax cases, sends approved payouts.",
    "Separate AWS account",
)
CHEAT_HELPER = Element(
    "C12", "Anti-cheat helper", Kind.CONTAINER,
    "Small program on the player's PC, no deep (kernel) access. Sends screenshots and running programs during matches.",
    "Desktop app",
)
MATCH_SERVERS = Element(
    "C13", "CS2 match servers", Kind.CONTAINER,
    "Game servers we run for CS2 (online on AWS, or at the LAN venue). Report score and replay file.",
    "Amazon EC2 / venue servers",
)

MAIN_DB = Element(
    "D1", "Main database", Kind.DATA_STORE,
    "Tournaments, teams, brackets, profiles, roles. Organizers' data kept apart row by row.",
    "PostgreSQL on Amazon RDS, encrypted",
)
LEDGER = Element(
    "D2", "Results ledger", Kind.DATA_STORE,
    "Every result and referee decision. Add-only, each entry chained to the one before.",
    "Separate PostgreSQL database",
)
VAULT = Element(
    "D3", "Evidence vault", Kind.DATA_STORE,
    "Write-once copies of evidence, ledger entries and audit log. Nobody can delete before the end date.",
    "Amazon S3 with Object Lock",
)
PAYOUT_DB = Element(
    "D4", "Payout database", Kind.DATA_STORE,
    "ID-check result, winners' tax details, payout status. No ID copies, no bank details.",
    "PostgreSQL, encrypted, payments account",
)

# Outside partners ------------------------------------------------------------------------------

RIOT = Element(
    "X1", "Riot Games API", Kind.EXTERNAL,
    "League of Legends: tournament codes, game results sent to us when a game ends, match details.",
)
STEAM = Element(
    "X2", "Steam Web API (Valve)", Kind.EXTERNAL,
    "CS2 player profiles and ban history (VAC bans). CS2 results come from our own servers.",
)
GAME_LOGIN = Element(
    "X3", "Game-account login", Kind.EXTERNAL,
    "Steam, Riot and Battle.net confirm which game account a player owns. We never see their passwords.",
)
PAYMENT_PARTNER = Element(
    "X4", "Payment & ID partner", Kind.EXTERNAL,
    "Licensed Swiss provider: checks ID and age (KYC) and pays out prize money.",
)
BETTING_PARTNER = Element(
    "X5", "Betting partner", Kind.EXTERNAL,
    "Licensed Swiss betting operator: gets official schedules and results in real time.",
)
EMAIL = Element(
    "X6", "Email service", Kind.EXTERNAL,
    "Sends reminders and alerts. No sensitive data in messages.",
)
STREAMING = Element(
    "X7", "Streaming platforms", Kind.EXTERNAL,
    "Twitch and YouTube streams, only embedded.",
    out_of_scope=True,
)
