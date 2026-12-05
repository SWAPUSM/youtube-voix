"""Decoupage de la video McDonald's. Lance : python videos/mcdonalds/build_scenes.py"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
RED = [218, 30, 40]
GOLD = [255, 199, 44]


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



YEARS = [1940, 1948, 1954, 1955, 1956, 1961, 1990, 2025]

P = {}
# ------------------------------------------------------------------ accroche
P[1] = [clip("city_night:0", 1, big="Tens of millions. Every day.", cues={"big": "tens of millions"}),
        hero(45000, "forty five thousand", at="More than forty", pick="arches:0", suffix="+",
             kicker="McDonald's restaurants", sub="End of 2025"),
        clip("grill:0", 1, at="A burger sold", big="A burger every second", cues={"big": "fraction of a second"})]
P[2] = [real("restaurant:6", label="McDonald's", move="push"),
        words(["Burgers are", "*not what they sell.*"], at="Burgers are not", cues=["Burgers are not", "what they sell"],
              size=140)]
P[3] = [real("chicago:0", label="Chicago · McDonald's home city", move="left"),
        quote("We are not technically in the food business. We are in the real estate business.",
              "Harry Sonneborn · first president of McDonald's (reported)", at="We are not", cue="We are not")]
P[4] = [clip("burger:0", 1, big="Then what is it selling?", cues={"big": "what is it selling"}),
        real("sanbernardino:0", at="Why did the", big="The brothers who invented it", cues={"big": "two brothers"},
             style="lower"),
        clip("office:4", 1, at="And how did", big="A 52-year-old salesman", cues={"big": "milkshake machine salesman"})]
P[5] = [chapter("McDonald's", "The hidden story of", pick="arches:1")]
# ------------------------------------------------------------------ chapitre 1
P[6] = [chapter("Two brothers", "Chapter 1", pick="route66:0")]
P[7] = [real("route66:2", label="The road west · California", move="left"),
        words(["Movies:", "*didn't work.*"], at="It didn't work.", cues=["didn't work", "tried food"], size=150)]
P[8] = [tl(YEARS, 1940, 1940, "San Bernardino", cues={"move": "fifteenth of May"}),
        real("sanbernardino:1", at="they opened", label="San Bernardino, California · 1940", move="push"),
        real("arches:4", at="Barbecue,", big="Waitresses on roller skates", cues={"big": "roller skates"})]
P[9] = [real("cadillac:7", label="A new Cadillac every year", move="push")]
P[10] = [clip("grill:1", 1, big="Something strange", cues={"big": "something strange"}),
         hero(80, "eighty percent", at="About eighty", pick="restaurant:3", suffix="%", kicker="Of sales",
              sub="Hamburgers"),
         words(["Not barbecue.", "*Just burgers.*"], at="Not barbecue.", cues=["Not barbecue", "Just burgers"],
               size=150)]
P[11] = [words(["Cooks quit.", "Waitresses left.", "*Dishes broke.*"], cues=["Cooks who quit", "Waitresses who left",
                                                                         "Dishes that broke"], size=130)]
P[12] = [tl(YEARS, 1940, 1948, "1948", cues={"move": "nineteen forty eight"}),
         words(["They", "*closed it.*"], at="While the money", cues=["While the money", "closed the restaurant"],
               size=170, style="stamp")]
P[13] = [words(["*3 months.*"], cues=["three months"], size=200)]
P[14] = [{"cols": [{"big": "Burger"}, {"big": "Fries"}, {"big": "Shake", "highlight": True}],
          "title": "A tiny menu", "cues": {"c0": "Hamburger.", "c1": "Fries.", "c2": "Shakes."}},
         words(["No plates.", "*No forks.*"], at="No plates,", cues=["No plates", "no forks"], size=150)]
P[15] = [real("fordline:0", label="Henry Ford's assembly line", move="push"),
         clip("fries:0", 1, at="One man on", big="Every movement planned", cues={"big": "Every movement planned"})]
P[16] = [real("speedee:0", label="Speedee · the first mascot", move="push"),
         hero(15, "fifteen cents", at="A hamburger for", pick="downey:0", suffix="¢", kicker="One hamburger",
              sub="Speedee Service System · 1948")]
P[17] = [words(["Sales", "*dropped.*"], cues=["sales dropped"], size=180),
         words(["A huge", "*mistake?*"], at="For a few weeks", cues=["For a few weeks", "huge mistake"], size=160)]
P[18] = [clip("queue:0", 1, big="Then the families came", cues={"big": "families came"}),
         real("downey:1", at="The lines got", label="An early McDonald's · Downey, California", move="push")]
P[19] = [hero(1, "million dollars", pick="downey:2", prefix="$", suffix="M", kicker="The brothers' goal",
              sub="Before turning 50"),
         clip("handshake:0", 1, at="They started selling", big="A few franchises", cues={"big": "selling franchises"})]
P[20] = [words(["They didn't want", "*an empire.*"], cues=["didn't want", "an empire"], size=150)]
P[21] = [words(["But someone", "*else did.*"], cues=["But someone", "else did"], size=170, style="stamp")]
# ------------------------------------------------------------------ chapitre 2
P[22] = [chapter("The salesman", "Chapter 2", pick="sanbernardino:0"),
         tl(YEARS, 1948, 1954, "1954", at="In nineteen fifty", cues={"move": "nineteen fifty four"})]
P[23] = [words(["Ray Kroc.", "*52 years old.*"], cues=["Ray Kroc", "fifty two"], size=150),
         clip("highway:3", 1, at="For years,", big="Selling across America", cues={"big": "driven across America"}),
         words(["The Multimixer:", "*5 shakes at once.*"], at="It could make", cues=["It could make", "five milkshakes"],
               size=130)]
P[24] = [{"cols": [{"big": "1–2", "sub": "most restaurants"}, {"big": "8", "sub": "San Bernardino", "highlight": True}],
          "title": "Multimixers ordered", "cues": {"c0": "Maybe two", "c1": "ordered eight"}}]
P[25] = [clip("grill:4", 1, big="The speed", cues={"big": "The speed"}),
         clip("grill:1", 2, at="The same perfect", big="Again and again", cues={"big": "again and again"})]
P[26] = [{"map": {"from": [-130, 15, -60, 55], "to": [-128, 22, -64, 52], "highlight": ["United States of America"],
                  "move_time": 1.2}, "label": "Hundreds of restaurants", "cues": {}},
         words(["*Everywhere.*"], at="All across", cues=["All across"], size=200)]
P[27] = [clip("handshake:1", 1, big="Let me sell your franchises", cues={"big": "Let me sell"})]
P[28] = [clip("contract:0", 1, big="A problem nobody saw", cues={"big": "problem nobody saw"})]
P[29] = [hf("model_flow", {"title": "The first deal", "labels": ["Restaurant", "Kroc", "Brothers"],
                           "icons": ["store", "person", "person"], "chips": ["1.9% of sales", "0.5% to the brothers"]},
            cues={"top": "small fee", "k0": "one point nine", "k1": "half percent"},
            sfx=[["pop", "k0", 0.9], ["pop", "k1", 0.9]])]
P[30] = [words(["Very little", "*money.*"], cues=["very little money"], size=160),
         {"cols": [{"big": "Menu", "sub": "no change"}, {"big": "Buildings", "sub": "no change"},
                   {"big": "Approval", "sub": "in writing", "highlight": True}],
          "at": "Kroc couldn't", "cues": {"c0": "change the menu", "c1": "change the buildings", "c2": "written approval"}}]
P[31] = [tl(YEARS, 1954, 1955, "Des Plaines", cues={"move": "April nineteen fifty five"}),
         real("desplaines:0", at="Kroc opened", label="McDonald's · Des Plaines, Illinois · 1955", move="push"),
         clip("construction:0", 1, at="Then another.", big="Then another. And another.", cues={"big": "And another"})]
P[32] = [words(["Growing fast.", "*Barely profitable.*"], cues=["growing fast", "barely making money"], size=140),
         clip("money:0", 1, at="After a few", big="In debt", cues={"big": "in debt"})]
P[33] = [clip("office:2", 1, big="An idea that changed everything", cues={"big": "changed everything"})]
# ------------------------------------------------------------------ chapitre 3
P[34] = [chapter("The real secret", "Chapter 3", pick="chicago:1"),
         words(["Harry Sonneborn.", "*Not a burger guy.*"], at="His name was", cues=["Harry Sonneborn", "burger guy"],
               size=130)]
P[35] = [words(["Forget the food.", "*Think about the land.*"], cues=["thinking about the food", "about the land"],
               size=140, style="stamp")]
P[36] = [clip("aerial_land:0", 1, big="Find the spot", cues={"big": "find the spot"}),
         hf("model_flow", {"title": "The Sonneborn model", "labels": ["Land", "McDonald's", "Franchisee"],
                           "icons": ["land", "key", "person"], "chips": ["Buy or lease", "Rent it out", "Big markup"]},
            at="It would buy", cues={"top": "It would buy", "k0": "lease it", "k1": "rent that land", "k2": "big markup"},
            sfx=[["pop", "k0", 0.8], ["pop", "k1", 0.9], ["pop", "k2", 1.0]])]
P[37] = [tl(YEARS, 1955, 1956, "1956", cues={"move": "nineteen fifty six"}),
         hf("fine_stamp", {"title": "Franchise Realty Corporation", "date": "1956", "stamp": "LAND",
                           "stamp_sub": "OWNED", "org": "McDonald's · company records", "noflag": True}, at="It was called", cues={"stamp": "Franchise Realty"},
            sfx=[["impact", "stamp", 1.0]])]
P[38] = [words(["He was", "*the landlord.*"], at="He was the", cues=["He was the", "landlord"], size=160),
         clip("contract:1", 1, at="He could take", big="He could take it back", cues={"big": "take the restaurant back"})]
P[39] = [words(["The burger paid", "*the rent.*"], cues=["not the product", "paid the rent"], size=150)]
P[40] = [screen("wm_realestate", mark="fifteen cent hamburgers"),
         clip("money:5", 1, at="they produced", big="Burgers → rent", cues={"big": "pay rent"})]
P[41] = [real("chicago:0", big="What business am I in?", cues={"big": "What business am I in"})]
P[42] = [words(["\"The hamburger", "*business.\"*"], cues=["They laughed", "hamburger business"], size=150)]
P[43] = [words(["\"My business is", "*real estate.\"*"], cues=["My business is", "real estate"], size=150,
               style="stamp")]
# ------------------------------------------------------------------ chapitre 4
P[44] = [chapter("The buyout", "Chapter 4", pick="desplaines:1"),
         words(["Money. A plan.", "*The land.*"], at="Now Kroc had", cues=["Now Kroc had", "had the land"], size=140)]
P[45] = [words(["*The brothers.*"], cues=["The brothers"], size=190, style="stamp")]
P[46] = [real("downey:2", label="The brothers still owned the name", move="push")]
P[47] = [tl(YEARS, 1956, 1961, "1961", cues={"move": "nineteen sixty one"}),
         clip("office:4", 8, at="How much", big="How much to get out?", cues={"big": "How much"})]
P[48] = [hero(2.7, "two point seven million", pick="sanbernardino:0", prefix="$", suffix="M", dec=1,
              kicker="The brothers' price · 1961", sub="Cash"),
         {"cols": [{"big": "$1M", "sub": "Dick"}, {"big": "$1M", "sub": "Mac"}, {"big": "$0.7M", "sub": "taxes",
                                                                          "highlight": True}],
          "at": "One million for", "cues": {"c0": "One million", "c2": "seven hundred thousand"}}]
P[49] = [real("chicago:6", label="Kroc's office · Chicago", move="push"),
         words(["Pay over time?", "*No. Cash.*"], at="He asked to", cues=["pay a little", "Cash, all"], size=140)]
P[50] = [clip("money:1", 1, big="Borrowed money", cues={"big": "borrowed the money"}),
         hero(14, "fourteen million", at="ended up", pick="chicago:5", prefix="$", suffix="M",
              kicker="What it really cost him", sub="By Kroc's own account (TIME, 1973)")]
P[51] = [words(["\"What are you going to do", "*with a name like Kroc?\"*"], at="What are you",
               cues=["What are you", "name like Kroc"], size=110)]
P[52] = [words(["It gets", "*darker.*"], cues=["story gets", "darker"], size=170)]
P[53] = [clip("handshake:3", 1, big="Just a handshake", cues={"big": "Just a handshake"}),
         hf("model_flow", {"title": "The handshake deal (according to the family)",
                           "labels": ["Sales", "Kroc", "Brothers"], "icons": ["money", "person", "person"],
                           "chips": ["0.5% forever"]}, at="The brothers would",
            cues={"top": "The brothers would", "k0": "Forever"}, sfx=[["pop", "k0", 0.9]])]
P[54] = [words(["The money", "*never came.*"], cues=["The money", "never came"], size=170, style="stamp")]
P[55] = [words(["Kroc's book:", "*not a word.*"], cues=["never mentioned it", "in his book"], size=140),
         words(["Never written down.", "*Never paid.*"], at="But the brothers'", cues=["brothers' nephew", "were cheated"],
               size=130)]
P[56] = [hero(15, "fifteen million", pick="downey:1", prefix="$", suffix="M/yr",
              kicker="0.5% royalty · late 1970s", sub="Historian's estimate (contested)"),
         words(["Today:", "*hundreds of millions.*"], at="Today, it", cues=["Today, it", "hundreds of millions"],
               size=130)]
P[57] = [words(["One last", "*insult.*"], cues=["one last", "insult"], size=170)]
P[58] = [real("sanbernardino:1", label="The original restaurant · San Bernardino", move="push"),
         words(["Take the sign", "*down.*"], at="So they had", cues=["take the sign down", "Their own name"], size=150)]
P[59] = [title("THE BIG M", kicker="The new name", size=220, glow=True)]
P[60] = [real("restaurant:3", big="A new McDonald's, down the street", cues={"big": "just down the street"}),
         words(["The Big M:", "*closed.*"], at="A few years", cues=["A few years", "closed for good"], size=150)]
P[61] = [words(["Fast food's birthplace", "*lost its name.*"], cues=["fast food was invented", "its own name"],
               size=120)]
P[62] = [real("sanbernardino:0", big="'No regrets'", cues={"big": "no regrets"}, style="lower"),
         words(["$1M each.", "*A quiet life.*"], at="They had their million", cues=["million each", "quiet life"],
               size=140)]
# ------------------------------------------------------------------ chapitre 5
P[63] = [chapter("The machine", "Chapter 5", pick="hamburgeru:0")]
P[64] = [real("hamburgeru:1", label="Hamburger University", move="push"),
         {"cols": [{"big": "Look"}, {"big": "Taste"}, {"big": "Run", "highlight": True}], "title": "Everywhere the same",
          "at": "He made every", "cues": {"c0": "look the same", "c1": "taste the same", "c2": "run the same"}}]
P[65] = [clip("construction:3", 1, big="New restaurant = new land", cues={"big": "new land"}),
         words(["More land.", "*More rent.*"], at="Every piece", cues=["Every piece", "more rent"], size=150)]
P[66] = [{"map": {"from": [-128, 22, -64, 52], "to": [-170, -58, 190, 78], "highlight": [], "move_time": 1.4},
          "label": "Around the world"}]
P[67] = [tl(YEARS, 1961, 1990, "31 Jan. 1990", cues={"move": "thirty first of January"}),
         words(["Nobody thought it", "*was possible.*"], at="something happened", cues=["something happened", "possible"],
               size=130)]
P[68] = [real("kremlin:0", label="Moscow · Soviet Union", move="push"),
         real("pushkin:0", at="And in the", label="Pushkin Square · Moscow", big="The biggest McDonald's on Earth",
              cues={"big": "biggest restaurant"}, style="lower")]
P[69] = [clip("snow_city:0", 1, big="Lining up at 4 a.m.", cues={"big": "four in the morning"}),
         screen("cbc_moscow", at="In the freezing", mark="freezing cold")]
P[70] = [hero(30000, "thirty thousand", pick="moscow:2", suffix="+", kicker="Customers on day one",
              sub="Moscow · 31 Jan. 1990"),
         words(["A Big Mac:", "*half a day's pay.*"], at="A Big Mac", cues=["A Big Mac", "half a day"], size=130)]
P[71] = [clip("burger:0", 3, big="Boxes kept. Washed. Reused.", cues={"big": "washed them"})]
P[72] = [real("moscow:0", label="Pushkin Square restaurant · Moscow", big="A taste of the West", cues={"big": "taste of the West"},
              style="lower")]
P[73] = [words(["The part", "*nobody knew.*"], cues=["the part", "nobody knew"], size=160)]
P[74] = [real("kremlin:2", label="Moscow", move="left"),
         words(["Even in Moscow:", "*a landlord.*"], at="Even in the", cues=["Even in the", "a landlord"], size=140)]
# ------------------------------------------------------------------ chapitre 6
P[75] = [chapter("The empire today", "Chapter 6", pick="chicago:7")]
P[76] = [real("chicago:4", label="Chicago · McDonald's home city", move="push"),
         hero(95, "ninety five percent", at="Around ninety", pick="restaurant:4", prefix="≈", suffix="%",
              kicker="Restaurants run by franchise owners", sub="End of 2025")]
P[77] = [hero(139, "one hundred and thirty nine billion", pick="timessquare:1", prefix="$", suffix="B",
              kicker="Spent in McDonald's restaurants · 2025", sub="Systemwide sales"),
         screen("results2025", at="in McDonald's restaurants", mark="around the world")]
P[78] = [hf("race", {"kicker": "2025", "title": "Where the money goes",
                     "items": [{"name": "Customers spent", "value": 139}, {"name": "McDonald's revenue", "value": 27,
                                                                          "hl": True}],
                     "flash": "Most stays with franchisees", "source": "McDonald's 2025 results"},
            cues={"b0": "only reported", "b1": "twenty seven billion", "flash": "stays with the franchise owners"},
            sfx=[["impact", "flash", 0.7]])]
P[79] = [words(["Fees.", "*Rent.*"], cues=["Fees.", "Lots of rent"], size=180, style="stamp"),
         hero(16.5, "sixteen and a half billion", at="Revenue from", pick="arches:2", prefix="$", suffix="B", dec=1,
              kicker="Revenue from franchised restaurants", sub="2025 · rent, royalties, fees")]
P[80] = [clip("money:3", 1, big="Look at this number", cues={"big": "look at this number"})]
P[81] = [hero(46, "Forty six percent", pick="nyse:0", suffix="%", kicker="Operating margin · 2025",
              sub="McDonald's 2025 results")]
P[82] = [clip("grill:0", 3, big="Cooking: hard", cues={"big": "cooking food is hard"}),
         words(["Collecting rent:", "*easy.*"], at="Collecting rent", cues=["Collecting rent", "is not"], size=150)]
P[83] = [clip("aerial_land:5", 1, big="More than half the land", cues={"big": "more than half of the land"}),
         clip("city_night:4", 1, at="Some of the", big="The best street corners", cues={"big": "street corners"})]
P[84] = [real("timessquare:3", label="Times Square · New York", move="push"),
         clip("highway:5", 1, at="Busy highways.", big="Only more expensive", cues={"big": "more expensive"})]
P[85] = [words(["Not", "*slowing down.*"], cues=["not slowing down"], size=170)]
P[86] = [tl(YEARS, 1990, 2025, "2025", cues={"move": "twenty twenty five"}),
         hero(50000, "fifty thousand", at="Its goal", pick="arches:3", kicker="Restaurants by end of 2027",
              sub="Company target")]
P[87] = [clip("money:2", 1, big="A price war", cues={"big": "price war"}),
         screen("fortune_value", at="it launched", mark="under three dollars")]
P[88] = [words(["Who takes", "*the hit?*"], cues=["who really", "takes the hit"], size=160),
         words(["The rent:", "*still due.*"], at="The rent,", cues=["The rent,", "still has to be paid"], size=150)]
# ------------------------------------------------------------------ fin
P[89] = [words(["The real", "*story.*"], cues=["the real", "story"], size=170)]
P[90] = [real("sanbernardino:1", label="Dick & Mac McDonald's first restaurant", move="push"),
         words(["They got", "*exactly that.*"], at="They got", cues=["They got", "exactly that"], size=150)]
P[91] = [real("desplaines:0", label="Ray Kroc's first McDonald's", move="left"),
         words(["Not the burger.", "Not the system.", "*Not the real estate idea.*"], at="He didn't invent",
               cues=["invent the burger", "invent the system", "real estate idea"], size=110)]
P[92] = [words(["The money was never", "*in the burger.*"], cues=["never in the burger", "in the burger"], size=130),
         words(["It was", "*under it.*"], at="It was under", cues=["It was under", "under it"], size=180, style="stamp")]
P[93] = [real("arches:0", label="The golden arches", move="push")]
P[94] = [words(["A", "*landlord.*"], cues=["looking at a", "landlord"], size=210, style="stamp")]
P[95] = [real("arches:1", big="Which empire next?", cues={"big": "comments"}),
         clip("city_night:1", 2, at="And if you", big="Subscribe", cues={"big": "subscribe"})]


PALETTE = [[1, RED], [6, [190, 120, 40]], [22, GOLD], [34, RED], [44, [150, 40, 50]], [63, GOLD], [67, [60, 90, 140]],
           [75, RED], [89, GOLD]]

MUSIC = [{"p": 1, "mood": "calm"}, {"p": 4, "mood": "tense"}, {"p": 6, "mood": "calm"}, {"p": 12, "mood": "build"},
         {"p": 22, "mood": "build"}, {"p": 28, "mood": "tense"}, {"p": 34, "mood": "peak"}, {"p": 44, "mood": "tense"},
         {"p": 52, "mood": "dark"}, {"p": 63, "mood": "build"}, {"p": 67, "mood": "peak"}, {"p": 75, "mood": "tense"},
         {"p": 80, "mood": "peak"}, {"p": 89, "mood": "calm"}]

SHORTS = [
    {"key": "realestate", "title": "McDonald's is\\Nsecretly a landlord", "from": 34, "to": 43,
     "start_at": "His name was", "cover": "real:arches:0", "hook_line": "Not a *burger* company",
     "hook": "McDonald's sells billions of burgers. But one of the men who built it said they weren't really in the "
             "food business. They were in the real estate business."},
    {"key": "buyout", "title": "The $2.7 million\\Nhandshake", "from": 46, "to": 56, "cover": "real:sanbernardino:0",
     "hook_line": "The *handshake* deal",
     "hook": "The McDonald brothers sold their name for two point seven million dollars. According to their family, "
             "they were also promised a cut of every sale. Forever. It never came."},
    {"key": "speedee", "title": "They closed McDonald's\\Nto save it", "from": 10, "to": 21, "cover": "real:downey:0",
     "hook_line": "They *closed* it",
     "hook": "In nineteen forty eight, the McDonald brothers had a busy, successful restaurant. So they closed it. "
             "That decision invented fast food."},
    {"key": "moscow", "title": "30,000 people\\Nfor one burger", "from": 67, "to": 74, "cover": "real:moscow:0",
     "hook_line": "*30,000* people",
     "hook": "In nineteen ninety, thirty thousand people stood in the freezing cold in Moscow. For one thing. "
             "A Big Mac."},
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
            "theme": {"accent": RED, "gold": GOLD, "bg": [12, 7, 7],
                      "glows": [[90, 20, 20], [80, 62, 12], [40, 14, 14]]},
            "title": "McDonald's Is Secretly a Landlord",
            "titles": ["McDonald's Is Secretly a Landlord",
                       "The Hidden Story of McDonald's: Not a Burger Company",
                       "The $2.7 Million Handshake That Built McDonald's"],
            "description": ("McDonald's serves tens of millions of people every day. But one of the men who built it "
                            "reportedly said they were not really in the food business. They were in the real estate "
                            "business.\n\n"
                            "The hidden story of McDonald's: Dick and Mac McDonald and the Speedee Service System "
                            "(1948), Ray Kroc the Multimixer salesman, Harry Sonneborn and Franchise Realty "
                            "Corporation, the $2.7 million buyout of 1961, the disputed handshake royalty, The Big M, "
                            "the 1990 opening in Moscow, and the numbers behind the empire today.\n\n"
                            "Figures: McDonald's 2025 results (published Feb. 2026). The handshake royalty is the "
                            "McDonald family's account and is disputed; Sonneborn's quote is as reported."),
            "tags": ["McDonald's", "Ray Kroc", "McDonald brothers", "Harry Sonneborn", "real estate", "franchise",
                     "The Founder", "Speedee Service System", "Big Mac", "business documentary", "fast food history"],
            "thumbnails": [],
            "scenes": scenes}
    script = (HERE.parent.parent / "scripts" / "mcdonalds.txt").read_text(encoding="utf-8")
    script = "\n".join(l for l in script.splitlines() if not l.startswith("#"))
    errs, n = check(scenes, script)
    print(f"{len(scenes)} paragraphes decoupes sur {n}, {sum(len(s['shots']) for s in scenes)} plans")
    for e in errs:
        print("  repere introuvable :", e)
    (HERE / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
