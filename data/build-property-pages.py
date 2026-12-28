"""
Generates a page for every property in properties.json that has not got one
by hand.

WHY A GENERATOR. There are fourteen of these and they are the same page with
different blanks. Hand-writing fourteen means fourteen places to fix the day
the follow-the-build endpoint changes, and the fourteenth will be missed.

WHAT IS DELIBERATE HERE

  The blanks are printed. The older preliminary pages left a fact out
  entirely when it was unknown, on the grounds that a heading with nothing
  under it is worse than no heading. Ryan reversed that on 11 Nov and he is
  right for these: a visitor looking at a house that does not exist yet
  wants to see that square footage is a question nobody has answered, not
  wonder whether we forgot to say. An unknown prints a rule, not a zero and
  not a guess.

  The chrome is not retyped. Head, nav and footer are lifted out of a donor
  page at build time, so these fourteen follow the rest of the site when the
  nav or the footer changes rather than drifting away from it.

  A property with no agent gets no signup form. The point of the form is
  that the lead lands in somebody's book; with agent null there is nobody
  to land it with, so the page offers the team's number instead of
  collecting an address it cannot route. Fill agent in, re-run, the form
  appears.

RUN IT from the repo root:
    python3 data/build-property-pages.py            # writes every page
    python3 data/build-property-pages.py 735-clematis   # just one
"""
import json, os, re, sys, urllib.parse

ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DONOR = os.path.join(ROOT, "property/1211-jefferson-davis/index.html")
DATA  = os.path.join(ROOT, "data/properties.json")

# Where a follow-the-build signup goes. One constant, fourteen pages: when
# this moves from the contact endpoint to the CRM one, it moves here only.
FOLLOW_ENDPOINT = "https://dashboard.edengrovetennessee.com/__contact"

# A firm with a page of its own on this site. The partner card links to it,
# so a listing is a way into the developer's whole record rather than a dead
# end at a name. Shepherd Group is in the list for completeness; it never
# reaches a card, because it is pulled out above the row as the solo block.
# Ryan, 23 Dec: these two lead Behind the Build on every property they are
# on, ahead of a developer who is also named.
LEAD_FIRST = ("Lakeland Building Partners", "Liebo Builders")

PARTNER_PAGES = {
    "Shepherd Group Development":  "shepherd-group",
    "Liebo Builders":              "liebo-builders",
    "Ark Development Group":       "ark-development-group",
    "Lakeland Building Partners":  "lakeland-building-partners",
    "Campi Development":           "campi-development",
    "Hudson Peak Development":     "hudson-peak-development",
}

def esc(s): return (s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
                     .replace('"',"&quot;"))

def chrome():
    """head, the nav bar, and everything from the footer down, from the donor."""
    h = open(DONOR, encoding="utf-8").read()
    head  = h[:h.index("<body")]
    bar   = h[h.index('<header class="bar"'): h.index("</header>") + len("</header>")]
    tail  = h[h.index('<footer class="foot"'):]
    return head, bar, tail

def head_for(p, head):
    """Retitle the donor's head for this property. Everything else - the
       stylesheet, the fonts, the favicons - is shared and left alone."""
    full = p["address"] + (f', {p["town"]} {p["state"]} {p["zip"]}' if p["town"] else "")
    url  = f'https://edengrovetennessee.com/property/{p["slug"]}/'
    # STATUS DRIVES THE WORDING. This used to say "a Private Exclusive" for
    # every property, which was true of the fourteen that existed when it was
    # written and false the moment one of them went Active: the meta
    # description and the link preview both told the market a listed house
    # was off market. An unrecognised status falls back to the old phrasing
    # rather than to a blank.
    st = (p.get("status") or "").strip()
    LEAD  = {"Private Exclusive": "a Private Exclusive coming to",
             "Coming Soon":       "coming soon to",
             "Off Market":        "offered quietly in",
             "Active":            "now on the market in"}
    PHASE = {"Private Exclusive": "a Private Exclusive",
             "Coming Soon":       "coming soon",
             "Off Market":        "offered quietly",
             "Active":            "now on the market"}
    lead  = LEAD.get(st,  "a Private Exclusive coming to")
    phase = PHASE.get(st, "a Private Exclusive")
    desc = (f'{p["address"]} &mdash; {lead} '
            f'{p["town"]}.' if p["town"] else
            f'{p["address"]} &mdash; {phase}. Register interest.')
    kind = {"new": "New construction", "resale": "A resale",
            "land": "Land"}.get(p.get("kind") or "", "A property")
    where = f' in {p["town"]}' if p["town"] else ""
    desc_plain = (f'{kind}{where} at {p["address"]}, {phase} with '
                  f'Eden Grove at Compass. Follow the build or register interest.')
    out = head
    out = re.sub(r"<title>.*?</title>", f"<title>{esc(full)} | Eden Grove</title>", out, flags=re.S)
    # The donor's own description names Shepherd Group and Chase Pasternak.
    # Lifted wholesale with the rest of the head, it put that sentence in the
    # search result of fourteen properties they have nothing to do with -
    # including Liebo's. Anything in the head that names a person or a firm
    # has to be rewritten, not inherited.
    out = re.sub(r'<meta name="description" content="[^"]*">',
                 f'<meta name="description" content="{desc_plain}">', out)
    out = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', out)
    out = re.sub(r'(<meta property="og:url" content=")[^"]*(">)', rf'\g<1>{url}\g<2>', out)
    for k in ("og:title", "twitter:title"):
        tag = "property" if k.startswith("og") else "name"
        out = re.sub(rf'(<meta {tag}="{k}" content=")[^"]*(">)',
                     rf'\g<1>{esc(full)} | Eden Grove\g<2>', out)
    for k in ("og:description", "twitter:description"):
        tag = "property" if k.startswith("og") else "name"
        out = re.sub(rf'(<meta {tag}="{k}" content=")[^"]*(">)', rf'\g<1>{desc}\g<2>', out)
    out = out + VEIL_CSS
    if ".p-close{" not in out:
        out = out + CLOSE_CSS
    return out


# The closing band's styles. THE DONOR PAGE CARRIES THESE TOO, because it is
# a hand-built page with the same band on it, and chrome() lifts the donor's
# whole style block. Injecting them unconditionally put every rule in twice.
# So they go in only when the chrome arrives without them, which also means a
# generated page still gets a working band if somebody edits the donor and
# takes them out.
CLOSE_CSS = '''<style>
/* ---- the closing band: who to call, and how to keep up ----
   Ryan, 22 Dec: the listing agents on the left and Follow the Build on the
   right, to condense the page. They were two full height sections; now the
   end of the page is one screen, at the point where somebody who has read
   it is deciding what to do next.

   The signup is the one from 515 Shenandoah, which is a single field. The
   panel that used to live here asked for a name as well and sat in a
   bordered box; one field on one line is the same ask with less of it, and
   it matches the hand-built pages.

   Both children were built to own a page, so the band unsets what would
   leave half a column empty. */
.p-close{
  max-width:72rem;margin:0 auto;
  display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);
  gap:clamp(2.4rem,5vw,5rem);align-items:start;
}
/* One column only: a resale has no build to follow, and a property with no
   listing agent has nobody for a signup to land with. */
.p-close--1{grid-template-columns:minmax(0,1fr);max-width:50rem}
.p-close .p-agents{
  max-width:none;margin-top:clamp(1.8rem,4vh,2.6rem);
  /* 14rem is the right floor for a grid that owns the page. In half of one
     it drops the second agent onto a second row and runs the portraits to
     full column width. */
  grid-template-columns:repeat(auto-fit,minmax(9rem,1fr));gap:clamp(1.2rem,2.5vw,2rem);
}
.p-close .p-agents--1{max-width:20rem;margin-inline:auto}
.p-close .p-agent__photo{max-width:11rem;margin-inline:auto}
.p-close .p-form{max-width:none;margin-top:clamp(1.8rem,4vh,2.6rem)}
@media (max-width:860px){
  .p-close{grid-template-columns:1fr;gap:clamp(3rem,7vh,4.5rem);max-width:36rem}
}
/* ---- the signup's own parts ----
   One field, so the form is a single line on a desktop and still legible on
   a phone. The honeypot is off screen rather than display:none, because a
   bot that reads styles skips what is not rendered. */
.p-form--one{max-width:30rem;grid-template-columns:minmax(0,1fr) auto;align-items:end;gap:1rem}
.p-form--one button{justify-self:end}
@media (max-width:520px){
  .p-form--one{grid-template-columns:1fr}
  .p-form--one button{justify-self:start}
}
.p-hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
/* ---- the consent box ----
   The form takes a phone number, so it asks about texting it. Unticked, not
   required, and it does not gate the form: a pre-ticked or mandatory box is
   not consent and is an automatic rejection at registration. The wording and
   the version are posted alongside the answer, because a consent record that
   cannot say what was agreed to is not much of a record.

   The checkbox has to fight .p-form input, which gives every input a full
   width underline. Native control with accent-color, never a drawn one. */
.p-consent{display:grid;grid-template-columns:auto 1fr;gap:.85rem;align-items:start;margin-top:-.4rem}
.p-consent input[type=checkbox]{
  width:auto;margin:.42rem 0 0;padding:0;border:0;
  accent-color:var(--brass);cursor:pointer}
.p-consent label{
  font-family:var(--ui);font-weight:300;font-size:.76rem;line-height:1.85;
  color:var(--t3);cursor:pointer}
.p-consent label a{color:var(--t2);border-bottom:1px solid rgba(198,166,100,.4)}
.p-consent label a:hover,.p-consent label a:focus-visible{color:#fff;outline:none}
.p-terms{
  margin:clamp(1rem,2.4vh,1.4rem) auto 0;font-size:.78rem;color:var(--t3);
}
.p-terms a{color:var(--t2);text-decoration:underline;text-underline-offset:.2em}
.p-terms a:hover,.p-terms a:focus-visible{color:var(--brass);outline:none}
</style>
'''

