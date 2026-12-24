#!/usr/bin/env python3
"""
Build the partner pages under developer/.

Four firms arrived at once (Ark, Lakeland, Campi, Hudson Peak) and they all
want the same page: who they are, the work we represent, the rest of their
record, the people, the firm. Writing that four times by hand guarantees four
slightly different pages, so it is a generator.

CHROME comes from developer/liebo-builders/index.html. That page carries both
the base stylesheet and the second block with the .sg-* portfolio rules and
the .lb-* firm, record, prose and list rules, so a page built from it has
everything these four need without a new stylesheet. Shepherd Group's page
carries only the .sg-* half, which is why it is not the donor.

The pages below are GENERATED. Edit this file and re-run, do not hand-edit
the output.

Usage:  python3 data/build-developer-pages.py        (from the repo root)
"""

import os, re, sys, html

ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DONOR = os.path.join(ROOT, "developer", "liebo-builders", "index.html")
SITE  = "https://edengrovetennessee.com"


# ============================== the four firms ==============================
#
# work    = what Eden Grove represents. Each is a card that links to its
#           property page. img=None reserves the frame, same as Shepherd
#           Group's unphotographed projects.
# theirs  = the rest of their record, from their own site. These do not link
#           anywhere and never carry a photograph, because the photographs on
#           their sites are theirs and we have not been given them.
# people  = partner cards. mark= the monogram shown until a portrait arrives.
#
FIRMS = [

{
 "slug":  "ark-development-group",
 "name":  "Ark Development Group",
 "eyebrow": "Developer",
 "title_desc": "Ark Development Group buys underused land in Nashville's best neighborhoods and builds luxury homes on it. The projects, the partners and the firm. Presented by Eden Grove at Compass.",
 "og_desc": "A Nashville developer working in Green Hills, West Meade, West and East Nashville and Brentwood. Three founders, and the homes under way.",
 "tw_desc": "A Nashville developer working in Green Hills, West Meade and Brentwood.",
 "lede": "Ark Development Group buys underused land in Nashville's best "
         "neighborhoods and builds luxury homes on it. Keith Sacco, Antonio "
         "Holmes and Daniel Nguyen founded the firm together and run it "
         "between them, from finding the parcel through to the finished "
         "house. They build in Green Hills, West Meade, West and East "
         "Nashville, and Brentwood.",

 "work": [
   {"href":"../../property/712-clematis/", "img":None,
    "addr":"712 Clematis Dr<br>Nashville, TN 37205",
    "state":"Private Exclusive &middot; Completion 2027",
    "line":"West Meade. 7,495 square feet, five bedrooms, six full baths and "
           "two half, on 0.97 acres. Pool, spa, sauna, gym and a theater. "
           "Built by Liebo Builders, architecture and interiors by Mark Lynn "
           "Designs."},
   {"href":"../../property/795-rhonda/", "img":"../../media/rh-hero.jpg", "alt":"Rendering: 795 Rhonda Ln, Nashville",
    "addr":"795 Rhonda Ln<br>Nashville, TN",
    "state":"Private Exclusive &middot; Pre-Construction",
    "line":"West Nashville. Built by Liebo Builders, designed by Mark Lynn "
           "Designs, interiors by Lisa Rossman."},
   {"href":"../../property/1310-lavada/", "img":None,
    "addr":"1310 Lavada Pl<br>Brentwood, TN 37027",
    "state":"Private Exclusive",
    "line":"Brentwood. Built by Liebo Builders, designed by Mark Lynn "
           "Designs, interiors by Lisa Rossman."},
 ],

 "theirs_h": "Elsewhere in Nashville",
 "theirs_note": "Ark&rsquo;s own projects, as published by the firm. Eden Grove does not represent these.",
 "theirs": [
   {"addr":"4424 Lealand Ln, Unit A", "place":"Green Hills",
    "state":"For Sale &middot; Completion November 2026",
    "line":"4,447 square feet, four bedrooms, five full baths and one half. Listed at $2,175,000."},
   {"addr":"4424 Lealand Ln, Unit B", "place":"Green Hills",
    "state":"Coming Soon &middot; Completion November 2026",
    "line":"4,339 square feet, four bedrooms, five full baths and one half. The second of the two Lealand houses."},
   {"addr":"1055 Zophi St", "place":"East Nashville",
    "state":"Under Construction &middot; Completion December 2026",
    "line":"2,171 square feet, four bedrooms, three full baths and one half. A modern build on a shared lot fronting Zophi."},
   {"addr":"934 Thomas Ave", "place":"East Nashville",
    "state":"Under Construction &middot; Completion December 2026",
    "line":"2,171 square feet, four bedrooms, three full baths and one half. The companion house on the same lot, facing Thomas."},
   {"addr":"Brentwood", "place":"Williamson County",
    "state":"Coming Soon",
    "line":"Announced by the firm, with no address yet."},
 ],

 "people_h": "The Partners",
 "people": [
   {"role":"Co-Founder","name":"Keith Sacco",
    "photo":"../../media/build-keith.jpg",
    "alt":"Keith Sacco of Ark Development Group",
    "bio":["Underwriting and acquisitions. He is the one who stress-tests a "
           "deal before it becomes a project, works the MLS and the "
           "off-market side through agents and wholesalers, and runs the "
           "firm&rsquo;s back-end systems.",
           "He also handles capital raising and investor relations."]},
   {"role":"Co-Founder","name":"Antonio Holmes",
    "photo":"../../media/build-antonio.jpg",
    "alt":"Antonio Holmes of Ark Development Group",
    "bio":["A Nashville native and a licensed real estate agent. He "
           "specializes in off-market acquisitions and creative financing, "
           "and sources most of what Ark builds on through direct outreach "
           "to agents and wholesalers.",
           "Middle Tennessee is the market he grew up in, and he works it "
           "that way."]},
   {"role":"Co-Founder","name":"Daniel Nguyen",
    "photo":"../../media/build-danielnguyen.jpg",
    "alt":"Daniel Nguyen of Ark Development Group",
    "bio":["Underwriting, financing and investor relations. He structures "
           "the capital stack on each project and secures the bank and "
           "private lending behind it.",
           "A Nashville native and a University of Tennessee graduate."]},
 ],

 "firm": {
   "mark":"../../media/build-ark.png", "mark_w":900, "mark_h":300,
   "name":"Ark Development Group",
   "line":"Keith Sacco, Antonio Holmes and Daniel Nguyen, founders",
   "facts":[("Based in","Nashville, Tennessee"),
            ("Builds in","Green Hills, West Meade, West and East Nashville, and Brentwood"),
            ("Also offers","Land and home purchases direct from owners, in Nashville and Brentwood")],
   "links":[("arkdevelopmentgroup.com","https://arkdevelopmentgroup.com"),
            ("@arkdevelopmentgroup__","https://www.instagram.com/arkdevelopmentgroup__"),
            ("(615) 423-2404","tel:+16154232404")],
 },
},

# ---------------------------------------------------------------------------

{
 "slug":  "lakeland-building-partners",
 "name":  "Lakeland Building Partners",
 "eyebrow": "Builder",
 "title_desc": "Lakeland Building Partners, the Nashville general contractor, and the new luxury homes Eden Grove represents. Presented by Eden Grove at Compass.",
 "og_desc": "A licensed Nashville general contractor run by Caleb Gaw and Bryan Montufar Morales. The residential work, under way and delivered.",
 "tw_desc": "A licensed Nashville general contractor. The residential work, under way and delivered.",
 "lede": "Lakeland Building Partners is a licensed general contractor in "
         "Nashville, founded in 2023 and run by managing partners Caleb Gaw "
         "and Bryan Montufar Morales. Eden Grove represents their "
         "residential work: the new luxury houses, in West Meade, East "
         "Nashville and around the city.",

 "work": [
   {"href":"../../property/828-belton/", "img":"../../media/bel828-hero.jpg", "alt":"Rendering: 828 Belton Dr, Nashville",
    "addr":"828 Belton Dr<br>Nashville, TN",
    "state":"Private Exclusive &middot; Completion 2027",
    "line":"West Meade. 6,980 square feet, five bedrooms, five full baths "
           "and two half, on 0.91 acres. Developed by Hudson Peak "
           "Development, designed by Ann Jost of Jost Architecture."},
   {"href":"../../property/604-s-15th/", "img":"../../media/s15-hero.jpg", "alt":"Rendering: 604 S 15th St, Nashville",
    "addr":"604 S 15th St<br>Nashville, TN",
    "state":"Private Exclusive &middot; Completion 2027",
    "line":"East Nashville. 3,597 square feet, four bedrooms, three full "
           "baths and one half, on 0.2 acres. Developed by Hudson Peak "
           "Development, designed by Mark Lynn Designs."},
   {"href":"../../property/2305-cisco/", "img":"../../media/cis-hero.jpg", "alt":"Rendering: 2305 Cisco St, Nashville",
    "addr":"2305 Cisco St<br>Nashville, TN",
    "state":"Private Exclusive",
    "line":"Developed by Hudson Peak Development. Figures to come."},
   {"href":"../../property/2112-eastwood/", "img":None,
    "addr":"2112 Eastwood Ave<br>Nashville, TN",
    "state":"Private Exclusive",
    "line":"East Nashville. Figures to come."},
   {"href":"../../property/842-brook-hollow/", "img":None,
    "addr":"842 Brook Hollow Rd<br>Nashville, TN 37205",
    "state":"Private Exclusive",
    "line":"West Meade. Designed by Ann Jost of Jost Architecture."},
 ],

 "theirs_h": "Their Record",
 "theirs_note": "Projects as published by the firm. Eden Grove does not represent these.",
 "theirs_list": ["Abbotsford", "215 Cherokee", "Log Cabin Rd", "9th Street",
                 "Granbury", "Cartwright Court", "Legend Hall"],

 "people_h": "The Partners",
 "people": [
   {"role":"Managing Partner","name":"Caleb Gaw",
    "photo":"../../media/build-caleb.jpg",
    "alt":"Caleb Gaw of Lakeland Building Partners",
    "bio":["A third-generation Nashvillian. He started in new home "
           "construction as a licensed Realtor, learning how a house gets "
           "built and how a new home sells, then worked at Tressler &amp; "
           "Associates and at Fridrich &amp; Clark Realty.",
           "Marketing degree from Belmont, 2020. Juris Doctor from the "
           "Nashville School of Law, 2026. A licensed Realtor since 2020."]},
   {"role":"Managing Partner","name":"Bryan Montufar Morales",
    "photo":"../../media/build-bryan.jpg",
    "alt":"Bryan Montufar Morales of Lakeland Building Partners",
    "bio":["A licensed general contractor for residential and small "
           "commercial work, in construction since 2011. He runs the "
           "building side, and the relationships with suppliers, engineers "
           "and subcontractors that keep a job moving.",
           "He has lived in Nashville since 1999, in Donelson and "
           "Hermitage, and builds with the neighborhoods he grew up in "
           "in mind."]},
 ],

 "firm": {
   "mark":"../../media/build-lakeland.png", "mark_w":900, "mark_h":289,
   "name":"Lakeland Building Partners",
   "line":"Caleb Gaw and Bryan Montufar Morales, managing partners",
   "facts":[("Office","2525B Lebanon Pike, Nashville, TN 37214"),
            ("Founded","2023"),
            ("Builds in","Nashville and Greater Nashville")],
   "links":[("lakelandbp.com","https://www.lakelandbp.com"),
            ("@lakelandbp","https://instagram.com/lakelandbp"),
            ("615.212.5653","tel:+16152125653")],
 },
},

# ---------------------------------------------------------------------------

{
 "slug":  "campi-development",
 "name":  "Campi Development",
 "eyebrow": "Developer",
 "title_desc": "Campi Development, a third-generation family builder now working in Franklin, Brentwood and across Williamson County. Presented by Eden Grove at Compass.",
 "og_desc": "Twenty years of custom homes in the San Francisco Bay Area, now building in Williamson County. Nick Campi, founder.",
 "tw_desc": "A third-generation family builder, from the Bay Area to Williamson County.",
 "lede": "Campi Development is a family firm in its third generation of "
         "building houses. Nick Campi spent two decades on custom homes in "
         "the San Francisco Bay Area before bringing the practice to Middle "
         "Tennessee, where it now works in Franklin, Brentwood, Nolensville, "
         "Leiper&rsquo;s Fork and across Williamson County.",

 "work": [
   {"href":"../../property/2495-deer-meadow/", "img":"../../media/dm-hero.jpg", "alt":"Rendering: 2495 Deer Meadow Ln, Arrington",
    "addr":"2495 Deer Meadow Ln<br>Arrington, TN 37014",
    "state":"Private Exclusive &middot; Completion 2027",
    "line":"8.73 acres in Arrington. 3,000 square feet, three bedrooms, two "
           "full baths and a three-car garage. $2,700,000."},
 ],

 "prose_h": "How They Work",
 "prose": ["Nick is the client&rsquo;s direct point of contact from "
           "preconstruction through completion, and he is on every project. "
           "The firm self-performs much of its own work with its own crews, "
           "which is how it holds the schedule and the quality rather than "
           "hoping for them.",
           "The work runs from ground-up custom houses built with the "
           "client&rsquo;s architect, through whole-home remodels and "
           "design-build, to development handled start to finish: "
           "acquisition, entitlement, construction and sale. After handover "
           "the firm stays with the house, on scheduled maintenance, "
           "seasonal inspections and call-out service."],

 "theirs_h": "Their Record",
 "theirs_note": "Projects as published by the firm, most of them from the California years. Eden Grove does not represent these.",
 "theirs_list": ["Solana", "Snell Lane", "Mulberry Lane", "Kings Mountain Road",
                 "Camino del Cerro", "Baylor Avenue", "Alta Vista Avenue",
                 "Audrey Avenue", "Hacienda", "Westmoreland Avenue",
                 "Roberts Road", "Vineland Avenue"],

 "people_h": "The Builder",
 "people": [
   {"role":"Founder and President","name":"Nick Campi",
    "photo":"../../media/build-nick.jpg",
    "alt":"Nick Campi of Campi Development",
    "bio":["A third-generation builder, Nick Campi has spent more than "
           "twenty years in custom residential and commercial construction. "
           "A graduate of Cal Poly San Luis Obispo with a BS in "
           "Construction Management, he leads every project personally, "
           "acting as the client&rsquo;s direct point of contact from "
           "preconstruction through completion.",
           "After two decades building custom homes in the San Francisco "
           "Bay Area, he now builds in Franklin and across Williamson "
           "County. Licensed in Tennessee and California."]},
 ],

 "firm": {
   "mark":"../../media/build-campi.png", "mark_w":875, "mark_h":829,
   "name":"Campi Development, Inc.",
   "line":"Nick Campi, founder and president",
   "facts":[("Based in","Franklin, Tennessee"),
            ("Builds in","Franklin, Brentwood, Nolensville, Spring Hill, Thompson&rsquo;s Station, Leiper&rsquo;s Fork and Greater Nashville"),
            ("Licensed","Tennessee&nbsp;79747 &middot; California&nbsp;930432")],
   "links":[("campidevelopment.com","https://www.campidevelopment.com"),
            ("615.788.4244","tel:+16157884244")],
 },
},

# ---------------------------------------------------------------------------

{
 "slug":  "hudson-peak-development",
 "name":  "Hudson Peak Development",
 "eyebrow": "Developer",
 "title_desc": "Hudson Peak Development, the Nashville firm behind 604 S 15th, 828 Belton and 2305 Cisco. Presented by Eden Grove at Compass.",
 "og_desc": "A husband and wife development firm in Nashville, turning undervalued land into luxury houses. The projects under way.",
 "tw_desc": "A husband and wife development firm in Nashville. The projects under way.",
 "lede": "Hudson Peak Development was founded by Jermaine and Sheena, a "
         "husband and wife team in Nashville. They buy undervalued land and "
         "build luxury houses on it, for the families who will live in them "
         "and for the investors who back the work. Twenty years in finance "
         "on one side, twenty years of design and detail on the other.",

 "work": [
   {"href":"../../property/828-belton/", "img":"../../media/bel828-hero.jpg", "alt":"Rendering: 828 Belton Dr, Nashville",
    "addr":"828 Belton Dr<br>Nashville, TN",
    "state":"Private Exclusive &middot; Completion 2027",
    "line":"West Meade. 6,980 square feet, five bedrooms, five full baths "
           "and two half, on 0.91 acres. Built by Lakeland Building "
           "Partners, designed by Ann Jost of Jost Architecture."},
   {"href":"../../property/604-s-15th/", "img":"../../media/s15-hero.jpg", "alt":"Rendering: 604 S 15th St, Nashville",
    "addr":"604 S 15th St<br>Nashville, TN",
    "state":"Private Exclusive &middot; Completion 2027",
    "line":"East Nashville. 3,597 square feet, four bedrooms, three full "
           "baths and one half, on 0.2 acres. Built by Lakeland Building "
           "Partners, designed by Mark Lynn Designs."},
   {"href":"../../property/2305-cisco/", "img":"../../media/cis-hero.jpg", "alt":"Rendering: 2305 Cisco St, Nashville",
    "addr":"2305 Cisco St<br>Nashville, TN",
    "state":"Private Exclusive",
    "line":"The third of the three Hudson Peak houses Eden Grove "
           "represents. Built by Lakeland Building Partners. Figures to come."},
 ],

 "people_h": "The Founders",
 "people": [
   {"role":"Co-Founder","name":"Jermaine",
    "photo":"../../media/build-jermaine.jpg",
    "alt":"Jermaine of Hudson Peak Development",
    "bio":["Born and raised in New York, and twenty years in finance before "
           "this. He underwrites the land, structures the deal and handles "
           "the investor side of each project."]},
   {"role":"Co-Founder","name":"Sheena","mark":"S",
    "bio":["Twenty-one years as a master hairstylist, fifteen of them "
           "owning her own salon, and an eye for color and finish that now "
           "goes into the houses. She leads the interior concept and "
           "design.",
           "She is from Johnson City, and the East Tennessee mountains run "
           "through what she draws."]},
 ],

 "firm": {
   "mark":None,
   "name":"Hudson Peak Development",
   "line":"Jermaine and Sheena, founders",
   "facts":[("Based in","Nashville, Tennessee"),
            ("Builds in","East Nashville, West Meade and Greater Nashville")],
   "links":[("hudsonpeakdevelopment.com","https://www.hudsonpeakdevelopment.com")],
 },
},

]


