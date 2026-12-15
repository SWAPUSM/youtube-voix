"""Decoupage de la video Nike. Lance : python videos/nike/build_scenes.py"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
ORANGE = [255, 106, 0]
GOLD = [255, 212, 0]


def at_(s, at):
    if at:
        s["at"] = at
    return s


def clip(ref, start=0, at=None, **kw):
    return at_({"clip": "clips:" + ref, "start": start, **kw}, at)


def real(ref, at=None, **kw):
    return at_({"img": True, "pick": "real:" + ref, **kw}, at)


def card(ref, at=None, **kw):
    return at_({"img": True, "card": True, "pick": "real:" + ref, **kw}, at)


def words(lines, at=None, cues=None, **kw):
    s = {"words": lines, **kw}
    if cues:
        s["cues"] = {f"w{k}": c for k, c in enumerate(cues) if c}
    return at_(s, at)


def title(text, kicker=None, at=None, **kw):
    s = {"title": text, **kw}
    if kicker:
        s["kicker"] = kicker
    return at_(s, at)


def screen(key, at=None, mark=None, **kw):
    s = {"screen": key, **kw}
    if mark:
        s.setdefault("cues", {})["mark"] = mark
    return at_(s, at)


def tl(years, frm, focus, caption=None, at=None, **kw):
    t = {"years": years, "from": frm, "focus": focus}
    if caption:
        t["caption"] = caption
    return at_({"timeline": t, **kw}, at)


def profile(ref, name, facts, kicker=None, at=None, cues=None, **kw):
    s = {"profile": {"name": name, "facts": facts, **({"kicker": kicker} if kicker else {}), **kw},
         "img": True, "pick": "real:" + ref}
    if cues:
        s["cues"] = {f"f{k}": c for k, c in enumerate(cues) if c}
    return at_(s, at)


def quote(text, by, at=None, cue=None, **kw):
    s = {"quote": text, "by": by, **kw}
    if cue:
        s["cues"] = {"w0": cue}
    return at_(s, at)


def stat(ref, to, at=None, cue=None, **kw):
    st = {"to": to}
    for k in ("prefix", "suffix", "dec", "from", "kicker", "sub", "side", "size"):
        if k in kw:
            st[k] = kw.pop(k)
    s = {"stat": st, **kw}
    if ref:
        s["pick"] = ref if ":" in ref and ref.split(":")[0] in ("real", "clips") else "real:" + ref
    if cue:
        s["cues"] = {"count": cue}
    return at_(s, at)


def hf(tpl, data=None, at=None, cues=None, pick=None, sfx=None, **kw):
    """Animation motion design (dossier hf/, rendue en HTML image par image)."""
    s = {"hf": tpl, "data": data or {}, **kw}
    if cues:
        s["cues"] = cues
    if pick:
        s["pick"] = pick if ":" in pick and pick.split(":")[0] in ("real", "clips") else "real:" + pick
    if sfx:
        s["sfx"] = sfx
    return at_(s, at)



def hero(value, cue, at=None, pick=None, **data):
    return hf("hero_number", {"value": value, **data}, at=at, cues={"count": cue}, pick=pick,
              sfx=[["impact", "count", 0.9]])


def chapter(text, kicker, pick=None, at=None):
    return hf("chapter", {"title": text, "kicker": kicker}, at=at, pick=pick,
              sfx=[["riser", -1.3, 0.7], ["impact", 0.3, 0.7]])



YEARS = [1962, 1964, 1971, 1984, 1988, 1996, 1998, 2026]

P = {}
# ------------------------------------------------------------------ accroche
P[1] = [clip("running:2", 1, big="$46 billion a year", cues={"big": "forty six billion dollars"}),
        real("nikestore:4", at="It is the", label="Nike · the world's biggest sportswear company", move="push")]
P[2] = [words(["Nike does not", "*make shoes.*"], cues=["Nike does not", "make shoes"], size=150, style="stamp"),
        clip("factory:4", 1, at="Nearly every pair", big="Not Nike's factory", cues={"big": "Nike does not own"})]
P[3] = [clip("sneakers:2", 1, big="So what is Nike selling?", cues={"big": "what exactly is Nike selling"}),
        real("valiant:6", at="How did a", big="A car full of sneakers", cues={"big": "car full of Japanese sneakers"},
             style="lower"),
        clip("protest:1", 1, at="And why did", big="Almost destroyed", cues={"big": "almost destroy itself"})]
P[4] = [chapter("Nike", "The hidden story of", pick="nikestore:7")]
# ------------------------------------------------------------------ chapitre 1
P[5] = [chapter("The car trunk", "Chapter 1", pick="oregon:0"),
        profile("knight:0", "Phil Knight", ["Runner from Oregon", "Coached by Bill Bowerman", "Stanford business school"],
                kicker="Co-founder", at="He had run", cues=["run track", "Bill Bowerman", "Stanford"])]
P[6] = [real("stanford:0", label="Stanford University", move="push"),
        words(["Made in Japan:", "*cheap and good.*"], at="Cheap, good quality", cues=["Cheap, good quality", "made in Japan"],
              size=140),
        clip("running:1", 1, at="Knight believed", big="Next: running shoes", cues={"big": "running shoes"})]
P[7] = [tl(YEARS, 1962, 1962, "Japan", cues={"move": "flew to Japan"}),
        real("kobe:1", at="He walked into", label="Kobe, Japan · home of Onitsuka", move="left"),
        real("tiger:0", at="And when they", big="Blue Ribbon Sports", cues={"big": "Blue Ribbon Sports"})]
P[8] = [words(["There was no", "*Blue Ribbon Sports.*"], cues=["There was no", "Not yet"], size=130),
        clip("container:1", 1, at="But Onitsuka", big="Samples on the way", cues={"big": "send him samples"})]
P[9] = [tl(YEARS, 1962, 1964, "January 1964", cues={"move": "January nineteen sixty four"}),
        clip("handshake:0", 1, at="Knight and his", big="A handshake", cues={"big": "shook hands"}),
        hero(500, "five hundred dollars", at="Each put in", pick="knight:1", prefix="$", kicker="Each partner put in",
             sub="1964"),
        real("tiger:0", at="Their first order", big="300 pairs", cues={"big": "three hundred pairs"}, style="lower")]
P[10] = [real("valiant:1", label="A Plymouth Valiant · Knight's first 'store'", move="left"),
         real("hayward:4", at="He drove from", big="Track meet to track meet", cues={"big": "track meet to track meet"}),
         hero(254, "two hundred and fifty four dollars", at="That first year", pick="valiant:6", prefix="$",
              kicker="Profit · first year", sub="Phil Knight, 1998 speech")]
P[11] = [words(["They did not", "*make shoes.*"], at="Because from day", cues=["did not make shoes", "with a story"],
               size=150, style="stamp")]
# ------------------------------------------------------------------ chapitre 2
P[12] = [chapter("The waffle iron", "Chapter 2", pick="hayward:3")]
P[13] = [clip("workshop:0", 1, big="Cut. Glue. Rebuild.", cues={"big": "cut them, glued them"}),
         clip("track:5", 1, at="He wanted them", big="Lighter. Softer. Better.", cues={"big": "lighter, softer, better"}),
         real("cortez2:0", at="His ideas helped", label="The Nike Cortez", move="push")]
P[14] = [tl(YEARS, 1964, 1971, "1971", cues={"move": "nineteen seventy one"}),
         real("waffleiron:1", at="He looked at", big="His wife's waffle iron", cues={"big": "waffle iron"})]
P[15] = [clip("waffle:5", 1, big="Liquid rubber", cues={"big": "liquid rubber"}),
         words(["A ruined", "*wedding gift.*"], at="The waffle iron", cues=["was ruined", "wedding gift"], size=150),
         real("bowerman:0", at="But the pattern", big="The waffle sole", cues={"big": "waffle sole"}, style="lower")]
P[16] = [real("waffle2:0", label="Waffle sole · Nike", move="push"),
         clip("running:4", 1, at="And it became", big="A best seller", cues={"big": "best selling"})]
P[17] = [clip("contract:0", 1, big="It ended in court", cues={"big": "ended in court"}),
         clip("sneakers:4", 1, at="Knight and Bowerman", big="Their own brand. Fast.", cues={"big": "their own brand"})]
P[18] = [words(["Born in", "*a dream.*"], cues=["Jeff Johnson", "in a dream"], size=150),
         real("nikegoddess:0", at="Nike. The Greek", label="Nike · Greek goddess of victory · Louvre", move="push")]
P[19] = [real("psu:7", label="Portland State University", move="left"),
         clip("drawing:1", 1, at="called Carolyn", big="Carolyn Davidson", cues={"big": "Carolyn Davidson"})]
P[20] = [clip("drawing:2", 1, big="A swoosh", cues={"big": "A swoosh"}),
         hero(35, "Thirty five dollars", at="She sent", pick="nikestore:0", prefix="$", kicker="Price of the swoosh",
              sub="1971")]
P[21] = [quote("I don't love it, but it will grow on me.", "Phil Knight · on the swoosh (reported)",
               cue="I don't love it")]
P[22] = [real("nikestore:6", label="The swoosh · one of the world's best-known logos", move="push"),
         clip("money:5", 1, at="Years later", big="A gold ring. 500 shares.", cues={"big": "gold swoosh ring"})]
P[23] = [words(["The swoosh was", "*the product.*"], cues=["not just a logo", "It was the product"], size=150,
               style="stamp")]
P[24] = [hf("model_flow", {"title": "What Nike really sells", "labels": ["Factory", "Shoe", "Swoosh"],
                           "icons": ["store", "key", "money"], "chips": ["Rubber, foam, fabric", "Anyone can make",
                                                                       "Only Nike"]},
            cues={"top": "think about it", "k0": "rubber, foam", "k1": "Anyone with a factory", "k2": "Only Nike"},
            sfx=[["pop", "k0", 0.8], ["pop", "k1", 0.9], ["pop", "k2", 1.0]])]
P[25] = [clip("crowd:0", 1, big="It needed heroes", cues={"big": "It needed heroes"})]
# ------------------------------------------------------------------ chapitre 3
P[26] = [chapter("The hero", "Chapter 3", pick="jordan2:0"),
         clip("gym:1", 1, at="A rival called", big="Reebok and aerobics", cues={"big": "aerobics shoes"}),
         clip("stock:2", 1, at="And in nineteen", big="First quarterly loss", cues={"big": "first quarterly loss"})]
P[27] = [words(["It needed", "*a miracle.*"], cues=["needed a", "miracle"], size=170, style="stamp")]
P[28] = [real("unc:2", label="University of North Carolina", move="left"),
         profile("jordan2:0", "Michael Jordan", ["21 years old", "North Carolina", "Basketball"], kicker="1984",
                 at="His name was", cues=["His name was", "Michael Jordan", ""])]
P[29] = [clip("basketball:0", 1, big="He did not want Nike", cues={"big": "did not want Nike"}),
         {"cols": [{"big": "Adidas", "sub": "loved"}, {"big": "Converse", "sub": "in college"},
                   {"big": "Nike", "sub": "running only", "highlight": True}],
          "at": "He loved Adidas", "cues": {"c0": "loved Adidas", "c1": "wore Converse", "c2": "running company"}}]
P[30] = [clip("car_road:0", 1, big="His mother pushed him", cues={"big": "his mother"})]
P[31] = [hero(500000, "five hundred thousand dollars", pick="jordan2:1", prefix="$", kicker="Per year · 5 years",
              sub="Jordan's first Nike deal, 1984"),
         clip("money:1", 1, at="But the real", big="A cut of every shoe", cues={"big": "a cut of every shoe"})]
P[32] = [words(["Not paying him.", "*Building a brand.*"], cues=["wear shoes", "building a brand"], size=140,
               style="stamp")]
P[33] = [clip("basketball:2", 1, big="The NBA stepped in", cues={"big": "league stepped in"}),
         real("airjordan2:7", at="The NBA had", big="Red and black", cues={"big": "red and black"}, style="lower")]
P[34] = [words(["Nike did", "*the opposite.*"], cues=["Nike did", "the opposite"], size=160),
         clip("basketball:5", 1, at="These shoes are", big="Too bold for the league", cues={"big": "so bold"})]
P[35] = [hero(3, "three million dollars", pick="airjordan2:1", prefix="$", suffix="M", kicker="Air Jordan goal",
              sub="First year")]
P[36] = [hero(126, "one hundred and twenty six million", pick="airjordan2:4", prefix="$", suffix="M",
              kicker="Air Jordan sales", sub="First year")]
P[37] = [clip("basketball:3", 1, big="Billions every year", cues={"big": "billions of dollars every year"}),
         hero(1.3, "one point three billion", at="And according to", pick="jordan2:6", prefix="$", suffix="B", dec=1,
              kicker="Jordan's earnings from Nike", sub="Forbes estimate")]
P[38] = [real("airjordan2:1", big="A logo. A hero. A voice.", cues={"big": "A voice"}, label="Air Jordan 1 · 1985", move="push")]
P[39] = [chapter("Three words", "Chapter 4", pick="goldengate:1"),
         clip("office:3", 1, at="In nineteen eighty", big="1988 · Dan Wieden", cues={"big": "Dan Wieden"})]
P[40] = [real("goldengate:6", big="The strangest place", cues={"big": "the strangest"}, label="Alcatraz, San Francisco Bay"),
         words(["\"Let's", "*do it.\"*"], at="Gilmore said", cues=["Gilmore said", "let's do it"], size=190,
               style="stamp")]
P[41] = [words(["Just", "*do it.*"], cues=["changed one word", "Just do it"], size=220, style="stamp")]
P[42] = [clip("bridge:2", 1, big="Walt Stack, 80", cues={"big": "Walt Stack"}),
         real("goldengate:3", at="running across", label="Golden Gate Bridge · San Francisco", move="push")]
P[43] = [clip("sunrise_run:2", 1, big="It was about you", cues={"big": "It was about you"})]
P[44] = [hf("race", {"kicker": "North America", "title": "Nike's share of sports shoes",
                     "items": [{"name": "1988", "value": 18, "prefix": "", "suffix": "%"}, {"name": "1998", "value": 43, "hl": True, "prefix": "", "suffix": "%"}],
                     "flash": "18% → 43%", "source": "Market share, 1988–1998"},
            cues={"b0": "eighteen percent", "b1": "forty three percent", "flash": "forty three percent"},
            sfx=[["impact", "flash", 0.7]])]
P[45] = [{"cols": [{"big": "$35", "sub": "a logo"}, {"big": "1", "sub": "basketball player"},
                   {"big": "3", "sub": "words", "highlight": True}],
          "cues": {"c0": "thirty five dollar logo", "c1": "A basketball player", "c2": "Three words"}},
         clip("crowd:1", 1, at="All of it", big="All of it: emotion", cues={"big": "was emotion"})]
P[46] = [clip("shopping:2", 1, big="One simple question", cues={"big": "a simple question"})]
# ------------------------------------------------------------------ chapitre 5
P[47] = [chapter("Who makes the shoes?", "Chapter 5", pick="indonesia:1")]
P[48] = [real("beaverton:0", label="Nike headquarters · Beaverton, Oregon", move="left"),
         clip("container:2", 1, at="to have them", big="Made far away", cues={"big": "made far away"}),
         {"map": {"from": [70, -15, 150, 45], "to": [90, -12, 140, 40],
                  "highlight": ["Japan", "South Korea", "Taiwan", "Indonesia", "China", "Vietnam"], "move_time": 1.2},
          "label": "Japan → Korea → Taiwan → Indonesia, China, Vietnam", "at": "First Japan",
          "cues": {}}]
P[49] = [words(["No factories.", "*Just contracts.*"], cues=["No factories", "Just contracts"], size=150),
         clip("money:0", 1, at="No workers", big="Brilliant for profits", cues={"big": "No workers"})]
P[50] = [clip("workshop:4", 1, big="Inside those factories?", cues={"big": "inside those factories"})]
P[51] = [tl(YEARS, 1988, 1996, "1993 · Indonesia", cues={"move": "nineteen ninety three"}),
         real("indonesia:1", at="Low pay.", big="Low pay. Long hours.", cues={"big": "Long hours"}, style="lower")]
P[52] = [clip("sneakers:5", 1, big="Life magazine · 1996", cues={"big": "Life magazine"}),
         words(["Children stitching", "*soccer balls.*"], at="with photos", cues=["children stitching", "soccer balls"],
               size=140)]
P[53] = [clip("protest:3", 1, big="Students protested", cues={"big": "Students protested"}),
         screen("lithub", at="They demanded", mark="cut their deals"),
         clip("protest:0", 1, at="A college soccer", big="A coach quit", cues={"big": "quit his job"})]
P[54] = [words(["Dreams →", "*nightmares.*"], cues=["sold dreams", "nightmares"], size=170, style="stamp")]
P[55] = [clip("shopping:4", 1, big="Nothing to fall back on", cues={"big": "nothing else to fall back on"})]
P[56] = [tl(YEARS, 1996, 1998, "May 1998", cues={"move": "May nineteen ninety eight"}),
         real("pressclub:5", at="Phil Knight walked", label="National Press Club · Washington", move="push")]
P[57] = [quote("The Nike product has become synonymous with slave wages, forced overtime, and arbitrary abuse.",
               "Phil Knight · Nike CEO · May 1998", cue="The Nike product")]
P[58] = [screen("stanford_1998", mark="admitting they had a point")]
P[59] = [{"cols": [{"big": "Age", "sub": "higher minimum"}, {"big": "Inspectors", "sub": "from outside"},
                   {"big": "Rules", "sub": "for suppliers", "highlight": True}],
          "cues": {"c0": "higher minimum age", "c1": "Outside inspectors", "c2": "Better rules"}}]
P[60] = [clip("factory:4", 2, big="It did not fix everything", cues={"big": "did not fix everything"}),
         clip("running:0", 1, at="And slowly", big="The brand recovered", cues={"big": "the brand recovered"})]
# ------------------------------------------------------------------ chapitre 6
P[61] = [chapter("Nike today", "Chapter 6", pick="beaverton:0")]
P[62] = [clip("workshop:4", 4, big="Independent contractors", cues={"big": "independent contractors"}),
         hero(97, "Almost one hundred", at="Almost one hundred", pick="vietnam2:5", kicker="Shoe factories",
              sub="11 countries · ~15 manufacturers · Nike 10-K 2025")]
P[63] = [{"map": {"from": [90, -12, 140, 40], "to": [100, 5, 112, 24], "highlight": ["Vietnam"], "move_time": 1.2},
          "label": "Vietnam · over half of all Nike shoes", "cues": {}},
         screen("asset_vietnam", at="Indonesia and China", mark="most of the rest")]
P[64] = [{"cols": [{"big": "Design", "sub": "Nike"}, {"big": "Market", "sub": "Nike"},
                   {"big": "Build", "sub": "someone else", "highlight": True}],
          "cues": {"c0": "designs the shoes", "c1": "markets them", "c2": "Someone else"}}]
P[65] = [clip("money:3", 1, big="Where does the money go?", cues={"big": "where does the money go"})]
P[66] = [hero(4.7, "four point seven billion", pick="nikestore:4", prefix="$", suffix="B", dec=1,
              kicker="Demand creation · 1 year", sub="Advertising, athletes, events · Nike FY2026"),
         clip("crowd:4", 1, at="Advertising.", big="Ads. Athletes. Events.", cues={"big": "Big sporting events"})]
P[67] = [words(["A machine", "*for desire.*"], cues=["real factory", "machine for desire"], size=160, style="stamp")]
P[68] = [clip("stock:2", 1, big="The machine broke down", cues={"big": "break down"})]
P[69] = [clip("phone_shop:1", 1, big="Its own app and website", cues={"big": "own app and website"}),
         clip("shopping:2", 1, at="and pulled back", big="Fewer shops", cues={"big": "pulled back"}),
         real("hoka:1", at="Meanwhile, newer", big="On and Hoka", cues={"big": "On and Hoka"}, style="lower")]
P[70] = [screen("bw_fy25", mark="fell by ten percent"),
         hero(44, "forty four percent", at="Its profit", pick="nikestore:6", prefix="-", suffix="%",
              kicker="Profit · FY2025", sub="Nike results")]
P[71] = [real("swoosh2:7", label="Nike headquarters · Beaverton, Oregon", move="left"),
         clip("office:3", 3, at="Elliott Hill", big="Elliott Hill: intern to CEO", cues={"big": "Elliott Hill"})]
P[72] = [{"cols": [{"big": "Sport", "sub": "back to"}, {"big": "Athletes", "sub": "back to"},
                   {"big": "Stores", "sub": "back to", "highlight": True}],
          "cues": {"c0": "Go back to sport", "c1": "Go back to athletes", "c2": "back to the stores"}},
         clip("track:0", 1, at="In other words", big="Selling the story", cues={"big": "selling the story"})]
P[73] = [clip("stock:0", 1, big="Stopped falling", cues={"big": "stopped falling"}),
         hero(46.4, "forty six billion", at="Sales for the", pick="nikestore:4", prefix="$", suffix="B", dec=1,
              kicker="Sales · year to May 2026", sub="Flat · Nike results"),
         screen("morningstar", at="Sales in China", mark="still under pressure")]
# ------------------------------------------------------------------ fin
P[74] = [clip("sunrise_run:2", 5, big="Is the magic still working?", cues={"big": "still working"})]
P[75] = [real("valiant:1", label="Where it began · a car trunk", move="push"),
         words(["300 pairs.", "*Someone else's shoes.*"], at="A young man", cues=["three hundred pairs",
                                                                                  "someone else's shoes"], size=130)]
P[76] = [real("swoosh2:7", big="60 years later", cues={"big": "Sixty years later"}, label="Nike headquarters · Beaverton"),
         words(["It never", "*really did.*"], at="It never", cues=["It never", "really did"], size=170, style="stamp")]
P[77] = [clip("sneakers:0", 1, big="The feeling", cues={"big": "the feeling"}),
         clip("sunrise_run:5", 1, at="A little faster", big="Faster. Stronger.", cues={"big": "A little stronger"}),
         real("jordan2:1", at="A little more", big="A little more like Jordan", cues={"big": "like Michael Jordan"},
              style="lower")]
P[78] = [{"cols": [{"big": "$35", "sub": "a logo"}, {"big": "3", "sub": "borrowed words"},
                   {"big": "1", "sub": "reluctant star", "highlight": True}],
          "cues": {"c0": "thirty five dollar logo", "c1": "Three words", "c2": "basketball player"}}]
P[79] = [words(["Not shoes.", "*A story.*"], cues=["Not shoes", "A story"], size=190, style="stamp"),
         real("nikestore:7", at="And the whole", big="The world keeps buying", cues={"big": "keeps buying"})]
P[80] = [real("nikestore:6", big="Which empire next?", cues={"big": "comments"}),
         clip("city_night:1", 2, at="And if you", big="Subscribe", cues={"big": "subscribe"})]


PALETTE = [[1, ORANGE], [5, [200, 140, 60]], [12, GOLD], [17, ORANGE], [26, [200, 40, 40]], [39, GOLD],
           [47, [120, 90, 70]], [61, ORANGE], [74, GOLD]]

MUSIC = [{"p": 1, "mood": "calm"}, {"p": 3, "mood": "tense"}, {"p": 5, "mood": "calm"}, {"p": 12, "mood": "build"},
         {"p": 19, "mood": "build"}, {"p": 23, "mood": "tense"}, {"p": 26, "mood": "build"}, {"p": 33, "mood": "peak"},
         {"p": 39, "mood": "build"}, {"p": 44, "mood": "peak"}, {"p": 47, "mood": "dark"}, {"p": 56, "mood": "tense"},
         {"p": 61, "mood": "build"}, {"p": 66, "mood": "peak"}, {"p": 68, "mood": "tense"}, {"p": 74, "mood": "calm"}]

SHORTS = [
    {"key": "swoosh", "title": "The $35 logo", "from": 19, "to": 24, "cover": "real:nikestore:7",
     "hook_line": "A *$35* logo",
     "hook": "The Nike swoosh is one of the most famous logos on Earth. It was drawn by a student. And it cost "
             "thirty five dollars."},
    {"key": "jordan", "title": "Jordan didn't\\Nwant Nike", "from": 28, "to": 37, "cover": "real:jordan2:0",
     "hook_line": "He *didn't* want Nike",
     "hook": "In nineteen eighty four, Michael Jordan did not want to sign with Nike. He loved Adidas. That deal "
             "became the most famous in sports."},
    {"key": "justdoit", "title": "Just Do It's\\Ndark origin", "from": 39, "to": 45, "cover": "real:goldengate:1",
     "hook_line": "A *dark* origin",
     "hook": "Just do it. Three of the most famous words in advertising. And they came from the last words of a "
             "convicted murderer."},
    {"key": "waffle", "title": "The waffle iron\\Nthat built Nike", "from": 12, "to": 16,
     "cover": "real:waffleiron:1", "hook_line": "A *waffle* iron",
     "hook": "One of Nike's first big hits was born at breakfast. Its co-founder ruined his wife's waffle iron. "
             "And changed running shoes forever."},
    {"key": "sweatshop", "title": "Nike's boss said it:\\N'slave wages'", "from": 51, "to": 59, "cover": "real:knight:0",
     "hook_line": "*Slave* wages",
     "hook": "In nineteen ninety eight, Nike's founder stood in front of reporters and said his own brand had become "
             "synonymous with slave wages."},
]


def norm(w):
    return re.sub(r"[^a-z0-9$%]", "", w.lower())


def check(scenes, script):
    paras = [p.strip() for p in script.split("\n\n") if p.strip() and not p.startswith("#")]
    errs = []
    for sc in scenes:
        toks = [norm(w) for w in re.sub(r"\{[^}]*\}", "", paras[sc["p"] - 1]).split() if norm(w)]
        for s in sc["shots"]:
            phrases = ([s["at"]] if s.get("at") else []) + [v for v in (s.get("cues") or {}).values()
                                                            if isinstance(v, str)]
            for ph in phrases:
                t = [norm(x) for x in ph.split() if norm(x)]
                if not any(toks[i:i + len(t)] == t for i in range(len(toks))):
                    errs.append(f"p{sc['p']}: '{ph}'")
    return errs, len(paras)



if __name__ == "__main__":
    for k in P:
        P[k] = [{kk: vv for kk, vv in s.items() if not (kk == "at" and vv is None)} for s in P[k]]
    scenes = [{"p": k, "shots": P[k]} for k in sorted(P)]
    data = {"engine": "motion", "ready": True, "crf": 22, "music": MUSIC, "palette": PALETTE, "shorts": SHORTS,
            "outro": 16, "channel": "Hidden Empires",
            "parallax": True,
            "theme": {"accent": ORANGE, "gold": GOLD, "bg": [10, 8, 6],
                      "glows": [[95, 45, 10], [80, 66, 12], [40, 24, 10]]},
            "title": "Nike Doesn't Make Shoes",
            "titles": ["Nike Doesn't Make Shoes",
                       "The Hidden Story of Nike: An Empire Without Factories",
                       "The $35 Logo That Built a $46 Billion Empire"],
            "description": ("Nike sells more than $46 billion a year. Yet nearly every pair with a swoosh comes out of a "
                            "factory Nike does not own.\n\n"
                            "The hidden story of Nike: Phil Knight selling Onitsuka Tiger shoes from the trunk of his "
                            "car, Bill Bowerman's waffle iron, the $35 swoosh, Michael Jordan and the Air Jordan, "
                            "'Just Do It', the sweatshop scandal of the 1990s, and how Nike works today.\n\n"
                            "Figures: Nike annual reports (10-K fiscal 2025 and 2026) and Nike results. Jordan's "
                            "earnings are a Forbes estimate; Knight's swoosh quote is as reported."),
            "tags": ["Nike", "Phil Knight", "Bill Bowerman", "Michael Jordan", "Air Jordan", "Just Do It", "swoosh",
                     "Shoe Dog", "sweatshops", "business documentary", "brand history"],
            "thumbnails": [],
            "scenes": scenes}
    script = (HERE.parent.parent / "scripts" / "nike.txt").read_text(encoding="utf-8")
    script = "\n".join(l for l in script.splitlines() if not l.startswith("#"))
    errs, n = check(scenes, script)
    print(f"{len(scenes)} paragraphes decoupes sur {n}, {sum(len(s['shots']) for s in scenes)} plans")
    for e in errs:
        print("  repere introuvable :", e)
    (HERE / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