VEIL_CSS = '''<style>
/* ================== COMING SOON: THE VEILED HERO ========================
   A house that does not exist yet has no photograph of itself. The frame
   still has to hold the top of the page, so it holds a veil: the image
   pushed far out of focus, darkened, and scaled up so no blurred edge
   shows inside the frame, with the status over the middle of it.

   Blur is a filter, not a crop, so the edges of the element go soft and
   let the page through unless the image is scaled past the blur radius.
   28px of blur needs about 8% of scale to cover; 1.12 is comfortable.

   WITH NO IMAGE AT ALL the frame falls back to a ground rather than a
   stand-in photograph of somebody else's house. A blurred picture of the
   wrong building is still a picture of the wrong building. */
.p-hero--veil .hero__media{
  filter:blur(28px) saturate(.68) brightness(.52);
  transform:scale(1.12);
}
.p-hero--veil .hero__scrim{background:
  radial-gradient(120% 90% at 50% 45%, rgba(20,23,15,.35) 0%, rgba(20,23,15,.78) 70%),
  linear-gradient(180deg, rgba(20,23,15,.86) 0%, rgba(20,23,15,.3) 26%, rgba(20,23,15,.9) 100%);
}
.p-hero--veil.p-hero--noimg{
  background:
    radial-gradient(130% 80% at 50% 38%, #23271d 0%, #171a12 55%, #0f1209 100%);
}
.p-hero--noimg .hero__media{display:none}
/* A SHARP HERO HAS TO CARRY THE NAV BY ITSELF, AND ONLY THE NAV.

   First attempt washed the top 40% of the picture, which protected the
   links and cost the photograph: Ryan, twice, that it was too dark. The
   wash was solving a problem that lives in the top 160 pixels by darkening
   a third of the image.

   So: a band, measured in pixels because that is where the nav is,
   whatever the hero's height. The middle of the picture is left alone.
   Swept on all three unveiled heroes, worst case of the three:

     wash .72, top 40%     nav 5.04   sky 0.224
     band 160px, a .92     nav 6.77   sky 0.311   +39% brighter

   Lighter picture and better legibility at the same time, because the ink
   is where the type is instead of spread thin over the whole frame.

   The foot is shortened too, .84 to nothing by 42% rather than 60%, which
   is all the headline and the Register Interest button need: measured at
   8.07 against a 4.5 floor.

   Only unveiled heroes need any of this, and only these generated pages
   have it. */
/* THE FOOT IS A KNOB, the band across the nav is not. The band solves a
   problem that lives in the top 160 pixels and every hero has the same
   nav; the foot has to carry type over whatever that page's photograph
   puts under it, and that varies. The defaults below are the numbers this
   rule has always had, so a page that sets nothing renders exactly as it
   did. A page whose picture is brighter sets "scrim" in properties.json.
   Opt in, not a new default: Ryan has said twice that a heavier wash costs
   the picture, and three of the four heroes do not need one. */
.p-hero:not(.p-hero--veil) .hero__scrim{
  background:
    linear-gradient(180deg, rgba(8,10,7,.92) 0px, rgba(8,10,7,.64) 85px,
                    rgba(8,10,7,0) 160px),
    linear-gradient(to top, rgba(8,10,7,var(--foot-a,.84)) 0%,
                    rgba(8,10,7,var(--foot-b,.52)) var(--foot-mid,18%),
                    rgba(8,10,7,var(--foot-c,0)) var(--foot-far,42%),
                    rgba(8,10,7,0) var(--foot-end,42%));
}
/* WHOSE CROP IS THIS? The donor page these pages borrow their chrome from
   carries a phone rule tuned to its own hero: object-position 34%, chosen
   because 515 Shenandoah is a 2.17 panorama and dead centre landed on a run
   of windows that could be any elevation. Every generated page inherited
   it, so a portrait phone has been cropping each rendering by a rule
   written for a different photograph.

   The middle is the right default for a hero that is composed around its
   own centre, which most elevations are. A hero that wants another point
   sets "focus" in properties.json and it arrives as a custom property on
   the image itself. */
@media (max-aspect-ratio:1/1){
  .p-hero:not(.p-hero--veil) .hero__media{object-position:var(--hero-focus,50% 50%)}
}
/* ---- the figures, under the address ----
   Lifted from the hand-built property pages, which all carry this and
   which is what "built like the other pages" means at the top of one.
   The donor's stylesheet had the separator rule for this class and not
   the class itself, so a generated page that tried to use it got
   unstyled text. */
.p-hero__price{
  margin:1.5rem 0 0;padding:1rem 0;
  border-top:1px solid var(--wline);border-bottom:1px solid var(--wline);
  font-size:clamp(.66rem,.6rem + .24vw,.8rem);
  letter-spacing:.2em;text-indent:.2em;text-transform:uppercase;
  color:var(--w1);text-shadow:0 1px 20px rgba(0,0,0,.5);
}
.p-hero__soon{
  display:block;margin:0 0 clamp(1.2rem,3vh,1.8rem);
  font-family:var(--ui);font-weight:300;
  font-size:clamp(.66rem,.6rem + .3vw,.86rem);
  letter-spacing:.46em;text-indent:.46em;text-transform:uppercase;
  color:var(--w1);
}
/* The hero body is left aligned on every property page, so the rule under
   the words is too. Centring it put a stray brass dash out in the middle
   of the frame with nothing above it. */
.p-hero__soon::after{
  content:"";display:block;width:2.6rem;height:1px;
  background:var(--brass);margin:clamp(1rem,2.4vh,1.4rem) 0 0;
}

/* ---- the facts, blanks included ----
   A dash is not decoration. It is the page saying this is a real question
   with no answer yet, which is different from the page forgetting. */
/* Two partners, or one, in a grid built for four. The row narrows rather
   than stranding the cards against the left edge with a hole beside them. */
.p-build__grid--2{max-width:38rem;grid-template-columns:repeat(2,1fr)}

/* ---- the gap below Behind the Build ----
   Ryan, 23 Dec: the team and what follows it were crammed. Both sections
   carry p-sec--tight, so .p-sec--tight:has(+ .p-sec--tight) halved the
   bottom padding as well as the top, and the gap under the cards came out
   at the same 90px as the gap above them, against roughly 186px at every
   other join on the page. Presented By read as one more row of the build
   team rather than as the next thing to do.

   Three classes, because the :has() rule it has to beat is worth two and
   wins a tie on source order.

   The padding goes on the build section rather than on whatever follows,
   so the gap is identical on every page whether the location map, the
   closing band or the inquiry comes next. */
.p-sec.p-sec--tight.p-sec--build{padding-bottom:clamp(6rem,13vh,9.5rem)}
.p-build__grid--1{max-width:19rem;grid-template-columns:1fr}

/* ---- the parcels, for a land listing ----
   The same furniture as the facts table: a label, a figure, a rule. Two
   wide cards rather than four narrow ones, because two is the whole choice
   and crowding them would make it look like a specification. */
.p-parcels{
  max-width:60rem;margin:clamp(2.5rem,6vh,4rem) auto 0;
  display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));
  gap:clamp(1.2rem,2.6vw,2.2rem);
}
.p-parcels--2{max-width:48rem;grid-template-columns:repeat(2,1fr)}
@media (max-width:620px){ .p-parcels,.p-parcels--2{grid-template-columns:1fr} }
.p-parcel{
  border:1px solid var(--line);padding:clamp(1.6rem,3.4vw,2.4rem);
  text-align:center;
}
.p-parcel__n{
  margin:0;font-family:var(--ui);font-weight:300;
  font-size:.6rem;letter-spacing:.3em;text-indent:.3em;text-transform:uppercase;
  color:var(--t3);
}
.p-parcel__a{
  margin:clamp(1rem,2.2vh,1.4rem) 0 0;
  font-family:var(--disp);font-weight:300;
  font-size:clamp(1.6rem,1.3rem + 1.1vw,2.3rem);line-height:1;color:var(--t1);
}
.p-parcel__p{
  margin:.9rem 0 0;padding-top:.9rem;border-top:1px solid var(--line);
  font-family:var(--ui);font-weight:300;
  font-size:clamp(.72rem,.68rem + .2vw,.86rem);
  letter-spacing:.18em;text-indent:.18em;color:var(--t2);
}
.p-parcel__note{margin:.7rem 0 0;font-size:.78rem;color:var(--t3);line-height:1.6}
.p-parcel__foot{
  margin:clamp(1.6rem,3.4vh,2.2rem) auto 0;font-weight:300;
  font-size:.78rem;letter-spacing:.14em;color:var(--t3);text-align:center;
}
/* A lead card with no photograph. .p-build--solo is a two column grid and
   it lives in the donor page's style block, not here, so this variant has
   to ship from the generator's own CSS or it never reaches a page: the same
   trap the Behind the Build padding fell into. One column, so the words do
   not sit in the narrow half with a hole beside them. */
.p-build--solo--text{grid-template-columns:1fr;max-width:44rem}
@media (max-width:520px){ .p-build__grid--2{grid-template-columns:1fr} }
/* ---- a long description on a phone ----
   Clipped to about a screen of text with the ink fading over the cut, and a
   control under it. Desktop never clips: at 44rem the whole description
   reads as one column. */
.p-story[data-clip]{max-height:24rem;overflow:hidden;position:relative}
.p-story[data-clip]::after{
  content:"";position:absolute;left:0;right:0;bottom:0;height:7rem;
  background:linear-gradient(to bottom, rgba(20,23,15,0), var(--ink));
  pointer-events:none;
}
.p-story__more{
  display:flex;align-items:center;gap:.7rem;width:fit-content;
  margin:1.3rem auto 0;padding:0 0 .5rem;
  background:none;border:0;border-bottom:1px solid var(--brass);cursor:pointer;
  font-family:var(--ui);font-weight:400;font-size:.62rem;
  letter-spacing:.26em;text-indent:.26em;text-transform:uppercase;color:var(--t1);
  transition:color .4s var(--rise);
}
.p-story__more[hidden]{display:none}
.p-story__more:hover,.p-story__more:focus-visible{color:var(--brass);outline:none}
.p-story__more i{
  width:.4rem;height:.4rem;flex:none;
  border-right:1px solid currentColor;border-bottom:1px solid currentColor;
  transform:rotate(45deg) translate(-.08rem,-.08rem);
}
/* The qualification under a description of a house that does not exist
   yet. Quieter than the story and narrower than the facts: it is the small
   print of the paragraphs above it, not a fact of its own. */
.p-story__note{
  max-width:44rem;margin:clamp(1.6rem,3.5vh,2.2rem) auto 0;
  font-weight:300;font-size:.78rem;line-height:1.75;color:var(--t3);
}
.p-facts{
  max-width:52rem;margin:clamp(2.2rem,5vh,3.2rem) auto 0;padding:0;
  display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 clamp(1.6rem,4vw,3rem);
}
@media (max-width:620px){ .p-facts{grid-template-columns:1fr;max-width:26rem} }
.p-facts > div{
  display:flex;align-items:baseline;justify-content:space-between;gap:1rem;
  border-top:1px solid var(--line);padding:.95rem 0;
}
.p-facts dt{
  font-family:var(--ui);font-weight:400;
  font-size:clamp(.58rem,.55rem + .14vw,.66rem);
  letter-spacing:.24em;text-transform:uppercase;color:var(--warm);
}
.p-facts dd{
  margin:0;font-family:var(--ui);font-weight:300;color:var(--t1);
  font-size:clamp(.86rem,.82rem + .2vw,.98rem);letter-spacing:.08em;
}
.p-facts dd.tbc{color:var(--t2);letter-spacing:.3em}


/* ---- the film ----
   THE SAME FILM THE HAND-BUILT PAGES HAVE, lifted out of 715 Davis so a
   generated page can carry one too. Difference: that one is a YouTube
   embed, this is the file itself, because what Liebo send is an mp4 and
   putting it through a third party to play it back is a round trip for
   nothing. preload="none" so the weight is only paid by somebody who
   presses play; the poster is what loads. */
.p-film{max-width:58rem;margin:clamp(2.2rem,5vh,3.2rem) auto 0}
/* A vertical film stands on its own and takes its own width. Full bleed
   a 9:16 frame is a column of video two thirds of the way down a 27 inch
   screen, so it is held to something nearer the shape a phone shot it in. */
.p-solo{max-width:24rem;margin:clamp(2.2rem,5vh,3.2rem) auto 0}
/* A listing agent whose headshot is not taken yet. The frame keeps its
   ground and its hairline and carries 2:3, which is what the headshots
   are (1200x1800, whatever the comment in the donor sheet says), so
   the row does not go lopsided while one of them waits. */
.p-agent__photo--soon.p-agent__photo--soon{
  aspect-ratio:2/3;display:grid;place-content:center;text-align:center;
  padding:0 1.2rem;
}
.p-agent__photo--soon span{
  font-family:var(--ui);font-weight:300;font-size:.58rem;
  letter-spacing:.24em;text-indent:.24em;text-transform:uppercase;
  color:var(--t3);line-height:2;
}
.p-film__frame{position:relative;aspect-ratio:16/9;background:#1b1f19;overflow:hidden}
.p-film__frame video{
  position:absolute;inset:0;width:100%;height:100%;object-fit:cover;border:0;display:block}
.p-film__play{
  position:absolute;inset:0;z-index:2;display:grid;place-items:center;
  border:0;background:rgba(20,23,15,.3);cursor:pointer;color:#fff;
  transition:background .3s var(--rise)}
.p-film__play[hidden]{display:none}
.p-film__play:hover,.p-film__play:focus-visible{background:rgba(20,23,15,.14);outline:none}
.p-film__play span{
  display:grid;place-items:center;width:4.2rem;height:4.2rem;border-radius:50%;
  border:1px solid var(--w2);background:rgba(20,23,15,.32);
  transition:border-color .3s var(--rise),background .3s var(--rise)}
.p-film__play:hover span{border-color:var(--brass);background:rgba(20,23,15,.5)}
.p-film__play svg{width:1.15rem;height:1.15rem;fill:currentColor;margin-left:.18rem}
/* The caption is the second way in: a visitor who does not read a bare
   circle as a control reads words. */
.p-film__cap{
  display:flex;align-items:center;justify-content:center;gap:.7rem;
  width:fit-content;margin:1.15rem auto 0;padding:0 0 .55rem;
  border:0;background:none;cursor:pointer;
  border-bottom:1px solid var(--brass);
  font-family:var(--ui);font-weight:300;
  font-size:clamp(.74rem,.7rem + .18vw,.86rem);
  letter-spacing:.26em;text-indent:.26em;text-transform:uppercase;
  color:var(--t1);
  transition:color .4s var(--rise),border-color .4s var(--rise)}
.p-film__cap svg{
  width:.62rem;height:.62rem;fill:currentColor;flex:none;
  color:var(--brass);transition:transform .4s var(--rise)}
.p-film__cap:hover,.p-film__cap:focus-visible{color:var(--brass);outline:none}
.p-film__cap:hover svg{transform:translateX(.22rem)}
.p-film__note{
  margin:1.1rem auto 0;max-width:34rem;text-align:center;font-weight:300;
  font-size:clamp(.7rem,.68rem + .12vw,.78rem);line-height:1.8;color:var(--warm);
}
@media (prefers-reduced-motion:reduce){
  .p-film__play,.p-film__play span,.p-film__cap,.p-film__cap svg{transition:none}
}

/* ---- the gallery, the three rules the donor sheet is missing ----
   THE SHEET SETS --1'S ASPECT AND NEVER ITS COLUMNS, so a lone full-width
   frame sits a third of the width wide with two holes beside it. That has
   bitten Liebo Builders, 515 Shenandoah and 715 Davis; it is written down
   here so it cannot bite a generated page as well.

   The shape modifiers come after the --1/--2 aspect rules on purpose: same
   specificity, later wins, so one row can say both how many columns it has
   and how tall they are. Renderings arrive in four or five ratios and
   forcing them into one slot crops the roofline off the elevations. */
/* ---- what the house has ----
   The facts list answers how big. This answers what is in it, which is the
   question a Private Exclusive actually gets asked, and it is a list rather
   than a paragraph because that is how it arrives from the builder. Same
   hairline and same spaced caps as the facts above it, one weight quieter,
   so the two read as one block and not as two ideas. */
.p-feat{
  max-width:52rem;margin:clamp(2rem,4vh,2.8rem) auto 0;padding:0;list-style:none;
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 clamp(1.6rem,4vw,3rem);
}

/* ---- the highlights ----
   One rendering, one paragraph, side by side, alternating down the page.
   The gallery below is the contact sheet; this is the three or four frames
   worth stopping on, each with the sentence that says what is in it.

   Wider than the text columns on purpose. A rendering at 52rem reads as an
   illustration beside the prose; at 76 it reads as the room. */
.p-hl{
  max-width:76rem;margin:clamp(3rem,7vh,5rem) auto 0;
  display:grid;gap:clamp(2.8rem,6vh,4.6rem);
}

/* ---- one plan sheet rather than two ----
   .p-plans is two across for 715 Davis, which has a first floor and a
   basement on separate sheets. A drawing that carries both floors is one
   sheet, and it sat in the left column with half the paper empty.

   DOUBLED CLASS: the base is in the donor stylesheet above this, so source
   order would carry a single class today and would stop carrying it the
   day anything moves. */
/* The sheets stack rather than sitting side by side. Each drawing is a wide
   band, two and a half times as wide as it is tall, and two of those in a
   row are too small to read. */
.p-plans.p-plans--1{grid-template-columns:minmax(0,1fr);max-width:62rem}

/* ---- the plan, in our own type ----
   Everything around the drawings is rebuilt here: the architect's sheet
   carries its own header and footer in its own typeface, and dropping that
   whole sheet on the page put their document on our site. The drawings are
   cut out of it; this is the rest, in Jost on the paper ground. Dark ink,
   because .p-plan is the one light panel on these pages. */
.p-plan__addr{
  margin:clamp(1.1rem,2.4vh,1.6rem) 0 0;text-align:center;
  font-family:var(--ui);font-weight:300;color:var(--ink);
  font-size:clamp(.95rem,.88rem + .34vw,1.24rem);
  letter-spacing:.17em;text-transform:uppercase;
}
.p-plan__figs{
  max-width:52rem;margin:clamp(1.4rem,3vh,2rem) auto 0;padding:0;
  display:flex;flex-wrap:wrap;justify-content:center;
  gap:.5rem clamp(1.4rem,4vw,3.2rem);
}
.p-plan__figs > div{display:flex;align-items:baseline;gap:.55rem}
.p-plan__figs dt{
  font-family:var(--ui);font-weight:400;color:#8a7f57;
  font-size:clamp(.55rem,.53rem + .1vw,.62rem);
  letter-spacing:.22em;text-transform:uppercase;
}
.p-plan__figs dd{
  margin:0;font-family:var(--ui);font-weight:300;color:var(--ink);
  font-size:clamp(.82rem,.78rem + .18vw,.95rem);letter-spacing:.06em;
}
.p-plan__floor{
  margin:0 0 clamp(.9rem,2vh,1.3rem);
  display:flex;align-items:baseline;gap:.9rem;
  font-family:var(--ui);font-weight:400;color:var(--ink);
  font-size:clamp(.58rem,.55rem + .12vw,.66rem);
  letter-spacing:.24em;text-transform:uppercase;
}
.p-plan__floor::after{content:"";flex:1;height:1px;background:rgba(20,23,15,.14)}
.p-plan__floor i{
  font-style:normal;font-weight:300;color:rgba(20,23,15,.55);
  letter-spacing:.14em;text-transform:none;flex:none;order:3;
}
/* The sheet holds a caption now, so it stops centring its one child. */
.p-plan__sheet.p-plan__sheet{display:block}
.p-plan__foot{
  max-width:46rem;margin:clamp(1.6rem,3.4vh,2.2rem) auto 0;text-align:center;
  font-family:var(--ui);font-weight:300;color:rgba(20,23,15,.5);
  font-size:clamp(.6rem,.57rem + .1vw,.66rem);line-height:1.9;letter-spacing:.04em;
}
.p-plan__foot a{color:#8a7f57;text-decoration:none;border-bottom:1px solid currentColor}
.p-plan__foot a:hover,.p-plan__foot a:focus-visible{color:var(--ink);outline:none}

/* ---- the plan on the page's own ground ----
   The donor's .p-plan is the one light panel on a property page, built
   for a drawing that is black on white. These drawings are gradient mapped
   the other way, paper to --ink and ink to just under Bone, so the panel
   has to go with them: a white card under a dark drawing is the two-tone
   again, the other way round.

   DOUBLED CLASS throughout. Every one of these overrides a .p-plan rule in
   the donor stylesheet at the same specificity, and today they win on
   source order alone because this block is appended below it. 0,3,0 wins
   wherever it sits. */
.p-plan.p-plan--dark{background:transparent}
.p-plan--dark.p-plan--dark .p-eyebrow{color:var(--brass)}
.p-plan--dark.p-plan--dark h2{color:var(--t1)}
.p-plan--dark.p-plan--dark .p-plan__addr{color:var(--t1)}
.p-plan--dark.p-plan--dark .p-plan__figs dt{color:var(--brass)}
.p-plan--dark.p-plan--dark .p-plan__figs dd{color:var(--t1)}
.p-plan--dark.p-plan--dark .p-plan__floor{color:var(--t2)}
.p-plan--dark.p-plan--dark .p-plan__floor::after{background:var(--line)}
.p-plan--dark.p-plan--dark .p-plan__floor i{color:var(--t3)}
/* No card: the drawing is the sheet now. */
.p-plan--dark.p-plan--dark .p-plan__sheet{background:transparent;padding:0}
.p-plan--dark.p-plan--dark .p-plan__foot{color:var(--t3)}
.p-plan--dark.p-plan--dark .p-plan__foot a{color:var(--brass)}
.p-plan--dark.p-plan--dark .p-plan__foot a:hover,
.p-plan--dark.p-plan--dark .p-plan__foot a:focus-visible{color:var(--t1)}
.p-hl__row{
  display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);
  gap:clamp(1.8rem,4vw,3.4rem);align-items:center;
}
/* The picture changes sides every other row, and the even rows swap their
   tracks with it. `order` moves where an item is drawn, not which track it
   lands in, so moving the picture to the right without this put it in the
   1fr column and drew it a third smaller than the rows either side of it.

   DOUBLED CLASS, and the phone rule that cancels both is doubled too and
   sits directly below: a single class here would be at the mercy of
   whatever is declared after it. */
.p-hl__row.p-hl__row:nth-child(even){grid-template-columns:minmax(0,1fr) minmax(0,1.4fr)}
.p-hl__row.p-hl__row:nth-child(even) .p-hl__fig{order:2}
/* THE COLUMN TAKES THE SHAPE OF THE PICTURE. 1.4fr is right for a
   landscape frame; a portrait given the same column runs a thousand pixels
   tall and leaves the writing stranded in air beside it. The column
   narrows rather than the picture being cropped. Three classes beat the
   two of the nth-child rule above, so the odd and even forms both hold. */
.p-hl__row.p-hl__row--tall.p-hl__row{grid-template-columns:minmax(0,.82fr) minmax(0,1fr)}
.p-hl__row.p-hl__row--tall.p-hl__row:nth-child(even){grid-template-columns:minmax(0,1fr) minmax(0,.82fr)}
.p-hl__row.p-hl__row--sq.p-hl__row{grid-template-columns:minmax(0,1.05fr) minmax(0,1fr)}
.p-hl__row.p-hl__row--sq.p-hl__row:nth-child(even){grid-template-columns:minmax(0,1fr) minmax(0,1.05fr)}
.p-hl__fig{margin:0;overflow:hidden;background:var(--panel)}
/* ---- the dots on the plan ----
   A pin sits over the room it belongs to and jumps to that rendering.
   The wrapper is what the percentages are measured against, so it has
   to hug the drawing and nothing else. */
.p-plan__img{position:relative;display:block}
.p-plan__img > a{display:block}
/* doubled, or .p-plan__sheet a (declared later, and a class plus a type)
   takes the width back to 100% and the dot becomes a brass bar. */
.p-plan__pin.p-plan__pin{
  position:absolute;z-index:2;transform:translate(-50%,-50%);
  width:.78rem;height:.78rem;border-radius:50%;
  background:var(--brass);text-decoration:none;
  box-shadow:0 0 0 .34rem rgba(157,134,93,.16);
  transition:box-shadow .4s var(--rise),transform .4s var(--rise)}
.p-plan__pin.p-plan__pin::after{
  content:"";position:absolute;inset:-.9rem}
.p-plan__pin.p-plan__pin:hover,.p-plan__pin.p-plan__pin:focus-visible{
  box-shadow:0 0 0 .62rem rgba(157,134,93,.22);
  transform:translate(-50%,-50%) scale(1.12)}
.p-plan__pin.p-plan__pin b{
  position:absolute;left:50%;top:calc(100% + .62rem);
  transform:translateX(-50%);white-space:nowrap;
  font-family:var(--ui);font-weight:400;font-size:.58rem;line-height:1;
  letter-spacing:.2em;text-indent:.2em;text-transform:uppercase;
  color:var(--t2);opacity:0;pointer-events:none;
  transition:opacity .34s var(--rise)}
.p-plan__pin.p-plan__pin:hover b,.p-plan__pin.p-plan__pin:focus-visible b{opacity:1}
@media (max-width:860px){.p-plan__pin.p-plan__pin b{display:none}}
/* where a pin lands */
.p-hl__row{scroll-margin-top:clamp(2rem,9vh,5rem)}
.p-hl__row:target .p-hl__fig{box-shadow:0 0 0 2px var(--brass)}
.p-hl__fig img{width:100%;height:auto;display:block}
.p-hl__t{
  margin:0 0 1rem;font-family:var(--ui);font-weight:300;color:var(--t1);
  font-size:clamp(.96rem,.9rem + .3vw,1.18rem);
  letter-spacing:.14em;text-transform:uppercase;
}
.p-hl__p{
  margin:0;font-weight:300;color:var(--warm);
  font-size:clamp(.9rem,.86rem + .18vw,.99rem);line-height:1.8;
}
@media (max-width:860px){
  .p-hl__row,
  .p-hl__row.p-hl__row--tall.p-hl__row,
  .p-hl__row.p-hl__row--sq.p-hl__row,
  .p-hl__row.p-hl__row--tall.p-hl__row:nth-child(even),
  .p-hl__row.p-hl__row--sq.p-hl__row:nth-child(even),
  .p-hl__row.p-hl__row:nth-child(even){grid-template-columns:1fr;gap:1.4rem}
  .p-hl__row.p-hl__row:nth-child(even) .p-hl__fig{order:0}
}
@media (max-width:760px){ .p-feat{grid-template-columns:repeat(2,minmax(0,1fr))} }
@media (max-width:460px){ .p-feat{grid-template-columns:1fr;max-width:26rem} }
.p-feat li{
  border-top:1px solid var(--line);padding:.95rem 0;
  font-family:var(--ui);font-weight:300;
  font-size:clamp(.7rem,.67rem + .14vw,.8rem);
  letter-spacing:.14em;text-transform:uppercase;color:var(--t2);
}
.p-gal__row--1{grid-template-columns:1fr}
.p-gal__row--pano .p-shot{aspect-ratio:2/1}
.p-gal__row--wide .p-shot{aspect-ratio:16/9}
/* A photograph taken in portrait keeps its shape. Without this an elevation
   shot loses its roof to a 4:3 crop. */
.p-gal__row--tall .p-shot{aspect-ratio:3/4}
@media (max-width:760px){ .p-gal__row--pano .p-shot{aspect-ratio:16/9} }
@media (max-width:760px){ .p-gal__row--tall .p-shot{aspect-ratio:4/3} }
</style>
'''

