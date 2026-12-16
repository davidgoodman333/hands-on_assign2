"""Diagram 2: containers and core-app components (C4 levels 2 and 3)."""

from ..c4 import C4Page, Element, Kind, Trust
from ..catalog import (
    ACCESS, ANTI_CHEAT, BETTING_PARTNER, CHEAT_HELPER, GAME_CONNECTOR, GAME_LOGIN, LEDGER, LOGIN,
    MAIN_DB, MATCH_SERVERS, PARTNER_FEED, PAYMENT_PARTNER, PAYOUT_DB, PAYOUTS, RESULTS, RIOT, STAFF,
    STAFF_CONSOLE, STEAM, TOURNAMENTS, VAULT, WEB_APP,
)

FILE_NAME = "02-components"

USERS = Element(
    "P1,P2,P4,P5", "Players, organizers, sponsors, spectators", Kind.PERSON,
    "Use the web app. Spectators need no account.",
)

# Column x positions and row y positions of the grid.
COL = [100, 410, 720, 1030]
PARTNER_X = 1400
WIDTH = 220


def build() -> C4Page:
    page = C4Page(
        "Components",
        "2 · Components: the parts of the platform and how they connect",
        "C4 level 2 (containers) with the core app opened up to show its modules (level 3). "
        "IDs match the README and the threat model.",
    )
    _zones(page)

    users = page.add(USERS, COL[0] + 5, 150)
    game_login = page.add(GAME_LOGIN, COL[1], 190, WIDTH, 120)
    staff = page.add(STAFF, COL[2] + 5, 150, description="Referees, admins and finance staff.")
    helper = page.add(CHEAT_HELPER, COL[3], 180, WIDTH, 140)

    web_app = page.add(WEB_APP, COL[0], 450, WIDTH, 110)
    login = page.add(LOGIN, COL[1], 450, WIDTH, 110)
    staff_console = page.add(STAFF_CONSOLE, COL[2], 450, WIDTH, 110)

    page.boundary("Core app: one program, modules inside", 60, 600, 1230, 330, align="center")
    access = page.add(ACCESS, COL[0], 640, COL[3] + WIDTH - COL[0], 70, description=(
        "Every request passes here first: who is it, which role, which organizer and tournament? "
        "Every change is logged to D3."
    ))
    tournaments = page.add(TOURNAMENTS, COL[0], 770, WIDTH, 130)
    results = page.add(RESULTS, COL[1], 770, WIDTH, 130)
    anti_cheat = page.add(ANTI_CHEAT, COL[2], 770, WIDTH, 130)
    connector = page.add(GAME_CONNECTOR, COL[3], 770, WIDTH, 130)

    main_db = page.add(MAIN_DB, COL[0], 970, WIDTH, 130)
    ledger = page.add(LEDGER, COL[1], 970, WIDTH, 130)
    vault = page.add(VAULT, COL[2], 970, WIDTH, 130)
    match_servers = page.add(MATCH_SERVERS, COL[3], 970, WIDTH, 130)

    partner_feed = page.add(PARTNER_FEED, COL[3], 1150, WIDTH, 110)
    page.boundary("Payments area: separate AWS account", COL[3] - 20, 1290, WIDTH + 40, 340)
    payouts = page.add(PAYOUTS, COL[3], 1330, WIDTH, 120)
    payout_db = page.add(PAYOUT_DB, COL[3], 1480, WIDTH, 130)

    riot = page.add(RIOT, PARTNER_X, 770, WIDTH, 130)
    steam = page.add(STEAM, PARTNER_X, 970, WIDTH, 130)
    betting = page.add(BETTING_PARTNER, PARTNER_X, 1150, WIDTH, 110)
    payment = page.add(PAYMENT_PARTNER, PARTNER_X, 1330, WIDTH, 120)

    page.note(
        "<b>Not drawn here:</b> all traffic to the web app, staff console and core app first passes the "
        "<b>Front door (C1)</b>: content delivery network, web firewall and DDoS protection (diagram 6). "
        "Only the login service and the CS2 match servers have their own public address. "
        "Finance approvals travel from the staff console through the core app; the payout service (C11) "
        "checks the finance officer's own pass itself.",
        COL[0], 1480, 520, 130,
    )

    # People and sign-in
    page.link(users, web_app, "Uses (HTTPS)", straight="vertical", label_position=-0.3)
    page.link(staff, staff_console, "Uses (HTTPS)", straight="vertical", label_position=-0.3)
    page.link(web_app, login, "Sign-in", straight="horizontal")
    page.link(staff_console, login, "Staff sign-in\n(security key)", straight="horizontal")
    page.link(login, game_login, "Confirms\ngame account", straight="vertical")

    # Everything enters the core app through the access check
    page.link(web_app, access, "API calls with token", straight="vertical", label_position=-0.5)
    page.link(staff_console, access, "API calls with token", straight="vertical", label_position=-0.5)
    page.link(helper, access, "Uploads screenshots\nand program lists", straight="vertical")

    # Inside the core app
    page.link(connector, results, "Verified results", exit=(0.5, 0), entry=(0.5, 0),
              waypoints=[(COL[3] + WIDTH / 2, 740), (COL[1] + WIDTH / 2, 740)])
    page.link(anti_cheat, results, "Cheat\nflags", straight="horizontal")
    page.link(results, tournaments, "Official\nresult", straight="horizontal")

    # Data stores
    page.link(tournaments, main_db, "Reads and\nwrites", straight="vertical")
    page.link(results, ledger, "Adds entries\n(never edits)", straight="vertical")
    page.link(anti_cheat, vault, "Stores evidence", straight="vertical")
    page.link(results, vault, "Write-once\ncopy", exit=(1, 0.88), entry=(0, 0.5),
              waypoints=[(COL[2] - 45, 884), (COL[2] - 45, 1035)], label_position=0.4)

    # Game side
    page.link(match_servers, connector, "Score and replay,\nsigned", straight="vertical")
    page.link(connector, riot, "Codes and\nmatch details", "HTTPS + API key", straight="horizontal", at=795)
    page.link(riot, connector, "Game result\nwhen a game ends", "HTTPS callback", straight="horizontal", at=850)
    page.link(connector, steam, "Ban check", exit=(1, 0.85), entry=(0, 0.5),
              waypoints=[(COL[3] + WIDTH + 45, 880), (COL[3] + WIDTH + 45, 1035)], label_position=0.5)

    # Partners and money
    page.link(tournaments, partner_feed, "Published schedules and results", exit=(0, 0.8), entry=(0, 0.5),
              waypoints=[(COL[0] - 25, 874), (COL[0] - 25, 1205)], label_position=0.5)
    page.link(partner_feed, betting, "Real-time feed", "mutual TLS", straight="horizontal")
    page.link(results, payouts, "Final standings (read-only)", exit=(0, 0.92), entry=(0, 0.5),
              waypoints=[(COL[1] - 45, 890), (COL[1] - 45, 1390)], label_position=0.55)
    page.link(payouts, payout_db, "Status", straight="vertical")
    page.link(payouts, tournaments, "ID and age check passed: yes / no only", exit=(0, 0.25), entry=(1, 0.85),
              waypoints=[(340, 1360), (340, 880.5)], label_position=-0.25)
    page.link(tournaments, payouts, "Start ID check (player reference only)", exit=(1, 0.95), entry=(0, 0.75),
              waypoints=[(330, 893.5), (330, 1420)], label_position=0.27)
    page.link(payouts, payment, "ID checks,\npayouts", "mutual TLS", straight="horizontal", at=1358)
    page.link(payment, payouts, "Check results,\nconfirmations", "mutual TLS, signed",
              straight="horizontal", at=1420)
    return page


def _zones(page: C4Page) -> None:
    top_zones = [
        (Trust.NOT_TRUSTED, "Internet"),
        (Trust.PARTLY_TRUSTED, "Login partners"),
        (Trust.TRUSTED, "SwissArena staff"),
        (Trust.NOT_TRUSTED, "Players' PCs"),
    ]
    for column, (trust, title) in zip(COL, top_zones):
        page.zone(trust, title, column - 20, 110, WIDTH + 40, 250)
    page.zone(Trust.TRUSTED, "Our platform on AWS", 40, 410, 1270, 1240, label_left=200)
    page.zone(Trust.PARTLY_TRUSTED, "Partners", PARTNER_X - 20, 730, WIDTH + 40, 750)
