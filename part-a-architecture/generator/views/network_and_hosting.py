"""Diagram 6: where everything runs, and how the network stops DDoS and failures (C4 deployment)."""

from ..c4 import C4Page, Element, Kind, Trust
from ..catalog import (
    CHEAT_HELPER, FRONT_DOOR, LEDGER, LOGIN, MAIN_DB, MATCH_SERVERS, PARTNER_FEED, PAYOUT_DB, PAYOUTS,
    STAFF, VAULT,
)

FILE_NAME = "06-network-and-hosting"

USERS = Element("P1,P2,P5", "Players, organizers, spectators", Kind.PERSON, "Browsers and phones.")
PLAYERS_IN_MATCH = Element(
    "P1", "Players in a CS2 match", Kind.PERSON,
    "Their game connects straight to the match server.",
)
CORE_APP = Element(
    "C5-C9", "Core app", Kind.CONTAINER,
    "Modules C5-C9 in one program. 2 to 20 copies over 3 data centres; more start before finals.",
    "Amazon ECS on AWS Fargate",
)
PARTNERS = Element(
    "X1-X6", "Partners", Kind.EXTERNAL,
    "Riot, Steam, game-account login, payment & ID partner, betting partner, email service. See diagram 5.",
)

DDOS_NOTE = (
    "<b style='font-size:13px'>Against DDoS (March 2024) and 10x finals traffic</b><br><br>"
    "<b>1.</b> Website and app traffic enters through the front door. Our app servers accept traffic only "
    "from it. Only the AWS-run login service and the CS2 match servers have their own public address.<br><br>"
    "<b>2.</b> Public pages and live scores are cached for a few seconds, so most of the 50,000 finals "
    "viewers never reach our servers.<br><br>"
    "<b>3.</b> Web firewall: rate limits per address, bot rules.<br><br>"
    "<b>4.</b> Before finals the core app is scaled up on a schedule, not left to auto-scaling.<br><br>"
    "<b>5.</b> CS2 servers are separate: an attack on the website does not stop a running match. "
    "An attack on one match server is still possible; the match then moves to a new server.<br><br>"
    "<b>6.</b> A status page on separate hosting keeps players informed."
)


