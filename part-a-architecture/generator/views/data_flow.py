"""Diagram 3: the security-critical data flow from game result to prize payout (C4 dynamic)."""

from ..c4 import C4Page, Element, Kind, Trust
from ..catalog import (
    ANTI_CHEAT, BETTING_PARTNER, CHEAT_HELPER, GAME_CONNECTOR, LEDGER, MATCH_SERVERS, PARTNER_FEED,
    PAYMENT_PARTNER, PAYOUTS, RESULTS, RIOT, TOURNAMENTS, VAULT,
)

FILE_NAME = "03-data-flow-result-to-payout"

REFEREE = Element("P3", "Referee", Kind.PERSON, "Staff role. Judges disputes and flagged matches.")
FINANCE = Element("P3", "Finance officer", Kind.PERSON, "Staff role. Approves payouts.")

COL = [60, 390, 720, 1050, 1420]
ROW = [400, 660, 920]
WIDTH, HEIGHT = 230, 130

STEPS = [
    ("1", "During the match, the anti-cheat helper sends screenshots and the list of running programs."),
    ("2", "Evidence is stored write-once in the vault. Its fingerprint (hash) is kept with it."),
    ("3a", "LoL: when the game ends, Riot sends the result to our game connector."),
    ("3b", "CS2: our match server sends the signed final score and the replay file. "
           "At a LAN venue an on-site referee must also confirm the score (ADR-2)."),
    ("4", "The game connector passes on only results it can check: a code we created or a server we run. "
          "LoL results are read again from Riot."),
    ("5", "Anti-cheat adds its flags for this match."),
    ("6", "Match results adds a ledger entry, chained to the one before, plus a write-once copy in the vault."),
    ("7", "Disputed or flagged? A referee checks the evidence and signs a decision. "
          "It is a new entry; nothing is overwritten."),
    ("8", "The official result moves the bracket."),
    ("9-10", "Once it is public, the result goes to the betting partner within seconds. Never earlier."),
    ("11", "After the final, the payout service gets the final standings (read-only)."),
    ("12", "Finance approves. Payouts above 1,000 CHF need a second person."),
    ("13", "The payment partner pays only players whose ID and age check has passed."),
    ("14", "The partner confirms. The payout record points to the ledger entry it paid, "
           "so the chain from game to money can be checked end to end."),
]


