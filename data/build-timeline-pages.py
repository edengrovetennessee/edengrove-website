"""Inside the Design, one page per new construction listing.

WHERE THE CONTENT COMES FROM. The dashboard, not this repo. It holds a dated
22-step email sequence for every Eden Grove new build, and knows which of them
actually went out, because the nightly job reads that back from Mailchimp.
This script asks for the publishable part of it and builds a page.

Ryan, 26 Dec: "each property web page needs an inside the design if it's a new
construction." Asked where the words should come from, he chose the SOP over
writing one page per house by hand, and the listings that already have media
for the first pass.

  python3 data/build-timeline-pages.py            build from the cache
  EG_TIMELINE_KEY=... python3 data/build-timeline-pages.py    fetch, then build

⚠ A BUILD THAT CANNOT REACH THE DASHBOARD CHANGES NOTHING. It does not write
empty pages and it does not delete the ones that are there. The fetched JSON
is cached in data/timelines.json, so the pages are reproducible from the repo
alone and the diff shows what actually changed on the site -- which is also
the only record of what was published on a given day.

⚠ 715 DAVIS IS NOT TOUCHED. Its page is hand-built, carries copy and
renderings per week that no sequence knows about, and lives at
property/715-davis/construction/ because emails already sent point there.
"""
import io, json, os, re, subprocess, sys, datetime

ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DONOR = os.path.join(ROOT, "property/715-davis/construction/index.html")
DATA  = os.path.join(ROOT, "data/properties.json")
CACHE = os.path.join(ROOT, "data/timelines.json")
ENDPOINT = "https://dashboard.edengrovetennessee.com/__eg/timeline"

# The hand-built page keeps its address. A generated one would overwrite copy
# nobody can get back, and break every link in three sent emails.
NEVER = {"715-davis"}

MONTHS = ["January","February","March","April","May","June","July",
          "August","September","October","November","December"]
DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]


def esc(s):
    return (str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
            .replace('"',"&quot;"))


def fetch(key):
    """The timeline, or None if it could not be had. Never raises."""
    out = subprocess.run(
        ["curl", "-sS", "--max-time", "30", "-H", "x-eg-timeline-key: " + key,
         "-w", "\n%{http_code}", ENDPOINT],
        capture_output=True, text=True)
    if out.returncode != 0:
        print("  could not reach the dashboard:", out.stderr.strip()[:120])
        return None
    body, _, code = out.stdout.rpartition("\n")
    if code.strip() != "200":
        # 404 is what a wrong or missing key gets, deliberately.
        print("  the dashboard answered %s%s" % (
            code.strip(), " -- is EG_TIMELINE_KEY right?" if code.strip() == "404" else ""))
        return None
    try:
        d = json.loads(body)
    except Exception as e:
        print("  the dashboard did not answer JSON:", str(e)[:90]); return None
    if not d.get("ok"):
        print("  the dashboard refused:", str(d.get("error"))[:90]); return None
    return d


def monday(d):
    return d - datetime.timedelta(days=d.weekday())


def human(d):
    return "%d %s" % (d.day, MONTHS[d.month - 1])


def week_of(d):
    m = monday(d)
    return "Week of %s %d" % (human(m), m.year)


def status_of(e, today):
    """The same four states the page's own script computes.

    ⚠ THIS IS A SECOND COPY OF THAT RULE, and it is deliberate: the markup has
    to be right before any JavaScript runs. The two are kept honest by
    data/check-timeline-pages.js, which renders every built page and compares what
    the script works out against what was baked in. A second copy nobody
    compares is how the dashboard lost six hours to a clock once.
    """
    sent = e.get("sentAt")
    due = e.get("date")
    if sent:
        d = datetime.date.fromisoformat(sent)
        return ("Sent " + human(d), week_of(d), False)
    if due:
        d = datetime.date.fromisoformat(due)
        days = (d - today).days
        if days > 7:
            return ("Scheduled", week_of(d), False)
        if days >= 0:
            return ("Upcoming &middot; sends " + DAYS[d.weekday()], week_of(d), True)
    # Past its date and never sent, or never dated at all. The promise stays
    # and the date that stopped being true goes.
    return ("Coming soon", None, False)


