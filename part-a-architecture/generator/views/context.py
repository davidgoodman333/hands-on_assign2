"""Diagram 1: system context with trust boundaries (C4 level 1)."""

from ..c4 import C4Page, Trust
from ..catalog import (
    BETTING_PARTNER, EMAIL, GAME_LOGIN, ORGANIZERS, PAYMENT_PARTNER, PLATFORM, PLAYERS, RIOT,
    SPECTATORS, SPONSORS, STAFF, STEAM, STREAMING,
)

FILE_NAME = "01-context"

# The platform box; arrows attach to it at absolute heights (see _on_platform).
PLATFORM_Y = 230
PLATFORM_HEIGHT = 460


def _on_platform(y: float) -> float:
    """Turn an absolute height on the platform box into draw.io's 0-1 position."""
    return round((y - PLATFORM_Y) / PLATFORM_HEIGHT, 4)


def build() -> C4Page:
    page = C4Page(
        "Context",
        "1 · System context: who uses SwissArena GG and whom it talks to",
        "C4 level 1. Colours show how far we trust each side; every arrow that leaves a zone crosses a trust boundary.",
    )
    page.zone(Trust.NOT_TRUSTED, "Outside users and their devices", 30, 110, 300, 920)
    page.zone(Trust.TRUSTED, "SwissArena GG: platform and staff (every action logged)", 400, 110, 400, 920)
    page.zone(Trust.PARTLY_TRUSTED, "Partners: trusted only for their own job, every message checked",
              900, 110, 300, 920)

    players = page.add(PLAYERS, 70, 160)
    organizers = page.add(ORGANIZERS, 70, 375)
    sponsors = page.add(SPONSORS, 70, 590)
    spectators = page.add(SPECTATORS, 70, 805)

    platform = page.add(PLATFORM, 460, PLATFORM_Y, 280, PLATFORM_HEIGHT)
    staff = page.add(STAFF, 495, 790)

    # Arrows point from the side that starts the exchange; answers flow back on the same arrow.
    # Riot and the payment partner also contact us on their own, so they get a second arrow
    # pointing in. Each tuple: outgoing text, where it leaves the platform, incoming text (or None),
    # where the incoming arrow enters the platform.
    partners = [
        (RIOT, "Creates codes,\nreads match details", 250,
         "Sends game results\nwhen a game ends", 292),
        (STEAM, "Checks CS2\nban history", 340, None, None),
        (GAME_LOGIN, "Confirms players'\ngame accounts", 440, None, None),
        (PAYMENT_PARTNER, "Orders ID checks\nand payouts", 515,
         "Sends check results\nand confirmations", 560),
        (BETTING_PARTNER, "Sends published\nschedules and results", 600, None, None),
        (EMAIL, "Sends reminders", 635, None, None),
        (STREAMING, "Embeds streams", 668, None, None),
    ]
    for index, (partner, text, out_y, back_text, back_y) in enumerate(partners):
        shape = page.add(partner, 930, 165 + index * 120, 240, 108)
        entry_y = 0.3 if back_text else 0.5
        page.link(platform, shape, text, direct=True, out_of_scope=partner.out_of_scope,
                  exit=(1, _on_platform(out_y)), entry=(0, entry_y), label_position=0.3)
        if back_text:
            page.link(shape, platform, back_text, direct=True,
                      exit=(0, 0.75), entry=(1, _on_platform(back_y)))

    page.link(players, platform, "Signs up, plays,\nconfirms results", direct=True,
              exit=(1, 0.5), entry=(0, _on_platform(402)))
    page.link(organizers, platform, "Sets up and runs\ntournaments", direct=True,
              exit=(1, 0.5), entry=(0, _on_platform(474)))
    page.link(sponsors, platform, "Checks reach\nnumbers", direct=True, out_of_scope=True,
              exit=(1, 0.5), entry=(0, _on_platform(546)))
    page.link(spectators, platform, "Follows brackets\nand live scores", direct=True,
              exit=(1, 0.5), entry=(0, _on_platform(618)))
    page.link(staff, platform, "Judges matches,\napproves payouts", straight="vertical")
    return page
