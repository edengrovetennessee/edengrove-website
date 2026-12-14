"""Puts the Cloudflare Web Analytics beacon on every page, and takes it off again.

WHY A SCRIPT AND NOT SIXTY-EIGHT EDITS. The site is one file per page with no
shared head - there is no template to change once. A hand pass over 68 files
is where a page gets missed, and a page that is missed is a page whose traffic
never shows up, silently and forever. This does all of them, is safe to run
twice, and can undo itself.

WHAT IT WRITES, immediately before each </head>:

  <script defer src="https://static.cloudflareinsights.com/beacon.min.js"
          data-cf-beacon='{"token": "..."}'></script>

Cloudflare Web Analytics sets no cookie and stores no identifier on the
visitor's machine, which is the whole reason it was chosen: nothing here
obliges the site to carry a cookie banner, and privacy.html does not have to
change. If that tool is ever swapped for one that does set a cookie, both of
those become true again - do not swap it quietly.

THE GENERATED PAGES TAKE CARE OF THEMSELVES. build-property-pages.py copies
everything up to <body> out of property/1211-jefferson-davis/index.html, so
once the donor carries the beacon every page built afterwards carries it too.
That donor is an ordinary .html file and is stamped along with the rest.

RUN IT from anywhere:
    python3 tools/add-analytics.py <token>    # put it on, or change the token
    python3 tools/add-analytics.py --remove   # take it off every page
    python3 tools/add-analytics.py --check    # say which pages have it, write nothing
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = "https://static.cloudflareinsights.com/beacon.min.js"

# Matches the beacon however it is spaced, so a rerun replaces rather than
# stacks, and --remove takes the whole line including its newline.
TAG = re.compile(
    r"[ \t]*<script\b[^>]*\bsrc=[\"']" + re.escape(SRC) + r"[\"'][^>]*>\s*</script>[ \t]*\r?\n?",
    re.I)
TOKEN = re.compile(r"^[A-Za-z0-9]{10,64}$")


def pages():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules")]
        for f in sorted(files):
            if f.endswith(".html"):
                yield os.path.join(base, f)


def tag_for(token):
    return ('<script defer src="%s"\n'
            "        data-cf-beacon='{\"token\": \"%s\"}'></script>\n" % (SRC, token))


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip().rsplit("RUN IT", 1)[-1])
        return 2
    arg = argv[1]

    if arg == "--check":
        on = [p for p in pages() if TAG.search(io.open(p, encoding="utf-8").read())]
        allp = list(pages())
        print("%d of %d pages carry the beacon" % (len(on), len(allp)))
        for p in allp:
            if p not in on:
                print("  without:", os.path.relpath(p, ROOT))
        return 0

    remove = arg == "--remove"
    if not remove and not TOKEN.match(arg):
        print("That does not look like a Cloudflare token (letters and digits, "
              "10 to 64 of them). Nothing written.")
        return 2

    changed = untouched = 0
    for p in pages():
        s = io.open(p, encoding="utf-8").read()
        before = s
        s = TAG.sub("", s)                      # clear any existing beacon first
        if not remove:
            if "</head>" not in s:
                print("  no </head>, skipped:", os.path.relpath(p, ROOT))
                continue
            s = s.replace("</head>", tag_for(arg) + "</head>", 1)
        if s == before:
            untouched += 1
            continue
        io.open(p, "w", encoding="utf-8").write(s)
        changed += 1

    print("%s %d pages (%d already as wanted)"
          % ("cleared from" if remove else "stamped", changed, untouched))
    if not remove:
        print("Numbers appear in the Cloudflare dashboard a few minutes after "
              "the first visit, and only once this is live on the domain.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