def build() -> C4Page:
    page = C4Page(
        "Data flow",
        "3 · Data flow: from game result to prize payout (chain of custody)",
        "C4 dynamic diagram. Numbers give the order of the steps, the box below explains each one.",
    )
    _zones(page)

    helper = page.add(CHEAT_HELPER, COL[0], ROW[0], WIDTH, HEIGHT)
    riot = page.add(RIOT, COL[0], ROW[1], WIDTH, HEIGHT)
    match_servers = page.add(MATCH_SERVERS, COL[0], ROW[2], WIDTH, HEIGHT)

    anti_cheat = page.add(ANTI_CHEAT, COL[1], ROW[0], WIDTH, HEIGHT)
    connector = page.add(GAME_CONNECTOR, COL[1], ROW[1], WIDTH, HEIGHT)
    vault = page.add(VAULT, COL[2], ROW[0], WIDTH, HEIGHT)
    results = page.add(RESULTS, COL[2], ROW[1], WIDTH, HEIGHT)
    ledger = page.add(LEDGER, COL[2], ROW[2], WIDTH, HEIGHT)
    partner_feed = page.add(PARTNER_FEED, COL[3], ROW[0], WIDTH, HEIGHT)
    tournaments = page.add(TOURNAMENTS, COL[3], ROW[1], WIDTH, HEIGHT)
    payouts = page.add(PAYOUTS, COL[3], ROW[2], WIDTH, HEIGHT)

    betting = page.add(BETTING_PARTNER, COL[4], ROW[0], WIDTH, HEIGHT)
    payment = page.add(PAYMENT_PARTNER, COL[4], ROW[2], WIDTH, HEIGHT)

    referee = page.add(REFEREE, COL[3] + 10, 120, key="P3-referee")
    finance = page.add(FINANCE, COL[3] + 10, 1160, key="P3-finance")

    page.link(helper, anti_cheat, "1 Evidence", straight="horizontal")
    page.link(anti_cheat, vault, "2 Stored\nwrite-once", straight="horizontal")
    page.link(riot, connector, "3a LoL result", straight="horizontal", at=ROW[1] + 40)
    page.link(match_servers, connector, "3b CS2 score\n+ replay", exit=(1, 0.5), entry=(0, 0.8),
              waypoints=[(COL[1] - 50, ROW[2] + 65), (COL[1] - 50, ROW[1] + 104)], label_position=0.29)
    page.link(connector, results, "4 Checked\nresult", straight="horizontal")
    page.link(anti_cheat, results, "5 Cheat\nflags", exit=(1, 0.85), entry=(0, 0.2),
              waypoints=[(COL[2] - 50, ROW[0] + 110.5), (COL[2] - 50, ROW[1] + 26)])
    page.link(results, ledger, "6 Ledger entry", straight="vertical")
    page.link(results, vault, "6 Write-once\ncopy", straight="vertical")
    page.link(referee, results, "7 Decision", exit=(0, 0.8), entry=(1, 0.25),
              waypoints=[(COL[3] - 50, 280), (COL[3] - 50, ROW[1] + 32.5)])
    page.link(results, tournaments, "8 Official\nresult", straight="horizontal")
    page.link(tournaments, partner_feed, "9 Published", straight="vertical")
    page.link(partner_feed, betting, "10 Real-time\nfeed", straight="horizontal")
    page.link(results, payouts, "11 Final\nstandings", exit=(1, 0.85), entry=(0, 0.5),
              waypoints=[(COL[3] - 50, ROW[1] + 110.5), (COL[3] - 50, ROW[2] + 65)])
    page.link(finance, payouts, "12 Approves", straight="vertical")
    page.link(payouts, payment, "13 Payout order", straight="horizontal", at=ROW[2] + 40)
    page.link(payment, payouts, "14 Confirmed", straight="horizontal", at=ROW[2] + 95)

    page.note(steps_html(STEPS), COL[0], 1120, 940, 330)
    return page


def _zones(page: C4Page) -> None:
    page.zone(Trust.NOT_TRUSTED, "Player's PC", COL[0] - 20, ROW[0] - 45, WIDTH + 40, HEIGHT + 65)
    page.zone(Trust.PARTLY_TRUSTED, "Riot", COL[0] - 20, ROW[1] - 45, WIDTH + 40, HEIGHT + 65)
    page.zone(Trust.TRUSTED, "Our CS2 servers on AWS (at a LAN venue: only partly trusted)",
              COL[0] - 20, ROW[2] - 75, WIDTH + 40, HEIGHT + 95)
    page.zone(Trust.TRUSTED, "Our platform", COL[1] - 30, ROW[0] - 50,
              COL[3] - COL[1] + WIDTH + 60, ROW[2] - ROW[0] + HEIGHT + 80)
    page.zone(Trust.PARTLY_TRUSTED, "Partners", COL[4] - 20, ROW[0] - 50, WIDTH + 40, ROW[2] - ROW[0] + HEIGHT + 80)
    page.zone(Trust.TRUSTED, "Staff", COL[3] - 20, 80, WIDTH + 40, 260)
    page.zone(Trust.TRUSTED, "Staff", COL[3] - 20, 1120, WIDTH + 40, 260)
    page.boundary("Payments account", COL[3] - 15, ROW[2] - 35, WIDTH + 30, HEIGHT + 50)


def steps_html(steps: list[tuple[str, str]]) -> str:
    """The numbered list of steps below a dynamic diagram (also used by diagram 3b)."""
    rows = "".join(
        f'<tr><td style="vertical-align:top;padding:2px 8px 2px 0"><b>{number}</b></td>'
        f'<td style="padding:2px 0">{text}</td></tr>'
        for number, text in steps
    )
    return f'<b style="font-size:13px">The steps in plain words</b><table style="margin-top:6px">{rows}</table>'
