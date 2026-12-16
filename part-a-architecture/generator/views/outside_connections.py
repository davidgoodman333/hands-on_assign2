"""Diagram 5: every connection to an outside party, how it is protected and what happens if it fails."""

from ..c4 import C4Page, Trust
from ..catalog import (
    BETTING_PARTNER, EMAIL, GAME_CONNECTOR, GAME_LOGIN, LOGIN, PARTNER_FEED, PAYMENT_PARTNER, PAYOUTS,
    RIOT, STEAM, STREAMING, TOURNAMENTS, WEB_APP,
)

FILE_NAME = "05-outside-connections"

OURS_X, PARTNER_X, CARD_X = 60, 560, 860
WIDTH, CARD_WIDTH = 230, 760
TOP, ROW_HEIGHT, BOX_HEIGHT = 150, 165, 135

# One card per outside party: what moves, how it is protected, what happens if it fails.
CARDS = {
    "X3": (
        "The player's account ID and name. Never a password.",
        "Linked once, with OpenID Connect / OAuth 2.0 (Steam: the older OpenID 2.0). "
        "The login service checks that each answer really comes from Steam, Riot or Battle.net. "
        "One game account can be linked to only one SwissArena account.",
        "Sign-in still works (passkeys do not need Steam, Riot or Battle.net); only new links wait.",
    ),
    "X1": (
        "Tournament codes; the game result (Riot calls us); match details.",
        "API key kept in AWS Secrets Manager. "
        "A result counts only for a code we created and is then read again from Riot. "
        "Rate limit (scenario: 20 requests per second): queue, cache, codes made before each round.",
        "Matches still run. Results wait in the queue, or a referee enters them by hand from screenshots, marked "
        "\"manual\" and re-checked later. If Riot ends our access, LoL results stay manual (business risk, Part 2).",
    ),
    "X2": (
        "Ban history (VAC) for a Steam ID. We only read.",
        "API key kept in AWS Secrets Manager.",
        "Registration goes on; the check runs again before the player's first match.",
    ),
    "X4": (
        "We start ID checks and send payout orders. The partner sends check results and payment confirmations. "
        "Players show their ID and enter their bank details on the partner's own page, never with us.",
        "Mutual TLS, signed messages both ways, fixed IP addresses. "
        "Each payout amount is checked against the results ledger.",
        "Payouts and new ID checks wait; matches go on. Payouts are not urgent (days are fine).",
    ),
    "X5": (
        "Schedules and results, only after they are public. One way: the partner cannot ask us for anything.",
        "Mutual TLS + API key + fixed IP address. Every message is numbered and logged.",
        "The partner catches up from the numbered feed history. Tournaments are not affected.",
    ),
    "X6": (
        "Reminders (match time, opponent). No ID, payment or cheat data.",
        "Our sender domain is protected (SPF, DKIM, DMARC), so fake SwissArena emails are easier to spot.",
        "Messages wait in a queue; the same information is in the web app.",
    ),
    "X7": (
        "Nothing from us. The web app only embeds the public stream player.",
        "Out of scope: named, not designed.",
        "Streams stop; tournaments are not affected.",
    ),
}


def build() -> C4Page:
    page = C4Page(
        "Outside connections",
        "5 · Outside connections: what crosses the border, how it is protected, what if it fails",
        "C4 container view of every integration. Each partner is trusted only for its own job; we check every message.",
    )
    rows = 7
    zone_height = rows * ROW_HEIGHT + 30
    page.zone(Trust.TRUSTED, "Our platform", OURS_X - 30, TOP - 50, WIDTH + 60, zone_height + 20)
    page.zone(Trust.PARTLY_TRUSTED, "Partners", PARTNER_X - 30, TOP - 50, WIDTH + 60, zone_height + 20)

    def row_y(index: int) -> float:
        return TOP + index * ROW_HEIGHT

    login = page.add(LOGIN, OURS_X, row_y(0), WIDTH, BOX_HEIGHT)
    connector = page.add(GAME_CONNECTOR, OURS_X, row_y(1), WIDTH, ROW_HEIGHT + BOX_HEIGHT)
    payouts = page.add(PAYOUTS, OURS_X, row_y(3), WIDTH, BOX_HEIGHT)
    partner_feed = page.add(PARTNER_FEED, OURS_X, row_y(4), WIDTH, BOX_HEIGHT)
    tournaments = page.add(TOURNAMENTS, OURS_X, row_y(5), WIDTH, BOX_HEIGHT)
    web_app = page.add(WEB_APP, OURS_X, row_y(6), WIDTH, BOX_HEIGHT)

    partners = [GAME_LOGIN, RIOT, STEAM, PAYMENT_PARTNER, BETTING_PARTNER, EMAIL, STREAMING]
    shapes = {}
    for index, partner in enumerate(partners):
        shapes[partner.id] = page.add(partner, PARTNER_X, row_y(index), WIDTH, BOX_HEIGHT)
        page.note(_card_html(partner.id), CARD_X, row_y(index), CARD_WIDTH, BOX_HEIGHT, font_size=12)

    page.link(login, shapes["X3"], "Link request (once);\nanswer: account ID", "OpenID Connect / OAuth 2.0",
              straight="horizontal")
    page.link(connector, shapes["X1"], "Creates codes,\nreads match details", "HTTPS + API key",
              straight="horizontal", at=row_y(1) + 35)
    page.link(shapes["X1"], connector, "Game result\nwhen a game ends", "HTTPS callback",
              straight="horizontal", at=row_y(1) + 100)
    page.link(connector, shapes["X2"], "Ban check", "HTTPS + API key", straight="horizontal")
    page.link(payouts, shapes["X4"], "ID checks,\npayout orders", straight="horizontal", at=row_y(3) + 35)
    page.link(shapes["X4"], payouts, "Check results,\nconfirmations", "mutual TLS, signed",
              straight="horizontal", at=row_y(3) + 100)
    page.link(partner_feed, shapes["X5"], "Published schedules\nand results", "mutual TLS + API key",
              straight="horizontal")
    page.link(tournaments, shapes["X6"], "Reminders", "HTTPS", straight="horizontal")
    page.link(web_app, shapes["X7"], "Embeds public\nstream player", out_of_scope=True, straight="horizontal")
    return page


def _card_html(partner_id: str) -> str:
    what, protection, if_it_fails = CARDS[partner_id]
    return (
        f"<b>What crosses:</b> {what}<br>"
        f"<b>Protection:</b> {protection}<br>"
        f"<b>If it fails:</b> {if_it_fails}"
    )