# ============================ the extra stylesheet ==========================
#
# Everything else comes from the donor. These are the three things it has no
# rule for: a monogram standing in for a portrait, a one- or two-card people
# row, and the plain list the record sections use when a project has a name
# and nothing else.
#
EXTRA_CSS = """
<style>
/* ======================= PARTNER PAGE ADDITIONS ==========================
   The donor carries .sg-*, .lb-* and .p-partner. Three things it does not:

   1. A MONOGRAM. None of these four firms gave us portraits, and an empty
      square reads as a broken image. Initials in the same square the
      portrait will occupy mean the row is level now and stays level when a
      photograph replaces one card at a time.
   2. ONE AND TWO CARD ROWS. The base grid is four columns with a --3; Campi
      has one partner and Lakeland and Hudson Peak have two.
   3. A NAMED LIST. Lakeland and Campi publish project names with no
      address, size or date. A card with one word in it is worse than a
      list, so those sections are a list.
   ===================================================================== */
.dv-mark{
  aspect-ratio:1;margin:0 0 clamp(1.1rem,2.4vh,1.5rem);
  display:grid;place-items:center;
  background:#1b1f19;border:1px solid rgba(182,169,124,.22);
}
/* A full-width square of initials is a lot of dark on a phone, where a
   full-width square of someone's face would have been worth it. Cap it. */
@media (max-width:520px){ .dv-mark{max-width:13rem} }
.dv-mark span{
  font-family:var(--ui);font-weight:300;
  font-size:clamp(1.3rem,2.4vw,1.9rem);
  letter-spacing:.2em;text-indent:.2em;color:var(--brass);
}
/* The donor's firm mark was square (Liebo's is 498x499), so it filled its
   box. Three of these four are wide, and width:100%;height:100% on a 3:1
   logo leaves it sitting at the top of a square box with dead air under it.
   Centre it and let the height follow the width. */
.lb-firm__mark{display:grid;place-items:center}
.lb-firm__mark img{width:100%;height:auto;max-height:100%;padding:12%}

.p-build__grid--1{max-width:21rem;grid-template-columns:1fr}
.p-build__grid--2{max-width:38rem;grid-template-columns:repeat(2,1fr)}
@media (max-width:520px){ .p-build__grid--2{grid-template-columns:1fr} }

/* A role and a name both run long here (MANAGING PARTNER, Bryan Montufar
   Morales), so above the phone breakpoint both reserve two lines and the
   Read More controls stay on one line across the row. */
@media (min-width:901px){
  .p-partner__role{min-height:2.4em}
  .p-partner__name{min-height:2.6em}
}

.dv-names{
  max-width:56rem;margin:clamp(2.4rem,5.5vh,3.6rem) auto 0;padding:0;
  list-style:none;display:grid;
  grid-template-columns:repeat(auto-fit,minmax(13rem,1fr));
  gap:0 clamp(1.6rem,3vw,2.6rem);
}
.dv-names li{
  border-top:1px solid var(--line);
  padding:clamp(.9rem,2vh,1.2rem) 0;
  font-weight:300;font-size:.78rem;
  letter-spacing:.2em;text-indent:.2em;text-transform:uppercase;
  color:var(--t1);
}
.dv-note{
  max-width:40rem;margin:clamp(1.6rem,3.5vh,2.2rem) auto 0;
  font-weight:300;font-size:.68rem;line-height:1.9;
  letter-spacing:.06em;color:var(--t3);text-align:center;
}

/* Their own projects are cards without a link and without a photograph, so
   the frame would be an empty box. They carry the place instead. */
.sg-work--flat{cursor:default}
.dv-place{
  margin:.5rem 0 0;font-weight:300;font-size:.7rem;
  letter-spacing:.2em;text-indent:.2em;text-transform:uppercase;
  color:var(--t3);
}
</style>
"""