def entry_html(e, today, back, idx):
    label, when, live = status_of(e, today)
    wid = "w-%d" % e["n"]
    cls = "tl__week"
    if live:
        cls += " tl__week--live"
    elif not e.get("sent"):
        cls += " tl__week--soon"
    dot = ('<i class="tl__dot tl__dot--live" aria-hidden="true"><i class="tl__ring"></i></i>'
           if live else '<i class="tl__dot" aria-hidden="true"></i>')
    data = (' data-sent="%s"' % esc(e["sentAt"])) if e.get("sentAt") else (
           (' data-due="%s"' % esc(e["date"])) if e.get("date") else "")
    hide = " hidden" if idx is not None and idx > 0 else ""
    date_line = ('<p class="tl__date">%s</p>' % esc(when) if when
                 else '<p class="tl__date" hidden></p>')
    return f'''    <article class="{cls}"{data}{hide} aria-labelledby="{wid}">
      <p class="tl__mark">{dot}</p>
      <div class="tl__card">
        <p class="tl__status{' tl__status--live' if live else ''}">{label}</p>
        {date_line}
        <h3 class="tl__title" id="{wid}">{esc(e["title"])}</h3>
        <a class="tl__out" href="{back}">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>
          View the Property
        </a>
        <a class="tl__out" href="#follow">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5l6 6h-4v8h-4v-8H6z"/></svg>
          Follow by Email
        </a>
      </div>
    </article>'''


def chrome():
    """Head, nav and everything from the footer down, from the hand-built page.

    Same bargain as build-property-pages.py: the stylesheet, the fonts and the
    timeline's own CSS are the donor's, so a change there reaches every
    generated page rather than needing to be made again here. The trailing
    scripts come with the tail, which is how these pages get the dating script
    and the follow form's handler without a second copy of either.
    """
    h = io.open(DONOR, encoding="utf-8").read()
    head = h[:h.index("<body")]
    bar  = h[h.index('<header class="bar"'):h.index("</header>") + len("</header>")]
    tail = h[h.index('<footer class="foot"'):]
    return head, bar, tail


def head_for(p, head):
    full = p["address"] + (", %s" % p["town"] if p.get("town") else "")
    url  = "https://edengrovetennessee.com/property/%s/inside-the-design/" % p["slug"]
    title = "Inside the Design &mdash; %s | Eden Grove" % esc(full)
    desc  = ("A record of %s going up%s, built by Eden Grove at Compass. "
             "What has gone out and what is coming." %
             (p["address"], " in " + p["town"] if p.get("town") else ""))
    out = head
    out = re.sub(r"<title>.*?</title>", "<title>%s</title>" % title, out, flags=re.S)
    out = re.sub(r'<meta name="description" content="[^"]*">',
                 '<meta name="description" content="%s">' % esc(desc), out)
    out = re.sub(r'<link rel="canonical" href="[^"]*">',
                 '<link rel="canonical" href="%s">' % url, out)
    out = re.sub(r'(<meta property="og:url" content=")[^"]*(">)', r"\g<1>%s\g<2>" % url, out)
    for k, tag in (("og:title", "property"), ("twitter:title", "name")):
        out = re.sub(r'(<meta %s="%s" content=")[^"]*(">)' % (tag, k),
                     r"\g<1>%s\g<2>" % title, out)
    for k, tag in (("og:description", "property"), ("twitter:description", "name")):
        out = re.sub(r'(<meta %s="%s" content=")[^"]*(">)' % (tag, k),
                     r"\g<1>%s\g<2>" % esc(desc), out)
    return out