FACTS = [("Status","status"),("Price","price"),("Square Feet","sqft"),
         ("Bedrooms","beds"),("Bathrooms","baths"),("Garage","garage"),
         ("Acreage","acres"),("MLS","mls"),("Completion","completion")]

# A PIECE OF LAND HAS NO BEDROOMS. The default list prints a rule for every
# fact a page has not got, which is right for a house and absurd for a lot:
# it would say we do not know how many bathrooms the field has. Ryan,
# 24 Dec, for 6636 Arno-Allisona.
LAND_FACTS = [("Status","status"),("Price","price"),("Acreage","acres"),
              ("Parcels","parcels"),("County","county"),("Zoning","zoning"),
              ("Utilities","utilities"),("MLS","mls")]

def facts_block(p):
    rows = []
    # A resale is finished. Same key, same row, a label that tells the truth.
    labels = {"completion": "Year Built"} if p.get("kind") == "resale" else {}
    for label, key in (LAND_FACTS if p.get("kind") == "land" else FACTS):
        label = labels.get(key, label)
        v = p.get(key)
        if v:
            rows.append(f'    <div><dt>{label}</dt><dd>{esc(str(v))}</dd></div>')
        else:
            rows.append(f'    <div><dt>{label}</dt><dd class="tbc">&mdash;</dd></div>')
    return "\n".join(rows)