# ================================ builders ==================================

def chrome():
    """head, the bar, and everything from <footer class="foot"> down."""
    s = open(DONOR, encoding="utf-8").read()
    head = s[: s.index("</head>")]
    bar  = s[s.index('<header class="bar">') : s.index("</header>") + len("</header>")]
    tail = s[s.index('<footer class="foot"') :]
    return head, bar, tail


def head_for(f, head):
    """Swap the donor's title, description, canonical and cards."""
    url = f"{SITE}/developer/{f['slug']}/"
    out = head
    out = out.replace("<title>Liebo Builders | Eden Grove</title>",
                      f"<title>{f['name']} | Eden Grove</title>")
    out = re.sub(r'<meta name="description" content="[^"]*">',
                 f'<meta name="description" content="{f["title_desc"]}">', out, count=1)
    out = re.sub(r'<link rel="canonical" href="[^"]*">',
                 f'<link rel="canonical" href="{url}">', out, count=1)
    out = re.sub(r'<meta property="og:url" content="[^"]*">',
                 f'<meta property="og:url" content="{url}">', out, count=1)
    out = re.sub(r'<meta property="og:title" content="[^"]*">',
                 f'<meta property="og:title" content="{f["name"]} | Eden Grove">', out, count=1)
    out = re.sub(r'<meta property="og:description" content="[^"]*">',
                 f'<meta property="og:description" content="{f["og_desc"]}">', out, count=1)
    out = re.sub(r'<meta name="twitter:title" content="[^"]*">',
                 f'<meta name="twitter:title" content="{f["name"]} | Eden Grove">', out, count=1)
    out = re.sub(r'<meta name="twitter:description" content="[^"]*">',
                 f'<meta name="twitter:description" content="{f["tw_desc"]}">', out, count=1)
    return out