def page(p, tl, today, head, bar, tail):
    back = "../"
    entries = tl.get("entries") or []
    # ⚠ ONE UPCOMING WEEK AND NO MORE, the rule Ryan set on the 715 page the
    # same day. The rest stay in the markup and are hidden, so the next one
    # appears by itself when this one is marked sent.
    pending = 0
    out = []
    for e in entries:
        idx = None
        if not e.get("sent"):
            idx = pending
            pending += 1
        out.append(entry_html(e, today, back, idx))
    # ESCAPE THE PARTS, THEN JOIN. Escaping afterwards turns the separator
    # into a literal &middot; on the page, which is what it did.
    where = esc(p["address"]) + (" &middot; " + esc(p["town"]) if p.get("town") else "")
    lede = ("A record of the house going up, one email at a time. Each one "
            "takes a room, or a part of the build. The timeline below is what "
            "has gone out and what is coming.")
    if not tl.get("started"):
        lede = ("A record of the house going up, one email at a time. Each one "
                "will take a room, or a part of the build. The sequence below "
                "is what the series covers; dates follow once the build does.")
    return f'''{head}<body>

<section class="cx-band" id="top">
{bar}

  <p class="cx-band__where">{where}</p>
  <h1>Inside the Design</h1>
  <p class="cx-band__lede">{lede}</p>
</section>

<section class="p-sec p-sec--tight" aria-labelledby="tl-h">
  <h2 class="p-eyebrow" id="tl-h">The Timeline</h2>

  <div class="tl">
{chr(10).join(out)}
  </div>
</section>

<section class="p-sec p-sec--tight" id="film" aria-labelledby="follow-h">
  <h2 class="p-eyebrow" id="follow-h">Follow the Build</h2>
  <div class="cxf">
    <div class="tl__follow" id="follow">
      <div>
      <p class="tl__follow__h">By Email</p>
      <p class="tl__follow__p">Inside the Design and the {esc(p["address"])}
         project updates, sent as each one goes out while the house is going
         up, and nothing else.</p>

      <ul class="tl__next"></ul>

      <form class="tl__form" id="followForm" novalidate>
        <label class="visually-hidden" for="followEmail">Email address</label>
        <input id="followEmail" name="email" type="email" placeholder="Enter your email"
               autocomplete="email" required>
        <div class="tl__hp" aria-hidden="true">
          <label for="followWebsite">Website</label>
          <input id="followWebsite" name="website" type="text" tabindex="-1" autocomplete="off">
        </div>
        <button type="submit">Follow</button>
      </form>

      <p class="tl__terms">We will use it for these updates and nothing
         else. See our <a href="../../../privacy.html">Privacy Policy</a>
         and <a href="../../../terms.html">Terms</a>.</p>
      <p class="tl__note" id="followNote" role="status"></p>
      </div>

      <div class="tl__follow__ig">
        <p class="tl__follow__h">The Property</p>
        <p class="tl__follow__p">Every rendering, every figure and the team
           building it, on the listing itself.</p>
        <a class="tl__ig-btn" href="{back}">{esc(p["address"])}</a>
      </div>
    </div>
  </div>
</section>

{tail}'''


def qualifies(p):
    """Worth visiting on the day it is built.

    A hero to lead the page, and something to look at once you are there.
    Ryan chose "the ones with content" for the first pass; the rest join as
    their photography lands, with no change here.
    """
    if p.get("kind") != "new" or p["slug"] in NEVER:
        return False
    gal = p.get("gallery") or []
    shots = sum(len(r["shots"]) for g in gal for r in g["rows"]) if gal else 0
    has_media = bool(shots) or bool(p.get("film") or p.get("films"))
    hero = p.get("hero") and os.path.exists(os.path.join(ROOT, "media", p["hero"]))
    # 804 Wilson Pike has two dozen renderings and no hero named yet; the
    # renderings are the content, so the page is worth building.
    return bool(has_media and (hero or shots))


def main():
    key = os.environ.get("EG_TIMELINE_KEY", "").strip()
    data = fetch(key) if key else None
    if data:
        io.open(CACHE, "w", encoding="utf-8").write(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        print("  fetched %d listing(s) and cached them" % len(data.get("listings") or []))
    elif os.path.exists(CACHE):
        data = json.load(io.open(CACHE, encoding="utf-8"))
        print("  using data/timelines.json%s" % ("" if key else " (no EG_TIMELINE_KEY set)"))
    else:
        # ⚠ NOTHING IS WRITTEN. Not an empty page, not a deleted one. A build
        # that cannot reach the dashboard must leave the site exactly as the
        # last one that could left it.
        print("  no timeline data and no cache -- nothing written, nothing removed")
        return 0

    by_slug = {l["slug"]: l for l in (data.get("listings") or [])}
    today = datetime.date.fromisoformat(data.get("today") or str(datetime.date.today()))
    props = json.load(io.open(DATA, encoding="utf-8"))["properties"]
    head, bar, tail = chrome()

    built, skipped, nodata = 0, [], []
    for p in props:
        if not qualifies(p):
            continue
        tl = by_slug.get(p["slug"])
        if not tl:
            # On the site, new construction, and the dashboard has never heard
            # of it. Named rather than passed over: it is the one state where
            # the two systems disagree about what exists.
            nodata.append(p["slug"]); continue
        d = os.path.join(ROOT, "property", p["slug"], "inside-the-design")
        os.makedirs(d, exist_ok=True)
        io.open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
            page(p, tl, today, head, bar, tail))
        n = len(tl.get("entries") or [])
        sent = sum(1 for e in (tl.get("entries") or []) if e.get("sent"))
        print("  property/%-24s %2d step(s), %d sent%s"
              % (p["slug"] + "/inside-the-design/", n, sent,
                 "" if tl.get("started") else ", not anchored yet"))
        built += 1

    print()
    print("  %d page(s) built" % built)
    if nodata:
        print("  ⚠ on the site but not in the dashboard: " + ", ".join(nodata))
    return 0


if __name__ == "__main__":
    sys.exit(main())
