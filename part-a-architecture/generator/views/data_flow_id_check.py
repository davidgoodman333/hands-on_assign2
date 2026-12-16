"""Diagram 3b: the ID and age check, from sign-up to check-in (C4 dynamic). The fix for the fake-ID case."""

from ..c4 import C4Page, Element, Kind, Trust
from ..catalog import MAIN_DB, PAYMENT_PARTNER, PAYOUT_DB, PAYOUTS, TOURNAMENTS, WEB_APP
from .data_flow import steps_html

FILE_NAME = "03b-data-flow-id-and-age-check"

PLAYER = Element("P1", "Player", Kind.PERSON, "Wants to play a prize tournament.")

COL = [60, 390, 720, 1050, 1420]
ROW = [230, 480]
WIDTH, HEIGHT = 230, 130

STEPS = [
    ("1", "A player signs up for a prize tournament in the web app."),
    ("2", "The request reaches the tournament module only through the access check (C8): pass, role, scope."),
    ("3", "The tournament module reads the player's profile: no \"ID check passed\" flag yet, "
          "so check-in for this tournament stays closed."),
    ("4", "It asks the payout service to start a check. It sends only the player's reference, no personal data."),
    ("5", "The payout service opens a check with the partner."),
    ("6", "The web app sends the player to the partner's own page: ID, selfie and bank details go only to the "
          "partner, never through SwissArena."),
    ("7", "The partner sends a signed result: passed or failed, date of birth, its reference. The payout service "
          "accepts it only with a valid signature and only for a check it opened itself."),
    ("8", "The payout service stores only this result (no ID copies, no bank details) "
          "and applies the age rule (set in Part 1.3)."),
    ("9", "It tells the tournament module only \"ID and age check passed: yes / no\"."),
    ("10", "Yes: the flag is set and check-in opens. No: the player cannot check in to prize tournaments."),
    ("11", "Before any payout (diagram 3, step 13) the payout service reads its own record again, "
           "so a flag changed in the main database alone releases no money."),
    ("", "<i>Done once per player, before the first prize match. Very big open qualifiers may move steps 3 to 10 "
         "to the prize stage, for example the last 64 (ADR-4).</i>"),
]


def build() -> C4Page:
    page = C4Page(
        "Data flow ID check",
        "3b · Data flow: ID and age check, from sign-up to check-in",
        "C4 dynamic diagram. The fix for the pilot case of a 16-year-old with a fake ID. "
        "Numbers give the order of the steps, the box below explains each one.",
    )
    page.zone(Trust.NOT_TRUSTED, "Player's device", COL[0] - 20, 160, WIDTH + 40, 280)
    page.zone(Trust.TRUSTED, "Our platform", COL[1] - 30, 160, COL[3] - COL[1] + WIDTH + 60, 490)
    page.zone(Trust.PARTLY_TRUSTED, "Partner", COL[4] - 20, 160, WIDTH + 40, 490)
    page.boundary("Payments account", COL[3] - 15, ROW[0] - 35, WIDTH + 30, ROW[1] - ROW[0] + HEIGHT + 55)

    player = page.add(PLAYER, COL[0] + 10, 200, key="P1-player")
    web_app = page.add(WEB_APP, COL[1], ROW[0], WIDTH, HEIGHT)
    tournaments = page.add(TOURNAMENTS, COL[2], ROW[0], WIDTH, HEIGHT)
    main_db = page.add(MAIN_DB, COL[2], ROW[1], WIDTH, HEIGHT,
                       description="Player profile: \"ID check passed\" yes / no flag. No ID data.")
    payouts = page.add(PAYOUTS, COL[3], ROW[0], WIDTH, HEIGHT)
    payout_db = page.add(PAYOUT_DB, COL[3], ROW[1], WIDTH, HEIGHT)
    partner = page.add(PAYMENT_PARTNER, COL[4], ROW[0], WIDTH, HEIGHT)

    page.link(player, web_app, "1 Signs up", straight="horizontal")
    page.link(web_app, tournaments, "2 Request\n+ pass", straight="horizontal")
    page.link(tournaments, main_db, "3 Reads flag\n10 Sets flag", straight="vertical")
    page.link(tournaments, payouts, "4 Start\ncheck", straight="horizontal", at=ROW[0] + 30)
    page.link(payouts, partner, "5 Open\ncheck", "mutual TLS", straight="horizontal", at=ROW[0] + 30)
    # Step 6 runs below our platform: the player's ID never passes through SwissArena.
    page.link(player, partner, "6 Shows ID and selfie, enters bank details: on the partner's own page, never with us",
              exit=(0.5, 1), entry=(0.5, 1),
              waypoints=[(COL[0] + 10 + 105, 690), (COL[4] + WIDTH / 2, 690)])
    page.link(partner, payouts, "7 Signed\nresult", "mutual TLS", straight="horizontal", at=ROW[0] + 100)
    page.link(payouts, payout_db, "8 Stores result\n11 Reads it again\nbefore any payout", straight="vertical")
    page.link(payouts, tournaments, "9 Passed:\nyes / no only", straight="horizontal", at=ROW[0] + 100)

    page.note(steps_html(STEPS), COL[0], 740, COL[4] + WIDTH - COL[0], 310)
    return page