def band(f, bar):
    return f"""<section class="sg-band" id="top">
{bar}

  <p class="sg-band__eyebrow">{f['eyebrow']}</p>
  <h1>{f['name']}</h1>
  <p class="sg-band__lede">{f['lede']}</p>
</section>
"""


# THE CARD PICTURE IS THE PROPERTY'S OWN HERO, read from properties.json
# rather than written out here. Ryan, 24 Dec: 712 Clematis still said
# "Photography to come" on Ark's page a day after it got its rendering.
# That is the third time these cards have gone stale behind the property
# pages, because the hero lived in two places and only one of them was ever
# updated. Now there is one place. An entry may still set "img" by hand to
# override, and a property with no hero still gets the honest frame.
def _heroes():
    import json
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "properties.json")
    with open(p, encoding="utf-8") as fh:
        return {x["slug"]: x.get("hero") for x in json.load(fh)["properties"]}

HEROES = _heroes()


def _card_img(w):
    if w.get("img"):
        return w["img"]
    m = re.search(r'property/([^/]+)/', w.get("href", ""))
    hero = HEROES.get(m.group(1)) if m else None
    return f'../../media/{hero}' if hero else None


def work_section(f):
    cards = []
    for w in f["work"]:
        w = dict(w, img=_card_img(w))
        if w.get("img"):
            frame = (f'      <div class="sg-work__frame">\n'
                     f'        <img src="{w["img"]}" alt="{w.get("alt") or w["addr"].replace("<br>", ", ")}" loading="lazy" decoding="async">\n'
                     f'      </div>')
        else:
            frame = ('      <div class="sg-work__frame sg-work__frame--none">\n'
                     '        <span>Photography to come</span>\n'
                     '      </div>')
        cards.append(f"""    <a class="sg-work" href="{w['href']}">
{frame}
      <p class="sg-work__state">{w['state']}</p>
      <h3 class="sg-work__addr">{w['addr']}</h3>
      <p class="sg-work__line">{w['line']}</p>
    </a>""")
    return f"""<!-- ============================ WITH EDEN GROVE =========================== -->
<section class="p-sec p-sec--tight" aria-labelledby="work-h">
  <h2 class="p-eyebrow" id="work-h">With Eden Grove</h2>

  <div class="sg-grid">

{chr(10).join(cards)}

  </div>
</section>
"""


