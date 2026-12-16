"""Diagram 4: how people and partner systems log in, and what each role may do."""

from ..c4 import C4Page, Element, Kind, Trust
from ..catalog import (
    ACCESS, BETTING_PARTNER, GAME_LOGIN, LOGIN, MAIN_DB, PARTNER_FEED, PAYMENT_PARTNER, PAYOUTS,
    STAFF, STAFF_CONSOLE, VAULT, WEB_APP,
)

FILE_NAME = "04-logins-and-roles"

PLAYERS_AND_ORGANIZERS = Element(
    "P1,P2", "Players & organizers", Kind.PERSON,
    "Sign in with a passkey. Game account (Steam, Riot or Battle.net) linked once.",
)

COL = [60, 390, 720, 1050, 1380]
WIDTH = 230


def build() -> C4Page:
    page = C4Page(
        "Logins and roles",
        "4 · Logins and roles: who gets in, how, and what they may do",
        "Three doors: players and organizers, staff, partner systems. Every request is then checked by role AND scope.",
    )
    page.zone(Trust.PARTLY_TRUSTED, "Login partners", COL[2] - 20, 100, WIDTH + 40, 160)
    page.zone(Trust.NOT_TRUSTED, "Internet", COL[0] - 30, 270, WIDTH + 40, 260)
    page.zone(Trust.TRUSTED, "SwissArena staff", COL[0] - 30, 640, WIDTH + 40, 260)
    page.zone(Trust.PARTLY_TRUSTED, "Partners", COL[0] - 30, 920, WIDTH + 40, 340)
    page.zone(Trust.TRUSTED, "Our platform", COL[1] - 30, 270, COL[4] - COL[1] + WIDTH + 60, 990)

    game_login = page.add(GAME_LOGIN, COL[2], 135, WIDTH, 115)
    people = page.add(PLAYERS_AND_ORGANIZERS, COL[0] - 10, 310)
    staff = page.add(STAFF, COL[0] - 10, 680, description="Referees, platform admins and finance officers.")
    betting = page.add(BETTING_PARTNER, COL[0] - 10, 960, WIDTH - 20, 130)
    payment = page.add(PAYMENT_PARTNER, COL[0] - 10, 1110, WIDTH - 20, 130)

    web_app = page.add(WEB_APP, COL[1], 330, WIDTH, 120)
    staff_console = page.add(STAFF_CONSOLE, COL[1], 730, WIDTH, 120)
    partner_feed = page.add(PARTNER_FEED, COL[1], 960, WIDTH, 130)
    payouts = page.add(PAYOUTS, COL[1], 1110, WIDTH, 130)

    login = page.add(LOGIN, COL[2], 480, WIDTH, 200, description=(
        "Two separate account pools.\n"
        "Players & organizers: passkey, counts as two factors. No passwords. Game account linked once.\n"
        "Staff: invite only, security key.\n"
        "Passes (tokens) last 15 minutes."
    ))
    access = page.add(ACCESS, COL[3], 330, WIDTH, 520, description=(
        "For every request:\n\n"
        "1. Is the pass valid?\n\n"
        "2. Does the role allow this action?\n\n"
        "3. Is it inside the user's own organizer, team or tournament?\n\n"
        "4. Dangerous action (bracket change after the start, overturn, big payout, staff role change)? Then a second person must approve.\n\n"
        "5. Write who, what, when, why to the audit log."
    ))
    roles_db = page.add(MAIN_DB, COL[4], 360, WIDTH, 130, description="Holds each user's roles and scopes.")
    vault = page.add(VAULT, COL[4], 640, WIDTH, 140,
                     description="Audit log is stored write-once: nobody can edit or delete it.")

    page.link(people, web_app, "1 Opens", straight="horizontal")
    page.link(web_app, login, "2 Sign-in", exit=(0.5, 1), entry=(0, 0.3),
              waypoints=[(COL[1] + WIDTH / 2, 540)])
    page.link(login, game_login, "3 First time only:\nlinks game account", straight="vertical", label_position=0.55)
    page.link(web_app, access, "4 Request + pass", straight="horizontal", at=360)

    page.link(staff, staff_console, "Opens", straight="horizontal")
    page.link(staff_console, login, "Staff sign-in\n(security key)", exit=(0.5, 0), entry=(0, 0.75),
              waypoints=[(COL[1] + WIDTH / 2, 630)])
    page.link(staff_console, access, "Request + pass", straight="horizontal", at=820)

    page.link(access, roles_db, "Reads roles\nand scopes", straight="horizontal")
    page.link(access, vault, "Audit log", straight="horizontal")

    page.link(partner_feed, betting, "Pushes\npublished data", "mutual TLS,\nAPI key, fixed IP", straight="horizontal")
    page.link(payment, payouts, "Signed\nmessages", "mutual TLS", straight="horizontal")

    page.note(
        "<b>Separation of duties:</b> referees decide results, finance approves money, admins run the platform. "
        "Nobody can do two of these, so one person (or one stolen account) cannot fix a match <i>and</i> pay for it."
        "<br><br><b>Who gives out roles:</b> staff roles only by a platform admin, approved by a second admin, "
        "never to oneself, one staff role per person. Organizers invite helpers only into their own organization. "
        "Every role change is logged and raises an alert. The full table of who may do what follows this diagram.",
        COL[2], 960, COL[4] + WIDTH - COL[2], 120, font_size=13,
    )
    return page