def page(p, agents, head, bar, tail):
    # A key or a list of them. One name has to render exactly as it did,
    # so A stays the single agent and only a list takes the other path.
    _agent_keys = (p["agent"] if isinstance(p["agent"], list)
                   else [p["agent"]]) if p["agent"] else []
    _AGS = [agents[k] for k in _agent_keys if k in agents]
    A = _AGS[0] if len(_AGS) == 1 else None
    full = p["address"] + (f', {p["town"]}, {p["state"]} {p["zip"]}' if p["town"] else "")
    h1 = (f'{esc(p["address"])}<br>{esc(p["town"])}, {p["state"]} {p["zip"]}'
          if p["town"] else esc(p["address"]))
    # THE VEIL FLAG WAS NEVER READ. Every page got p-hero--veil whatever
    # properties.json said, so a rendering could only ever appear blurred.
    # With no image the veil class is what paints the fallback ground, so a
    # page without one keeps it regardless.
    if p["hero"]:
        hero_cls = "p-hero" + (" p-hero--veil" if p.get("veil", True) else "")
    else:
        hero_cls = "p-hero p-hero--veil p-hero--noimg"
    focus = f' style="--hero-focus:{p["focus"]}"' if p.get("focus") else ""
    # The scrim's variables go on the section, not the image: the scrim is
    # the image's sibling, and a custom property set on the image would
    # never reach it.
    _sc = p.get("scrim") or {}
    hero_style = (" style=\"" + ";".join(f"--foot-{k}:{v}" for k, v in _sc.items()) + "\"") if _sc else ""
    hero_img = (f'\n  <img class="hero__media"{focus} src="../../media/{p["hero"]}" alt="" aria-hidden="true">'
                if p["hero"] else "")

    # --- the parts that only exist when we know something -------------------
    loc = ""
    if p["town"]:
        q = urllib.parse.quote(full)
        hood_link = ""
        if p["hood"]:
            slug = p["hood"].lower().replace(" ", "-").replace("'", "")
            hood_link = (f'\n    <p><a class="prop__cta" href="../../neighborhood/{slug}/">Explore {esc(p["hood"])}'
                         '\n      <svg viewBox="0 0 8 8" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">'
                         '\n        <path d="M2 1l3 3-3 3"/></svg></a></p>')
        loc = f'''
<!-- ================================ LOCATION ============================== -->
<section class="p-sec" aria-labelledby="hood-h">
  <h2 class="p-eyebrow" id="hood-h">{esc(p["hood"] or p["town"])}</h2>
  <div class="p-lede">{hood_link}
  </div>
  <div class="p-map">
    <p class="p-map__addr">{esc(full)}</p>
    <div class="p-map__frame">
      <iframe title="Map &mdash; {esc(full)}"
        src="https://www.google.com/maps?q={q}&amp;output=embed"
        loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
    </div>
  </div>
</section>
'''

    builder = ""
    if p.get("team"):
        # Role on the left, name on the right, in the dl the facts table
        # already uses. Four names across four roles do not fit the prose
        # shape the Liebo block has, and a page with no photographs of its
        # team should not be inventing frames to leave empty.
        # Shepherd Group comes out of the list and goes above it, large,
        # because it is the one on this project with a photograph and a
        # page of its own to send somebody to.
        # A team entry is either a [role, name] pair or an object with a
        # photograph and a bio on it. Both spellings live in
        # data/properties.json, so a property that has nothing but names
        # still builds, and one that has faces gets them.
        def _norm(t):
            return dict(t) if isinstance(t, dict) else {"role": t[0], "name": t[1]}
        _team = [_norm(t) for t in p["team"]]
        # THE LEAD CARD. Ryan, 23 Dec: every new construction page gets one
        # firm above the row rather than a flat line of equals.
        #
        # His rule, in his words: Lakeland and Liebo "are going to lead on
        # all of theirs". So those two take it wherever they appear, ahead
        # of a developer who is also named, which is why Lakeland leads over
        # Hudson Peak on Cisco and Liebo leads over Ark on Rhonda. Anywhere
        # neither is on the job the developer leads, as Shepherd Group does
        # on Jefferson Davis; failing that the builder.
        #
        # Ryan is skipped: he is the developer on 607 Davis and 801 Belton
        # and he is also the listing agent, so leading here would put his
        # face twice on one page. He asked for Liebo on those two.
        _solo = None
        for _n in LEAD_FIRST:
            _solo = next((t for t in _team if t["name"] == _n), None)
            if _solo:
                break
        if not _solo:
            for _r in ("Developer", "Builder"):
                _solo = next((t for t in _team if t["role"] == _r
                              and t["name"] != "Ryan Stonehouse"), None)
                if _solo:
                    break
        # A lead card with no face and nothing to say is thinner than the
        # small card it replaces, so in that case there is no lead card.
        if _solo and not (_solo.get("photo") or _solo.get("bio")):
            _solo = None
        _rest = [t for t in _team if t is not _solo]

        # NO PHOTOGRAPH IS NOT AN EMPTY FRAME. A firm with no portrait gets
        # its initials in the same circle, which reads as finished rather
        # than as a hole: an acronym first word is the mark as it stands
        # (PW Estates, CLK Designs), otherwise the initials of the first two
        # words that are not filler. "mark" in the JSON overrides it.
        def _mark(t):
            if t.get("mark"):
                return t["mark"]
            ws = [w for w in re.split(r"[^A-Za-z0-9]+", t["name"]) if w]
            ws = [w for w in ws if w.lower() not in ("the", "and", "of", "at")]
            if ws and ws[0].isupper() and 2 <= len(ws[0]) <= 3:
                return ws[0]
            return "".join(w[0] for w in ws[:2]).upper()

        def _pcard(t):
            _key = "".join(c if c.isalnum() else "-" for c in t["role"].lower()).strip("-")
            if t.get("photo"):
                _face = (f'        <div class="p-partner__face">\n'
                         f'          <img src="../../media/{t["photo"]}" '
                         f'alt="{esc(t.get("alt") or t["name"])}" loading="lazy" decoding="async">\n'
                         f'        </div>')
            else:
                _face = ('        <div class="p-partner__face p-partner__face--mark" '
                         f'aria-hidden="true"><span>{esc(_mark(t))}</span></div>')
            _bio = t.get("bio") or []
            if isinstance(_bio, str):
                _bio = [_bio]
            _more = ""
            if _bio:
                _ps = "\n".join(f'        <p>{esc(x)}</p>' for x in _bio)
                _more = (f'\n      <div class="p-partner__more" id="bio-{_key}"><div>\n'
                         f'{_ps}\n'
                         f'      </div></div>\n'
                         f'      <button class="p-partner__toggle" aria-expanded="false" '
                         f'aria-controls="bio-{_key}">\n'
                         f'        <span>Read More</span><i aria-hidden="true"></i>\n'
                         f'      </button>')
            _page = PARTNER_PAGES.get(t["name"])
            _to = ""
            if _page:
                _to = (f'\n      <a class="p-build__link" href="../../developer/{_page}/">'
                       f'\n        <svg viewBox="0 0 24 24" aria-hidden="true">'
                       f'<path d="M8 5v14l11-7z"/></svg>'
                       f'\n        Their Projects\n      </a>')
            return (f'    <div class="p-partner">\n'
                    f'      <div class="p-partner__who">\n'
                    f'{_face}\n'
                    f'        <div>\n'
                    f'          <p class="p-partner__role">{esc(t["role"])}</p>\n'
                    f'          <p class="p-partner__name">{esc(t["name"])}</p>\n'
                    f'        </div>\n'
                    f'      </div>{_more}{_to}\n'
                    f'    </div>')

        _rows = "\n".join(_pcard(t) for t in _rest)
        # The grid is four columns. A row of two or three in it leaves a hole
        # on the right, so the row narrows to what it is holding.
        _mod = {1:" p-build__grid--1", 2:" p-build__grid--2",
                3:" p-build__grid--3"}.get(len(_rest), "")

        # Shepherd Group keeps the block above the row: it is the one on
        # these projects with a photograph and a page of its own to send
        # somebody to.
        # The lead card is built from the firm's own row in properties.json
        # now, not written out by hand. It carried Blake's photograph and two
        # paragraphs about Shepherd Group as literal text, which is why it
        # could only ever be Shepherd Group; those words are in the data with
        # everybody else's as of 23 Dec.
        _big = ""
        if _solo:
            _lphoto = ""
            if _solo.get("photo"):
                _lphoto = (f'    <div class="p-partner">\n'
                           f'      <div class="p-partner__photo">\n'
                           f'        <img src="../../media/{_solo["photo"]}" '
                           f'alt="{esc(_solo.get("alt") or _solo["name"])}" '
                           f'loading="lazy" decoding="async">\n'
                           f'      </div>\n'
                           f'    </div>\n')
            _lbio = _solo.get("bio") or []
            if isinstance(_lbio, str):
                _lbio = [_lbio]
            _lbody = "".join(f'      <p>{esc(x)}</p>\n' for x in _lbio)
            _lpage = PARTNER_PAGES.get(_solo["name"])
            _llink = ""
            if _lpage:
                # "Shepherd Group Projects", not the row's "Their Projects":
                # this card names the firm, so the control can too.
                _short = _solo["name"]
                for _suffix in (" Development", " Building Partners", " Builders",
                                " Development Group"):
                    if _short.endswith(_suffix) and len(_short) > len(_suffix) + 4:
                        _short = _short[:-len(_suffix)]
                        break
                _llink = (f'      <a class="p-build__link" '
                          f'href="../../developer/{_lpage}/">\n'
                          f'        <svg viewBox="0 0 24 24" aria-hidden="true">'
                          f'<path d="M8 5v14l11-7z"/></svg>\n'
                          f'        {esc(_short)} Projects\n'
                          f'      </a>\n')
            # With no photograph the text column would sit in the narrow half
            # of a two column grid with a hole beside it.
            _lmod = "" if _lphoto else " p-build--solo--text"
            _big = (f'  <div class="p-build--solo{_lmod}">\n'
                    f'{_lphoto}'
                    f'    <div class="p-partner">\n'
                    f'      <p class="p-partner__role">{esc(_solo["role"])}</p>\n'
                    f'      <p class="p-partner__name">{esc(_solo["name"])}</p>\n'
                    f'{_lbody}{_llink}'
                    f'    </div>\n'
                    f'  </div>\n\n')

        _link = ""
        _link = ""
        builder = f'''
<!-- ============================ BEHIND THE BUILD ========================== -->
<section class="p-sec p-sec--tight p-sec--build" aria-labelledby="build-h">
  <h2 class="p-eyebrow" id="build-h">Behind the Build</h2>
{_big}  <!-- THE TEAM THE WAY 515 SHENANDOAH DOES IT: a face beside the name and
       everything else behind a control, which is the shape that works
       whether or not there is a photograph or a word of bio to put in it.
       It was a dl of names, which was itself a fix for a row of empty
       portrait frames. -->
  <div class="p-build__grid{_mod}">
{_rows}
  </div>{_link}
</section>
'''
    elif p["builder"] == "liebo":
        builder = '''
<!-- ============================ BEHIND THE BUILD ========================== -->
<section class="p-sec p-sec--tight p-sec--build" aria-labelledby="build-h">
  <h2 class="p-eyebrow" id="build-h">Behind the Build</h2>
  <div class="p-lede">
    <p>Built by <strong>Liebo&nbsp;Builders</strong> &mdash; a Los&nbsp;Angeles
       design&ndash;build firm with more than twenty years and $250M in
       delivered work, now building in Middle&nbsp;Tennessee.</p>
    <p><a class="prop__cta" href="../../developer/liebo-builders/">Liebo Builders
      <svg viewBox="0 0 8 8" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">
        <path d="M2 1l3 3-3 3"/></svg></a></p>
  </div>
</section>
'''

    # --- the residence ------------------------------------------------------
    # The placeholder says the page is early rather than pretending it is
    # finished. A property with something true to say overrides it with
    # "story"; "features" is what the house has, which is the question a
    # Private Exclusive actually gets asked.
    # A story can be one string or several paragraphs. Public remarks run to
    # a dozen sentences and a single <p> of that is a wall; a three sentence
    # summary is one paragraph and should stay one. Both spellings work, and
    # a string with no blank line in it comes out exactly as it used to.
    _story = p.get("story")
    if isinstance(_story, (list, tuple)):
        _paras = [str(x).strip() for x in _story if str(x).strip()]
    elif _story:
        _paras = [x.strip() for x in str(_story).split("\n\n") if x.strip()]
    else:
        _paras = ["It is early here. What is settled is on this page; what is not is shown\n"
                  "       as a blank rather than guessed at, and fills in as the house does."]
    story = "</p>\n    <p>".join(esc(x) for x in _paras)
    # THE LINE UNDER A DESCRIPTION OF A HOUSE THAT IS NOT BUILT YET. Ryan
    # sends it with the copy: estimated completion, and finishes subject to
    # change. Set quieter than the paragraphs above it, because it qualifies
    # the description rather than being part of it, and a field rather than
    # a sentence in the story so the wording is the same on every page that
    # needs one.
    story_note = (f'\n    <p class="p-story__note">{esc(p["story_note"])}</p>'
                  if p.get("story_note") else "")
    feat = ""
    if p.get("features"):
        items = "\n".join(f"    <li>{esc(x)}</li>" for x in p["features"])
        feat = f'\n  <ul class="p-feat">\n{items}\n  </ul>\n'

    # --- the highlights ---------------------------------------------------
    # One rendering and its sentence, side by side. Nothing when the
    # property has none, which is every page but this one today.
    hl = ""
    if p.get("highlights"):
        # Photographs of a finished house are not renderings.
        _hl_title = p.get("highlights_title") or (
            "A Closer Look" if p.get("kind") == "resale" else "The Renderings")
        def _hlkey(h):
            # the pin's destination; a key in the JSON wins, else the title
            if h.get("key"):
                return h["key"]
            w = "".join(c if c.isalnum() else " " for c in h["title"].lower()).split()
            return "-".join(x for x in w if x not in ("the", "a", "an"))

        _rows = "\n".join(
            f'    <div class="p-hl__row'
            f'{" p-hl__row--" + h["shape"] if h.get("shape") else ""}'
            f'" id="hl-{_hlkey(h)}">\n'
            '      <figure class="p-hl__fig">\n'
            f'        <img src="../../media/{h["img"]}" '
            f'alt="{esc(h.get("alt") or h["title"])}" loading="lazy" decoding="async">\n'
            '      </figure>\n'
            '      <div>\n'
            f'        <p class="p-hl__t">{esc(h["title"])}</p>\n'
            f'        <p class="p-hl__p">{esc(h["text"])}</p>\n'
            '      </div>\n'
            '    </div>' for h in p["highlights"])
        hl = (
            '\n<!-- ============================== HIGHLIGHTS ===========================\n'
            '     One rendering, one paragraph, alternating sides. The gallery\n'
            '     further down still carries all of them; these are the ones\n'
            '     worth stopping on. -->\n'
            '<section class="p-sec p-sec--tight" aria-labelledby="hl-h">\n'
            f'  <h2 class="p-eyebrow" id="hl-h">{esc(_hl_title)}</h2>\n'
            '  <div class="p-hl">\n'
            + _rows +
            '\n  </div>\n</section>\n')
    # --- the parcels ------------------------------------------------------
    # Ryan, 24 Dec: on a land listing the thing a buyer is deciding is WHICH
    # PIECE, so it gets its own section rather than a line in the facts. Each
    # parcel sells on its own; he was asked and said they do not go together,
    # so the note says so rather than leaving somebody to ask.
    parcels = ""
    if p.get("parcels_list"):
        _ps = p["parcels_list"]
        _cards = "\n".join(
            f'    <div class="p-parcel">\n'
            f'      <p class="p-parcel__n">{esc(x["name"])}</p>\n'
            f'      <p class="p-parcel__a">{esc(x["acres"])}</p>\n'
            f'      <p class="p-parcel__p">{esc(x["price"])}</p>'
            + (f'\n      <p class="p-parcel__note">{esc(x["note"])}</p>' if x.get("note") else "")
            + '\n    </div>' for x in _ps)
        _note = (f'\n  <div class="p-lede">\n    <p class="p-parcel__foot">'
                 f'{esc(p["parcels_note"])}</p>\n  </div>' if p.get("parcels_note") else "")
        _mod = " p-parcels--2" if len(_ps) == 2 else ""
        parcels = f'''
<!-- =============================== THE PARCELS ============================
     What a buyer is actually choosing between. From data/properties.json. -->
<section class="p-sec p-sec--tight" aria-labelledby="parcel-h">
  <h2 class="p-eyebrow" id="parcel-h">The Parcels</h2>
  <div class="p-parcels{_mod}">
{_cards}
  </div>{_note}
</section>
'''

    # --- the floor plan ---------------------------------------------------
    # The drawings are ours to lay out; the architect's complete sheet is
    # what they link to. See _plan4 in the history for why.
    plan = ""
    if p.get("plan"):
        _pl = p["plan"]
        _full = f'../../media/{_pl["full"]}'
        _figs = "\n".join(
            f'    <div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in _pl["figures"])
        def _pins(fl):
            # A dot per rendering on this floor. x and y are percentages of
            # the drawing, measured off the image itself.
            if not fl.get("pins"):
                return ""
            return "\n" + "\n".join(
                f'        <a class="p-plan__pin" href="#hl-{pn["to"]}" '
                f'style="left:{pn["x"]}%;top:{pn["y"]}%" '
                f'aria-label="{esc(pn["label"])}"><b>{esc(pn["label"])}</b></a>'
                for pn in fl["pins"])

        _sheets = "\n".join(
            '    <figure class="p-plan__sheet">\n'
            f'      <p class="p-plan__floor">{esc(fl["name"])}<i>{esc(fl["sf"])}</i></p>\n'
            '      <div class="p-plan__img">\n'
            f'        <a href="{_full}">\n'
            f'          <img src="../../media/{fl["img"]}" '
            f'alt="{esc(fl["name"])} plan, {esc(p["address"])}" loading="lazy" decoding="async">\n'
            '        </a>'
            f'{_pins(fl)}\n'
            '      </div>\n'
            '    </figure>' for fl in _pl["floors"])
        _unit = f' &middot; {esc(_pl["unit"])}' if _pl.get("unit") else ""
        plan = (
            '\n<!-- ============================== FLOOR PLAN =============================\n'
            '     The drawings are cut out of the construction sheet; the address,\n'
            '     the areas and the floor names are rebuilt here in our own type on\n'
            '     our own paper. The link opens the architect\'s whole sheet. -->\n'
            f'<section class="p-plan{" p-plan--dark" if _pl.get("dark") else ""}" aria-labelledby="plan-h">\n'
            '  <h2 class="p-eyebrow" id="plan-h">Floor Plan</h2>\n'
            f'  <p class="p-plan__addr">{esc(p["address"])}{_unit}</p>\n'
            '  <dl class="p-plan__figs">\n'
            + _figs +
            '\n  </dl>\n'
            '  <div class="p-plans p-plans--1">\n'
            + _sheets +
            '\n  </div>\n'
            f'  <p class="p-plan__foot">{esc(_pl["note"])} '
            f'<a href="{_full}">Open the sheet as issued</a></p>\n'
            '</section>\n')
    # --- the gallery --------------------------------------------------------
    # Rooms, rows, frames, straight out of properties.json. The rows are what
    # the page is without JavaScript; gallery.js turns the same markup into a
    # contact sheet with a viewer, so the rows still have to be right.
    gal, gal_js = "", ""
    if p.get("gallery"):
        rooms = []
        for room in p["gallery"]:
            rows = []
            for r in room["rows"]:
                shape = f' p-gal__row--{r["shape"]}' if r.get("shape") else ""
                shots = "\n".join(
                    f'      <a class="p-shot" href="../../media/{f}">'
                    f'<img src="../../media/{f}" alt="{esc(alt)}" loading="lazy" decoding="async"></a>'
                    for f, alt in r["shots"])
                rows.append(f'    <div class="p-gal__row p-gal__row--{len(r["shots"])}{shape}">\n{shots}\n    </div>')
            body_rows = "\n".join(rows)
            if p.get("gallery_one"):
                # ONE GROUP, NOT ONE PER ROOM. Ryan, 22 Dec: all the
                # renderings in one block. The walk-through above a page
                # like this already does the storytelling room by room, so
                # the gallery is simply all of it at a size you can take in
                # at once. It matters to gallery.js too: it builds its
                # contact sheet and viewer from .p-gal groups and opens the
                # first, so a single group arrives open with its arrows.
                rooms.append(body_rows)
            else:
                rooms.append(f'  <div class="p-gal">\n'
                             f'    <div class="p-gal__head"><span>{esc(room["room"])}</span><i></i></div>\n'
                             f'{body_rows}\n  </div>')
        # Photographs of a finished house are not renderings.
        note = p.get("gallery_note") or (
            "" if p.get("kind") in ("resale", "land") else "Renderings")
        note_html = (f'  <div class="p-lede">\n'
                     f'    <p class="p-gal__note">{esc(note)}</p>\n'
                     f'  </div>\n\n') if note else ""
        if p.get("gallery_one"):
            # Land is photographed, not rendered, the same as a resale.
            _head = (p["gallery_one"] if isinstance(p["gallery_one"], str)
                     else "All Photographs"
                     if p.get("kind") in ("resale", "land")
                     else "All Renderings")
            rooms_html = (f'  <div class="p-gal">\n'
                          f'    <div class="p-gal__head"><span>{esc(_head)}</span><i></i></div>\n'
                          + "\n".join(rooms) + "\n  </div>")
        else:
            rooms_html = "\n\n".join(rooms)
        gal = f'''
<!-- ================================ GALLERY ===============================
     Rooms and rows from data/properties.json. gallery.js rebuilds this into
     a contact sheet with a viewer; with that file missing it stays rooms,
     frames, and a click that opens the picture. -->
<section class="p-sec p-sec--tight" aria-labelledby="gal-h">
  <h2 class="p-eyebrow" id="gal-h">Gallery</h2>
{note_html}{rooms_html}
</section>
'''
        gal_js = '''
<script defer src="../../gallery.js"></script>
'''

    # --- the film -----------------------------------------------------------
    # "film" in properties.json is a stem, not a path: "cm735-film" wants
    # media/cm735-film.mp4 beside media/cm735-film-poster.jpg. One value,
    # two files, and no way to set a poster that belongs to another film.
    # One film is a stem; several are a list of them. 2495 Deer Meadow was
    # the first to need two, an interior walk and an exterior flight, so the
    # frame is written once and repeated rather than widened.
    film, film_js = "", ""
    reels = []
    if p.get("films"):
        reels = list(p["films"])
    elif p.get("film"):
        reels = [{"stem": p["film"], "cap": p.get("film_cap"),
                  "note": p.get("film_note")}]
    if reels:
        blocks = []
        for i, r in enumerate(reels, 1):
            stem = r["stem"]
            cap  = r.get("cap") or "Watch the Project Update"
            note = r.get("note") or ""
            note_html = f'\n    <p class="p-film__note">{esc(note)}</p>' if note else ""
            blocks.append(f'''
  <div class="p-film">
    <div class="p-film__frame">
      <video id="pFilm{i}" playsinline preload="none"
             poster="../../media/{stem}-poster.jpg"
             aria-label="{esc(cap)} &mdash; {esc(p["address"])}">
        <source src="../../media/{stem}.mp4" type="video/mp4">
      </video>
      <button class="p-film__play" type="button"
              aria-label="{esc(cap)} &mdash; {esc(p["address"])}">
        <span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></span>
      </button>
    </div>
    <button class="p-film__cap" type="button">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>
      {esc(cap)}
    </button>{note_html}
  </div>
''')
        _h = "Film" if len(blocks) == 1 else "Films"
        film = (f'\n<!-- ================================== FILM ================================\n'
                f'     Self hosted. The sources are in media/ and a poster beside each;\n'
                f'     nothing is fetched until somebody presses play. -->\n'
                f'<section class="p-sec p-sec--tight" id="film" aria-labelledby="film-h">\n'
                f'  <h2 class="p-eyebrow" id="film-h">{_h}</h2>\n'
                + "".join(blocks) + '</section>\n')
        film_js = '''
<script>
/* The film. The frame holds a poster and a single mark until it is asked
   for; the first press is what hands the browser its own controls and
   starts the file downloading. Two ways in, the mark and the line of
   words, because a bare circle is not a control to everybody. Every
   frame on the page is wired, because a page may carry more than one,
   and starting one stops the others. */
const films = [...document.querySelectorAll(".p-film")];
films.forEach(box => {
  const v = box.querySelector("video");
  const b = box.querySelector(".p-film__play");
  const c = box.querySelector(".p-film__cap");
  if (!v || !b) return;
  const go = () => { b.hidden = true; v.controls = true; v.play(); };
  b.addEventListener("click", go);
  if (c) c.addEventListener("click", go);
  /* One at a time. A page may hold an exterior film and an interior one,
     and two soundtracks over each other is nobody's idea of a tour. */
  v.addEventListener("play", () => films.forEach(o => {
    const w = o.querySelector("video");
    if (w && w !== v && !w.paused) w.pause();
  }));
});
</script>
'''

    # --- the vertical film --------------------------------------------------
    if p.get("reel") and not p.get("film"):
        _r = p["reel"]
        _lab = esc(_r.get("label") or ("Short film of " + p["address"]))
        _note = (f'\n  <p class="p-film__note">{esc(_r["note"])}</p>'
                 if _r.get("note") else "")
        film = f'''
<!-- ================================== FILM ================================
     Shot in portrait, so it keeps the shape it was shot in. Nothing is
     fetched until it comes into view, and it plays without sound until
     somebody presses the button. -->
<section class="p-sec p-sec--tight" id="film" aria-labelledby="film-h">
  <h2 class="p-eyebrow" id="film-h">Film</h2>
  <div class="p-solo">
    <figure class="p-reel">
      <video id="reel1" playsinline muted loop preload="none"
             poster="../../media/{_r["poster"]}"
             aria-label="{_lab}">
        <source src="../../media/{_r["file"]}" type="video/mp4">
      </video>
      <button class="p-reel__sound" type="button" aria-pressed="false"
              aria-label="Unmute this film" data-sound="reel1">
        <svg class="off" viewBox="0 0 24 24" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4V5z"/><path d="m22 9-6 6"/><path d="m16 9 6 6"/></svg>
        <svg class="on"  viewBox="0 0 24 24" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4V5z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.5 5.5a9 9 0 0 1 0 13"/></svg>
      </button>
    </figure>
  </div>{_note}
</section>
'''
        film_js = '''
<script>
/* The reel. It is not asked for until it is on screen, it stops when it
   leaves, and it stays muted until the button says otherwise. A browser
   that refuses an autoplay leaves the poster up, which is the right
   failure. */
(() => {
  const reels = [...document.querySelectorAll(".p-reel video")];
  if (!reels.length) return;
  const quiet = matchMedia("(prefers-reduced-motion:reduce)").matches;
  const obs = new IntersectionObserver(entries => {
    entries.forEach(({target: v, isIntersecting}) => {
      if (isIntersecting) {
        if (v.preload === "none") v.preload = "auto";
        if (!quiet) v.play().catch(() => {});
      } else { v.pause(); }
    });
  }, {threshold:.35});
  reels.forEach(v => obs.observe(v));
  document.querySelectorAll(".p-reel__sound").forEach(btn => {
    const v = document.getElementById(btn.dataset.sound);
    btn.addEventListener("click", () => {
      const on = v.muted;
      v.muted = !on;
      if (on) { v.play().catch(() => {}); btn.setAttribute("data-on","");
                btn.setAttribute("aria-pressed","true");
                btn.setAttribute("aria-label","Mute this film"); }
      else { btn.removeAttribute("data-on");
             btn.setAttribute("aria-pressed","false");
             btn.setAttribute("aria-label","Unmute this film"); }
    });
  });
})();
</script>
'''

    # --- follow the build ---------------------------------------------------
    # No build to follow: no section. A resale is the case that makes this
    # worth saying out loud, but the flag has always been the right place.
    if not p["follow"]:
        follow = follow_js = ""
    # ONE AGENT OR TWO. A is only set when there is exactly one, because the
    # sentence that asks for the call cannot choose between two names. The
    # signup has no such problem: it needs somebody to land with, and two
    # listing agents are two people it can land with. 706 Davis is the first
    # property here with a pair, and it was printing the no-form notice.
    elif _AGS:
        # The house's own completion date if we have one. A signup that says
        # when the house is done is asking for a year of somebody's inbox
        # with the end of it in view.
        _comp = (p.get("completion") or "").strip()
        _lede = (f"The house completes in {esc(_comp)}. Leave your email and you will "
                 "get each update as it goes out: the renderings as they are released, "
                 "the milestones on site, and the week it comes to market."
                 if _comp else
                 "Leave your email and you will get each update as it goes out: the "
                 "renderings as they are released, the milestones on site, and the week "
                 "it comes to market.")
        follow = f'''
<section class="p-close__col" id="follow" aria-labelledby="follow-h">
  <h2 class="p-eyebrow" id="follow-h">Follow the Build</h2>
  <div class="p-lede">
    <p>{_lede}</p>
  </div>

  <form class="p-form p-form--one" id="followForm" novalidate>
    <label class="visually-hidden" for="followEmail">Email address</label>
    <input id="followEmail" name="email" type="email" placeholder="Enter your email"
           autocomplete="email" required>
    <div class="p-hp" aria-hidden="true">
      <label for="followWebsite">Website</label>
      <input id="followWebsite" name="website" type="text" tabindex="-1" autocomplete="off">
    </div>
    <button type="submit">Follow</button>
  </form>

  <p class="p-terms p-lede">We will use it for these updates and nothing else.
     See our <a href="../../privacy.html">Privacy Policy</a> and
     <a href="../../terms.html">Terms</a>.</p>
  <p class="p-note p-lede" id="followNote" role="status"></p>
</section>
'''
        follow_js = f'''
<script>
/* The follow-the-build signup. One endpoint for every property; the topic
   is what says which house, and therefore whose book the lead lands in.

   THE ONE PATH TO A THANK-YOU is a confirmed 200 with ok:true. Every other
   path, an offline browser included, says it did not go through and gives
   an address to write to instead. Thanking somebody for an address that
   was never stored is the one failure this form must not have. */
(() => {{
  const form = document.getElementById("followForm");
  if (!form) return;
  const note = document.getElementById("followNote");
  const btn  = form.querySelector("button[type=submit]");
  const say  = msg => {{ note.textContent = msg; note.setAttribute("data-on", ""); }};

  form.addEventListener("submit", async e => {{
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    if (data.website) return;                     // a bot filled the honeypot
    const email = String(data.email || "").trim();
    if (!email || !email.includes("@")) return say("Please add an email address.");

    data.name    = "Project updates sign-up";
    data.topic   = {json.dumps(p["address"] + " project updates")};
    data.message = {json.dumps("Sign-up from the " + full + " property page. Listing agent: " + (" and ".join(a["name"] for a in _AGS) if _AGS else "unassigned") + ".")};

    btn.disabled = true;
    const was = btn.textContent;
    btn.textContent = "Sending";
    say("Sending\u2026");

    try {{
      const res = await fetch({json.dumps(FOLLOW_ENDPOINT)}, {{
        method: "POST",
        headers: {{ "content-type": "application/json" }},
        body: JSON.stringify(data),
      }});
      const out = await res.json().catch(() => ({{}}));
      if (res.ok && out.ok) {{
        form.reset();
        say("You are on the list \u2014 the next update comes to you.");
        btn.textContent = "Done";
        return;                      // leave it disabled: one sign-up per visit
      }}
      say(out.error || "That did not go through. Please email " +
                       "connect@edengrovetennessee.com and we will add you.");
    }} catch {{
      say("That did not go through \u2014 you may be offline. Please email " +
          "connect@edengrovetennessee.com and we will add you.");
    }}
    btn.disabled = false;
    btn.textContent = was;
  }});
}})();
</script>
'''
    else:
        follow = '''
<section class="p-close__col" aria-labelledby="fol-h">
  <h2 class="p-eyebrow" id="fol-h">Follow the Build</h2>
  <div class="p-lede">
    <p>Weekly updates on this build go out as it goes up. To be added, call or
       text <a href="tel:+16158120066">(615)&nbsp;812-0066</a> or email
       <a href="mailto:connect@edengrovetennessee.com">connect@edengrovetennessee.com</a>.</p>
  </div>
</section>
'''
        follow_js = ""

    # --- presented by -------------------------------------------------------
    if _AGS:
        def _card(a):
            _t = (f'({a["tel"][:3]})&nbsp;{a["tel"][3:6]}-{a["tel"][6:]}'
                  if len(a["tel"]) == 10 and a["tel"].isdigit() else a["tel"])
            _ph = (f'      <div class="p-agent__photo">\n'
                   f'        <img src="../../media/{a["photo"]}" alt="{esc(a["name"])}" '
                   f'loading="lazy" decoding="async">\n'
                   f'      </div>\n') if a.get("photo") else (
                   '      <div class="p-agent__photo p-agent__photo--soon">\n'
                   '        <span>Photograph<br>coming soon</span>\n'
                   '      </div>\n')
            # ⚠ THE FIRM IS THE PERSON'S, NOT THE PAGE'S. This line said
            # "Eden Grove at Compass" for everybody. True of the five on the
            # roster, and false the moment a co-listing agent from outside the
            # team appears -- and the firm named in advertising is the one
            # thing TREC 1260-02-.12 is actually about. Defaults to Eden Grove,
            # so nothing moves for the five.
            _firm = a.get("firm") or "Eden Grove at Compass"
            # And the site line is ours. An outside agent is not reached
            # through our team page, so they do not get sent to it.
            _site = ('' if a.get("outside") else
                     '        <li><a href="../../team.html">edengrovetennessee.com</a></li>\n')
            return (f'    <div class="p-agent">\n'
                    f'{_ph}'
                    f'      <p class="p-agent__name">{esc(a["name"])}</p>\n'
                    f'      <ul>\n'
                    f'        <li>{esc(_firm)}</li>\n'
                    f'        <li><a href="tel:+1{a["tel"]}">{_t}</a></li>\n'
                    f'        <li><a href="mailto:{a["email"]}">{a["email"]}</a></li>\n'
                    f'{_site}'
                    f'      </ul>\n'
                    f'    </div>')
        agent_cards = "\n".join(_card(a) for a in _AGS)
        agents_mod = " p-agents--1" if len(_AGS) == 1 else ""
        # tel is gone from here: each card formats its own number in _card.
        presented = f'''
<section class="p-close__col" aria-labelledby="agents-h">
  <h2 class="p-eyebrow" id="agents-h">Presented By</h2>
  <div class="p-agents{agents_mod}">
{agent_cards}
  </div>
</section>
'''
    else:
        presented = '''
<section class="p-close__col" aria-labelledby="agents-h">
  <h2 class="p-eyebrow" id="agents-h">Presented By</h2>
  <div class="p-lede">
    <p>Eden Grove at Compass &mdash;
       <a href="tel:+16158120066">(615)&nbsp;812-0066</a>,
       <a href="mailto:connect@edengrovetennessee.com">connect@edengrovetennessee.com</a>.</p>
  </div>
</section>
'''

    # ---- how to ask about it ---------------------------------------------
    # An Active listing is on the open market and showable; a Private
    # Exclusive is neither, and Coming Soon is not yet. Saying the wrong one
    # of those is a fact error, not a wording preference. Where a property
    # has a listing agent, their own line answers faster than the general
    # number, and the fallback is what every page used to print.
    LEAD = {
        "Active":         "This one is on the market and showing now.",
        "Coming Soon":    "This one is not on the open market yet.",
        "Under Contract": "This one is under contract.",
    }
    inquire_lead = LEAD.get((p.get("status") or "").strip(),
                            "This is a Private Exclusive and is not on the open market.")
    # EVERY LISTING AGENT BY NAME, with their own direct number. The line
    # used to carry one agent's number when there was exactly one and the
    # house number otherwise, so as not to pick a favourite between two.
    # Naming both and giving both numbers answers that better, and is what
    # Jefferson Davis and 515 Shenandoah already did by hand.
    def _pretty(t):
        return (f"({t[:3]})&nbsp;{t[3:6]}-{t[6:]}"
                if len(t or "") == 10 and t.isdigit() else t)

    _subj = urllib.parse.quote(p["address"])
    if _AGS:
        _bits = [f'{esc(a["name"])} at\n       '
                 f'<a href="tel:+1{a["tel"]}">{_pretty(a["tel"])}</a>'
                 for a in _AGS]
        _who = " or ".join(_bits)
        _mail = _AGS[0]["email"]
        inquire_call = (f'Call or text {_who}, or email\n       '
                        f'<a href="mailto:{_mail}?subject={_subj}">{_mail}</a>.')
    else:
        inquire_call = ('To ask about it, call or text\n       '
                        '<a href="tel:+16158120066">(615)&nbsp;812-0066</a> or email\n       '
                        f'<a href="mailto:connect@edengrovetennessee.com?subject={_subj}">'
                        'connect@edengrovetennessee.com</a>.')

    # The inquiry handler, written per page for its own topic, beside the
    # follow handler and for the same reason: a copied one would put one
    # page's address on every page's inquiries.
    enq_js = "<script>" + ENQ_JS.replace("@@TOPIC@@", json.dumps(full + " inquiry")) + "</script>\n"

    # ---- the top of the page ---------------------------------------------
    # "Coming Soon" above "Active" is the page contradicting itself, so the
    # kicker is dropped on anything already on the market. Everything else
    # keeps the kicker, and with it the brass rule that hangs off it.
    _st = (p.get("status") or "").strip()
    # Not above Active, and not above Private Exclusive either. Both of
    # those are statuses in their own right, and a hero that prints two of
    # the site's four status words on one house contradicts itself. The
    # plate underneath already says which one it is.
    # OFF MARKET JOINED THE LIST ON 24 DEC and was not added here, so
    # 6636 Arno-Allisona printed "Coming Soon" over an "Off Market" plate:
    # exactly the contradiction the rule above exists to prevent. The test
    # is now which statuses the kicker is FOR rather than which it is not,
    # so the next status added is silent instead of wrong.
    hero_soon = ('<span class="p-hero__soon">Coming Soon</span>\n      '
                 if _st == "Coming Soon" else "")
    # A resale is finished, so there is no build to register for.
    hero_cta  = ("Request Information"
                 if _st == "Active" or p.get("kind") == "resale"
                 else "Register Interest")

    # The figures under the address, in the order the hand-built pages use
    # them, and only the ones we actually have. A property with none of them
    # gets no line and no rule rather than an empty frame.
    _baths = (p.get("baths") or "").strip()
    _m = re.match(r"^(\d+)\s*Full(?:,\s*(\d+)\s*Half)?$", _baths)
    if _m:
        _baths = _m.group(1) + ("." + _m.group(2) if _m.group(2) else "")
    _bits = [b for b in (
        (p.get("price") or "").strip(),
        f'{p["sqft"]} Sq Ft'  if p.get("sqft")  else "",
        f'{p["beds"]} Bed'    if p.get("beds")  else "",
        f'{_baths} Bath'      if _baths         else "",
    ) if b]
    hero_price = ('<p class="p-hero__price">'
                  + "<i>&middot;</i>".join(esc(b) for b in _bits)
                  + "</p>\n      ") if _bits else ""

    # ---- the description's control ------------------------------------------
    # Only built where there is a description long enough to be worth cutting;
    # four paragraphs is the floor. The measuring happens in the browser,
    # because the same words are a screen and a half on one phone and three
    # on another.
    story_js = story_more = ""
    if len(_paras) >= 4:
        # HIDDEN UNTIL THE SCRIPT DECIDES IT IS NEEDED. With no script the
        # attribute never comes off and the whole description is there, which
        # is the right failure. A short description gets no control at all.
        story_more = ('\n  <button class="p-story__more" type="button" hidden>'
                      'Continue reading<i aria-hidden="true"></i></button>')
        story_js = '''
<script>
/* A LONG DESCRIPTION ON A PHONE. Ryan, 23 Dec: show half and a control that
   says continue reading. The clip is set here rather than in the markup, so
   a page without JavaScript shows the whole description, and the decision is
   made against what the text measures on the device rather than against a
   word count. Once it is open it stays open, through rotation and resize. */
(() => {
  const story = document.querySelector(".p-story");
  const more  = document.querySelector(".p-story__more");
  if (!story || !more) return;
  const phone = matchMedia("(max-width:760px)");
  const apply = () => {
    if (story.hasAttribute("data-open")) return;
    const limit = 24 * parseFloat(getComputedStyle(document.documentElement).fontSize);
    const long  = story.scrollHeight > limit * 1.4;
    if (phone.matches && long) { story.setAttribute("data-clip", ""); more.hidden = false; }
    else { story.removeAttribute("data-clip"); more.hidden = true; }
  };
  more.addEventListener("click", () => {
    story.removeAttribute("data-clip");
    story.setAttribute("data-open", "");
    more.hidden = true;
  });
  apply();
  addEventListener("resize", apply);
})();
</script>
'''

    # ---- the closing band --------------------------------------------------
    # Ryan, 22 Dec: the listing agents on the left and Follow the Build on the
    # right, to condense the page. They were two full height sections, and the
    # signup sat above the agents, so a visitor met the form before they knew
    # who was selling the house. One band, two columns, at the foot of the
    # page. A property with only one of the two (a resale has no build to
    # follow; a property with no listing agent has nobody for a signup to land
    # with) gets a single centred column rather than a half empty band.
    _cols = [c for c in (presented, follow) if c.strip()]
    _ind = lambda t: "\n".join(("  " + l if l.strip() else l)
                               for l in t.strip("\n").split("\n"))
    _mod = "" if len(_cols) == 2 else " p-close--1"
    _lab = ("Presented by, and follow the build" if len(_cols) == 2
            else "Presented by" if presented.strip() else "Follow the build")
    close = (f'''
<!-- ====================== PRESENTED BY, AND THE LIST ======================
     The agents and the signup, side by side, at the point where somebody who
     has read the page is deciding what to do next: call, or stay in touch.

     THE SIGNUP MUST NEVER THANK SOMEBODY FOR AN ADDRESS THAT WAS NOT STORED.
     The one path to a thank-you is a confirmed 200 with ok:true; every other
     path says it did not go through and gives an address to write to. -->
<section class="p-sec p-sec--tight" aria-label="{_lab}">
  <div class="p-close{_mod}">
{(chr(10) + chr(10)).join(_ind(c) for c in _cols)}
  </div>
</section>
''') if _cols else ""

    _res_h = "The Land" if p.get("kind") == "land" else "The Residence"
    body = f'''<body>

<!-- ==========================================================================
     {full.upper()}

     GENERATED. Do not hand-edit: run data/build-property-pages.py, which
     rebuilds this from data/properties.json and the chrome of the donor
     page. Anything typed in here is lost on the next run.

     Every fact this page has not got prints a rule rather than being left
     out, so the gap is visible and someone can fill it.
     ========================================================================== -->

<section class="{hero_cls}"{hero_style} id="top">{hero_img}
  <div class="hero__scrim"></div>
{bar}

  <div class="p-hero__body">
    <div class="reveal" style="animation-delay:.5s">
      {hero_soon}<span class="p-hero__status">{esc(p["status"])}</span>
      <h1>{h1}</h1>
      {hero_price}<a class="p-hero__cta" href="#inquire">{hero_cta}</a>
    </div>
  </div>
</section>

<!-- ============================== {_res_h.upper()} =========================== -->
<section class="p-sec" aria-labelledby="res-h">
  <h2 class="p-eyebrow" id="res-h">{_res_h}</h2>
  <div class="p-story">
    <p>{story}</p>{story_note}
  </div>
{story_more}
{feat}
  <dl class="p-facts">
{facts_block(p)}
  </dl>
</section>
{parcels}{film}{hl}{plan}{gal}{builder}{loc}{close}
<!-- ================================ INQUIRE =============================== -->
<section class="p-sec p-sec--tight" id="inquire" aria-labelledby="enq-h">
  <h2 class="p-eyebrow" id="enq-h">Inquiries</h2>
  <div class="p-lede">
    <p>{inquire_lead} {inquire_call}</p>
  </div>
  <form class="p-form" id="enqForm" novalidate>
    <label class="visually-hidden" for="enqName">Name</label>
    <input id="enqName" name="name" placeholder="Name" autocomplete="name" required>
    <label class="visually-hidden" for="enqEmail">Email</label>
    <input id="enqEmail" name="email" type="email" placeholder="Email" autocomplete="email" required>
    <label class="visually-hidden" for="enqPhone">Phone</label>
    <input id="enqPhone" name="phone" type="tel" placeholder="Phone" autocomplete="tel">
    <label class="visually-hidden" for="enqMsg">Message</label>
    <textarea id="enqMsg" name="message" placeholder="Message" rows="3"></textarea>
    <div class="p-hp" aria-hidden="true">
      <label for="enqWebsite">Website</label>
      <input id="enqWebsite" name="website" type="text" tabindex="-1" autocomplete="off">
    </div>
    <div class="p-consent">
      <input type="checkbox" id="enqSms" name="sms_consent" value="yes">
      <label for="enqSms">I agree to receive text messages from Eden Grove at the number above, about my inquiry and about properties I have asked to hear about. Consent is not a condition of any purchase. Message frequency varies. Message and data rates may apply. Reply <strong>STOP</strong> to opt out, <strong>HELP</strong> for help. See our <a href="../../privacy.html#text-messages">Privacy Policy</a> and
        <a href="../../terms.html#text-messages">Terms</a>.</label>
    </div>
    <input type="hidden" name="sms_consent_text" value="I agree to receive text messages from Eden Grove at the number above, about my inquiry and about properties I have asked to hear about. Consent is not a condition of any purchase. Message frequency varies. Message and data rates may apply. Reply STOP to opt out, HELP for help.">
    <input type="hidden" name="sms_consent_version" value="2026-10-04">
    <button type="submit">Send</button>
  </form>
  <p class="p-note p-lede" id="enqNote" role="status"></p>
</section>

'''
    return head_for(p, head) + body + tail.replace("</body>", story_js + gal_js + film_js + follow_js + enq_js + "</body>")

ENQ_JS = r"""
/* ---- inquiry form ----
   Posts to POST /__contact on the dashboard Worker, the same endpoint the
   contact page and every Follow the Build signup use. Its
   CONTACT_TO_DEFAULT is connect@edengrovetennessee.com, so this lands where
   everything else on the site lands.

   WRITTEN PER PAGE, NEVER COPIED FROM THE DONOR. The topic says which page
   the inquiry came from; one copied handler would put one address on every
   page's inquiries, which is how Jefferson Davis's topic once reached every
   generated signup.

   THE ONE PATH TO A THANK-YOU is a confirmed 200 with ok:true. Every other
   path, an offline browser included, says it did not send and gives a number
   and an address. */
(() => {
  const form = document.getElementById("enqForm");
  if (!form) return;
  const note = document.getElementById("enqNote");
  const btn  = form.querySelector("button[type=submit]");
  const say  = m => { note.textContent = m; note.setAttribute("data-on", ""); };

  form.addEventListener("submit", async e => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    if (data.website) return;                   // a bot filled the honeypot
    if (!String(data.name  || "").trim()) return say("Please add your name.");
    if (!String(data.email || "").trim()) return say("Please add an email address.");
    data.topic = @@TOPIC@@;

    btn.disabled = true;
    const was = btn.textContent;
    btn.textContent = "Sending";
    say("Sending\u2026");

    try {
      const res = await fetch("https://dashboard.edengrovetennessee.com/__contact", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(data),
      });
      const out = await res.json().catch(() => ({}));
      if (res.ok && out.ok) {
        form.reset();
        say("Thank you \u2014 that has reached us. We will come back to you shortly.");
        btn.textContent = "Sent";
        return;                      // leave it disabled: one send per visit
      }
      say(out.error || "We could not send that just now. Please call (615) 812-0066 " +
                       "or email connect@edengrovetennessee.com.");
    } catch {
      say("That did not send \u2014 you may be offline. Please call (615) 812-0066 " +
          "or email connect@edengrovetennessee.com.");
    }
    btn.disabled = false;
    btn.textContent = was;
  });
})();
"""


def main():
    cfg = json.load(open(DATA, encoding="utf-8"))
    head, bar, tail = chrome()
    want = sys.argv[1:] or None
    n = 0
    for p in cfg["properties"]:
        if want and p["slug"] not in want: continue
        d = os.path.join(ROOT, "property", p["slug"])
        os.makedirs(d, exist_ok=True)
        html = page(p, cfg["agents"], head, bar, tail)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)
        flags = []
        if not p["agent"]: flags.append("no agent -> no signup form")
        if not p["hero"]:  flags.append("no image -> veil falls back to a ground")
        if not p["town"]:  flags.append("no town published -> no map")
        print(f'  property/{p["slug"]}/  {len(html):>7,}  {"; ".join(flags) or "complete"}')
        n += 1
    print(f"\n{n} page(s)")

if __name__ == "__main__":
    main()