def theirs_section(f):
    """Either flat cards (Ark, who publish real detail) or a list of names."""
    if f.get("theirs_list"):
        items = "\n".join(f"    <li>{html.escape(n)}</li>" for n in f["theirs_list"])
        body = f'  <ul class="dv-names">\n{items}\n  </ul>'
    elif f.get("theirs"):
        cards = []
        for t in f["theirs"]:
            cards.append(f"""    <div class="sg-work sg-work--flat">
      <p class="sg-work__state">{t['state']}</p>
      <h3 class="sg-work__addr">{t['addr']}</h3>
      <p class="dv-place">{t['place']}</p>
      <p class="sg-work__line">{t['line']}</p>
    </div>""")
        body = f'  <div class="sg-grid">\n\n{chr(10).join(cards)}\n\n  </div>'
    else:
        return ""
    return f"""<!-- =============================== THEIR WORK ============================= -->
<section class="p-sec p-sec--tight" aria-labelledby="theirs-h">
  <h2 class="p-eyebrow" id="theirs-h">{f['theirs_h']}</h2>

{body}

  <p class="dv-note">{f['theirs_note']}</p>
</section>
"""


def prose_section(f):
    if not f.get("prose"):
        return ""
    ps = "\n".join(f"    <p>{p}</p>" for p in f["prose"])
    return f"""<!-- ============================== HOW THEY WORK =========================== -->
<section class="p-sec p-sec--tight" aria-labelledby="prose-h">
  <h2 class="p-eyebrow" id="prose-h">{f['prose_h']}</h2>

  <div class="lb-prose">
{ps}
  </div>
</section>
"""