def build() -> C4Page:
    page = C4Page(
        "Network and hosting",
        "6 · Network and hosting: where everything runs",
        "C4 deployment diagram. White boxes with a grey border are places where things run. "
        "Data is stored in Zurich, backups in Frankfurt; only public pages are cached at the edge.",
    )
    page.zone(Trust.NOT_TRUSTED, "Internet", 20, 110, 270, 500)
    page.zone(Trust.TRUSTED, "Staff", 20, 640, 270, 260)
    page.zone(Trust.PARTLY_TRUSTED, "Venue network", 20, 930, 270, 330)
    page.zone(Trust.NOT_TRUSTED, "Internet", 20, 1290, 270, 270)
    page.zone(Trust.TRUSTED, "Our AWS accounts", 310, 110, 1050, 1450, label_left=280)
    page.zone(Trust.PARTLY_TRUSTED, "Partners", 1380, 110, 270, 950)

    users = page.add(USERS, 50, 160)
    helper = page.add(CHEAT_HELPER, 40, 410, 230, 150)
    staff = page.add(STAFF, 50, 690, description="Laptops with security keys.")
    page.node("LAN venue", "venue servers", 35, 970, 240, 270)
    lan_servers = page.add(MATCH_SERVERS, 50, 1030, 210, 190, key="C13-lan", description=(
        "Local CS2 servers. Keep results and replays on site and send them when the internet works. "
        "Backup mobile internet."
    ))
    players_in_match = page.add(PLAYERS_IN_MATCH, 50, 1335, key="P1-game")

    page.node("AWS edge locations", "worldwide", 330, 150, 240, 1110)
    front_door = page.add(FRONT_DOOR, 350, 200, 200, 1030, description=(
        "Website and app traffic enters here.\n\n"
        "Caches public pages and live scores.\n\n"
        "Web firewall filters attacks.\n\n"
        "DDoS shield absorbs floods (AWS Shield Standard, included)."
    ))

    page.node("AWS Region Zurich", "eu-central-2", 600, 150, 740, 1250)
    page.node("Platform account", "AWS account", 620, 190, 700, 700)
    page.node("Private network over 3 data centres", "Amazon VPC", 640, 230, 660, 460)
    page.node("App subnets (private)", "behind a load balancer", 660, 270, 620, 190)
    core_app = page.add(CORE_APP, 680, 320, 260, 130)
    partner_feed = page.add(PARTNER_FEED, 1000, 320, 260, 130,
                            description="Pushes published data to the betting partner.")
    page.node("Data subnets (no internet access)", "", 660, 480, 620, 190)
    main_db = page.add(MAIN_DB, 680, 520, 280, 130,
                       description="Primary + standby in another data centre. Point-in-time backups.")
    ledger = page.add(LEDGER, 1000, 520, 260, 130, description="Same setup, own database and own access rights.")
    page.add(LOGIN, 680, 720, 280, 150, description="AWS-run service. Browsers reach it at its own protected address.")
    page.add(VAULT, 1000, 720, 260, 150,
             description="Reached only privately. Object Lock: no deletion before the end date, not even by admins.")

    page.node("Game server network", "separate VPC", 620, 920, 330, 300)
    aws_servers = page.add(MATCH_SERVERS, 640, 970, 290, 230, key="C13-aws", description=(
        "Started per match. Players connect straight to them; the address goes only to checked-in players. "
        "Signed results go through the front door: no private path into the platform."
    ))
    page.node("Payments account", "separate AWS account", 970, 920, 350, 300)
    payouts = page.add(PAYOUTS, 990, 960, 310, 110, description="Only outside connection: the payment & ID partner.")
    page.add(PAYOUT_DB, 990, 1085, 310, 120)

    page.node("Log & backup account", "separate AWS account", 620, 1250, 700, 110)
    page.note(
        "Copies of all AWS activity logs (AWS CloudTrail) and all backups. "
        "Production admins can neither change nor delete them.",
        640, 1290, 660, 50, font_size=12,
    )
    page.node("AWS Region Frankfurt", "eu-central-1, disaster recovery", 600, 1430, 740, 110)
    page.note(
        "Encrypted copies of database backups and of the evidence vault. "
        "If Zurich fails, we restore here (hours, not minutes).",
        620, 1470, 700, 50, font_size=12,
    )

    partners = page.add(PARTNERS, 1400, 250, 230, 800)
    page.note(DDOS_NOTE, 1380, 1080, 270, 480, font_size=12)

    page.link(users, front_door, "Web (HTTPS)", straight="horizontal")
    page.link(helper, front_door, "Evidence\nuploads", straight="horizontal")
    page.link(staff, front_door, "Staff console,\nsecurity key", straight="horizontal")
    page.link(lan_servers, front_door, "Results and\nreplays", straight="horizontal")
    page.link(aws_servers, front_door, "Signed results\nand replays", straight="horizontal", at=1040)
    # Game traffic goes around the front door, up the gap between the edge node and the Zurich node.
    page.link(players_in_match, aws_servers, "Game traffic, straight to the server\n(not through the front door)",
              exit=(1, 0.5), entry=(0, 0.85), waypoints=[(585, 1435), (585, 1165.5)], label_position=-0.5)
    page.link(front_door, core_app, "Only way in", straight="horizontal")
    page.link(core_app, partner_feed, "Published\nonly", straight="horizontal")
    page.link(core_app, main_db, "Encrypted", straight="vertical", at=920)
    page.link(core_app, ledger, "Add-only", exit=(1, 0.85), entry=(0.5, 0),
              waypoints=[(970, 430.5), (970, 470), (1130, 470)])
    page.link(partner_feed, partners, "Betting feed", straight="horizontal")
    page.link(payouts, partners, "ID checks,\npayouts", straight="horizontal")
    page.link(core_app, partners, "Calls to partners from one fixed exit address", exit=(0.9, 0),
              entry=(0, round((302 - 250) / 800, 3)), waypoints=[(914, 302)])
    return page