def people_section(f):
    mod = {1: " p-build__grid--1", 2: " p-build__grid--2",
           3: " p-build__grid--3"}.get(len(f["people"]), "")
    cards = []
    for i, p in enumerate(f["people"]):
        if p.get("photo"):
            face = (f'      <div class="p-partner__photo">'
                    f'<img src="{p["photo"]}" alt="{p["alt"]}" loading="lazy" decoding="async"></div>')
        else:
            face = f'      <div class="dv-mark" aria-hidden="true"><span>{p["mark"]}</span></div>'

        first, rest = p["bio"][0], p["bio"][1:]
        more = ""
        if rest:
            pid = f"{f['slug']}-bio-{i}"
            inner = "\n".join(f"          <p>{b}</p>" for b in rest)
            more = f"""
      <div class="p-partner__more" id="{pid}">
        <div>
{inner}
        </div>
      </div>
      <button class="p-partner__toggle" type="button"
              aria-expanded="false" aria-controls="{pid}">Read More</button>"""

        cards.append(f"""    <div class="p-partner">
{face}
      <p class="p-partner__role">{p['role']}</p>
      <p class="p-partner__name">{p['name']}</p>
      <p>{first}</p>{more}
    </div>""")

    return f"""<!-- ================================ THE PEOPLE ============================ -->
<section class="p-sec p-sec--tight" aria-labelledby="who-h">
  <h2 class="p-eyebrow" id="who-h">{f['people_h']}</h2>

  <div class="p-build__grid{mod}">

{chr(10).join(cards)}

  </div>
</section>
"""


def firm_section(f):
    fm = f["firm"]
    if fm.get("mark"):
        col = f"""    <div class="lb-firm__col">
      <div class="lb-firm__mark">
        <img src="{fm['mark']}" alt="{fm['name']}"
             width="{fm['mark_w']}" height="{fm['mark_h']}" loading="lazy" decoding="async">
      </div>
    </div>
"""
    else:
        col = ""
    facts = "\n".join(f"        <div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in fm["facts"])
    links = "\n".join(
        f'        <a href="{u}"' +
        ('' if u.startswith("tel:") else ' target="_blank" rel="noopener"') +
        f'>{t}</a>' for t, u in fm["links"])
    cls = "lb-firm" if col else "lb-firm lb-firm--nomark"
    return f"""<!-- ================================= THE FIRM ============================= -->
<section class="p-sec p-sec--tight" aria-labelledby="firm-h">
  <h2 class="p-eyebrow" id="firm-h">The Firm</h2>

  <div class="{cls}">
{col}    <div class="lb-firm__body">
      <p class="lb-firm__name">{fm['name']}</p>
      <p class="lb-firm__line">{fm['line']}</p>
      <dl class="lb-firm__facts">
{facts}
      </dl>
      <p class="lb-firm__links">
{links}
      </p>
    </div>
  </div>
</section>
"""


BACK = """<!-- ================================= BACK ================================= -->
<section class="p-sec p-sec--tight">
  <a class="sg-back" href="../../properties.html">
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>
    All Properties
  </a>
</section>

"""

NOMARK_CSS = """
<style>
/* Hudson Peak publish no logo, so the firm block is one column. */
.lb-firm--nomark{grid-template-columns:1fr;max-width:34rem}
</style>
"""


def build(f, head, bar, tail):
    out  = head_for(f, head)
    out += EXTRA_CSS
    if not f["firm"].get("mark"):
        out += NOMARK_CSS
    out += f"""</head>
<body>

<!-- ==========================================================================
     {f['name'].upper()}

     GENERATED by data/build-developer-pages.py. Do not hand-edit: edit the
     FIRMS entry in that file and run it again.

     Facts here are the firm's own, from their site. Where they differ from
     ours on a shared project, ours wins, because ours came from the people
     building it.
     ========================================================================== -->

"""
    out += band(f, bar)
    out += "\n"
    out += work_section(f)
    out += "\n"
    out += prose_section(f)
    if f.get("prose"):
        out += "\n"
    out += theirs_section(f)
    if f.get("theirs") or f.get("theirs_list"):
        out += "\n"
    out += people_section(f)
    out += "\n"
    out += firm_section(f)
    out += "\n"
    out += BACK
    out += tail
    return out


def main():
    head, bar, tail = chrome()
    for f in FIRMS:
        d = os.path.join(ROOT, "developer", f["slug"])
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, "index.html")
        html_out = build(f, head, bar, tail)
        open(p, "w", encoding="utf-8").write(html_out)
        print(f"  developer/{f['slug']}/index.html  {len(html_out):,} bytes")


if __name__ == "__main__":
    main()
