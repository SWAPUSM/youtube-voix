"""Decoupage de la video Temu. Lance : python videos/temu/build_scenes.py"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
ORANGE = [255, 112, 24]
GOLD = [255, 196, 70]
RED = [215, 45, 55]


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


YEARS = [1980, 2004, 2015, 2018, 2022, 2023, 2024, 2025, 2026]

P = {}
# ------------------------------------------------------------------ accroche
P[1] = [real("superbowl:0", label="Super Bowl LVII · Feb. 2023", big="100,000,000+ viewers",
             cues={"big": "hundred million"}, move="push"),
        clip("stadium:5", 1, at="And in the", big="An ad for an unknown app", cues={"big": "never heard of"})]
P[2] = [words(["The app was", "*5 months old.*"], cues=["app was", "five months old"], size=150)]
P[3] = [hero(7, "seven million", at="And it had", pick="superbowl:1", prefix="$", suffix="M",
             kicker="30 seconds of airtime", sub="Super Bowl LVII · estimate"),
        words(["Then it paid", "*again.*"], at="Then it paid", cues=["Then it paid", "second spot"], size=150)]
P[4] = [words(["Shop like", "*a billionaire.*"], cues=["Shop like", "billionaire"], size=150, style="stamp")]
P[5] = [{"phone": True, "speed": 1300, "bubbles": ["#1 app", "2023"], "cues": {"u0": "most downloaded", "u1": "iPhone"}},
        {"cols": [{"big": "$2", "sub": "phone case"}, {"big": "$6", "sub": "dress"},
                  {"big": "$20", "sub": "drone", "highlight": True}], "at": "People were buying",
         "cues": {"c0": "phone cases", "c1": "dresses", "c2": "drones"}}]
P[6] = [clip("phone_shop:0", 3, big="The strange part", cues={"big": "strange part"}),
        hero(30, "thirty dollars", at="on a typical", prefix="-$", neg=True, kicker="Loss per order",
             sub="Estimate (Wired, 2023)")]
P[7] = [clip("stock:2", 2, big="Who was paying?", cues={"big": "who was paying"}),
        clip("city_china:2", 2, at="Who's the quiet", big="The richest man in China", cues={"big": "richest person"}),
        clip("cargo:1", 1, at="And how did", big="One tiny customs rule", cues={"big": "customs rule"})]
P[8] = [chapter("Temu", "The hidden story of", pick="boston:0")]
# ------------------------------------------------------------------ chapitre 1
P[9] = [chapter("The quiet man", "Chapter 1", pick="hangzhou:2"),
        real("shanghai:3", at="a man who", label="China", move="push")]
P[10] = [profile("hangzhou:3", "Colin Huang", ["Born 1 Jan. 1980 · Hangzhou", "Computer science · Zhejiang Univ.",
                                               "*Master's · Univ. of Wisconsin*"],
                 kicker="The founder of Pinduoduo and Temu",
                 cues=["nineteen eighty", "computer science", "Wisconsin"]),
         real("madison:1", at="then went to", label="University of Wisconsin · Madison", move="push")]
P[11] = [tl(YEARS, 1980, 2004, "Google", cues={"move": "two thousand four"}),
         real("google:5", at="he joined Google", label="Google · Mountain View"),
         real("google:2", at="A couple of", label="Google", big="Then: Google China", cues={"big": "Google's office in China"}, style="lower")]
P[12] = [clip("computer:1", 2, big="His own companies", cues={"big": "his own companies"}),
         clip("computer:4", 2, at="He made money.", label="Online shops · gaming"),
         clip("countdown:0", 2, at="And then,", big="A year at home. Thinking.", cues={"big": "Thinking"})]
P[13] = [words(["A very old idea:", "*buying together.*"], cues=["very old idea", "Buying together"], size=140)]
P[14] = [tl(YEARS, 2004, 2015, "Pinduoduo", cues={"move": "twenty fifteen"}),
         words(["Together.", "More savings.", "*More fun.*"], at="Roughly, it", cues=["together,", "more savings", "more fun"],
               size=130)]
P[15] = [clip("fruit:0", 1, big="1 buyer = 1 price", cues={"big": "you pay one price"}),
         hf("group_buy", {}, at="But if you", cues={"b0": "But if you", "b1": "the price drops", "b2": "again and again"},
            sfx=[["pop", "b0", 0.8], ["pop", "b1", 1.0], ["pop", "b2", 1.0]])]
P[16] = [real("fruitmarket:1", label="Fruit & farm products", move="left"),
         clip("fruit:4", 1, at="Cheap stuff,", big="Smaller cities", cues={"big": "smaller Chinese cities"})]
P[17] = [words(["*It exploded.*"], cues=["exploded"], size=190, style="stamp")]
P[18] = [real("nasdaq:1", label="Nasdaq · New York · 2018", move="push"),
         hero(32, "thirty two billion", at="Valued at", pick="nasdaq:1", prefix="$", suffix="B+",
              kicker="Valuation at IPO · 2018", sub="Nasdaq · New York"),
         real("shanghai:7", at="In twenty twenty", big="Steps down · 2021", cues={"big": "stepped down"},
              style="lower")]
# ------------------------------------------------------------------ chapitre 2
P[19] = [chapter("Team up, price down", "Chapter 2", pick="boston:5"),
         {"map": {"from": [-170, -58, 190, 78], "to": [-130, 15, -60, 55], "highlight": ["United States of America"],
                  "move_time": 1.2}, "at": "It was looking", "label": "Next target: America"}]
P[20] = [tl(YEARS, 2015, 2022, "Temu", cues={"move": "September twenty twenty two"}),
         real("boston:5", at="Its headquarters", label="Boston · Massachusetts", move="push"),
         title("TEMU", kicker="September 2022", at="Its name was", size=240, glow=True)]
P[21] = [words(["Team up,", "*price down.*"], cues=["Team up", "price down"], size=160, style="stamp")]
P[22] = [{"phone": True, "speed": 600, "at": "Now, from"},
         clip("warehouse:2", 1, at="But behind", big="Behind the screen", cues={"big": "behind the screen"})]
P[23] = [{"org": {"title": "The usual marketplace", "top": "Seller", "top_sub": "DOES EVERYTHING",
                  "kids": [{"label": "Price"}, {"label": "Shipping"}, {"label": "Customers"}]},
          "cues": {"top": "Most marketplaces", "k0": "Set their prices", "k1": "ship their products", "k2": "handle the customers"}},
         real("factory:0", at="Temu flipped that.", label="Factory → Temu warehouse", move="push"),
         hf("model_flow", {"title": "Temu's model"}, at="And from there,",
            cues={"top": "Temu does the rest", "k0": "the price you see", "k1": "shipping", "k2": "the ads",
                  "k3": "customer service"},
            sfx=[["pop", "k0", 0.9], ["pop", "k1", 0.8], ["pop", "k2", 0.8], ["pop", "k3", 0.8]])]
P[24] = [{"bars": [{"label": "Factory A", "value": 5, "text": "$5"},
                   {"label": "Factory B", "value": 3.5, "text": "$3.50", "highlight": True}],
          "title": "Who gets the order?", "note": "Illustration",
          "cues": {"b0": "another factory", "b1": "the cheaper one"}}]
P[25] = [clip("warehouse:0", 2, big="Huge orders. Huge pressure.", cues={"big": "huge pressure"}),
         real("guangzhou:4", at="In twenty twenty", label="Guangzhou · 2024", big="Suppliers protest",
              cues={"big": "to protest"}, style="lower"),
         {"cols": [{"big": "279", "sub": "fines"}, {"big": "≈$16M", "sub": "in total", "highlight": True}],
          "title": "One supplier", "note": "As reported", "at": "One supplier said",
          "cues": {"c1": "sixteen million"}}]
P[26] = [clip("cargo:4", 2, big="One more piece", cues={"big": "one more piece"})]
P[27] = [words(["De minimis:", "*too small to matter.*"], cues=["de minimis", "too small to matter"], size=130)]
P[28] = [screen("wiki_deminimis", mark="Under this rule,"),
         hf("parcel_flood", {"kicker": "U.S. de minimis rule", "cap": "import tax per package"}, at="Under this rule,",
            cues={"panel": "eight hundred dollars"}, sfx=[["impact", "panel", 0.7]]),
         real("parcels:2", at="Temu's parcels", label="Sorting small parcels", move="push"),
         clip("parcel_door:3", 1, at="They often", big="China → your door", cues={"big": "to your door"})]
P[29] = [real("parcels:5", big="Millions of little packages", cues={"big": "millions of little packages"}),
         words(["Taxes:", "*almost zero.*"], at="And almost", cues=["And almost", "no taxes"], size=150)]
P[30] = [words(["Remember", "*that rule.*"], cues=["Remember", "that rule"], size=160, style="stamp")]
# ------------------------------------------------------------------ chapitre 3
P[31] = [chapter("Shop like a billionaire", "Chapter 3", pick="superbowl:0"),
         real("superbowl:1", at="Temu wasn't", label="Super Bowl LVII · Glendale, Arizona", move="push"),
         {"cols": [{"big": "×2", "sub": "ads in one game"}, {"big": "$10M", "sub": "gifts & coupons", "highlight": True}],
          "at": "It ran the", "cues": {"c0": "ran the ad twice", "c1": "ten million"}}]
P[32] = [real("superbowl24:0", label="Super Bowl LVIII · Las Vegas · 2024", move="left"),
         {"cols": [{"big": "5", "sub": "ads"}, {"big": "≈$7M", "sub": "per 30 seconds", "highlight": True}],
          "at": "Five ads", "cues": {"c0": "Five ads", "c1": "seven million"}},
         real("superbowl24:5", at="Some critics", big="'Among the worst ads'", cues={"big": "worst ads"},
              style="lower")]
P[33] = [words(["Did it", "*matter?*"], cues=["did that", "matter"], size=170)]
P[34] = [words(["*No.*"], cues=["Not really"], size=220, style="stamp"),
         {"phone": True, "speed": 1600, "bubbles": ["#1", "free app", "2023"], "at": "In twenty twenty",
          "cues": {"u0": "most downloaded", "u1": "free app", "u2": "App Store"}},
         clip("phone_shop:3", 2, at="Hundreds of", big="Hundreds of millions of downloads",
              cues={"big": "Hundreds of millions"})]
# ------------------------------------------------------------------ chapitre 4
P[35] = [chapter("Losing money on purpose", "Chapter 4", pick="parcels:5"),
         words(["A dress for", "*$6?*"], at="How do you", cues=["How do you", "six dollars"], size=150)]
P[36] = [words(["At first:", "*you don't.*"], cues=["at first", "you don't"], size=160)]
P[37] = [hero(30, "thirty dollars", pick="parcels:6", prefix="-$", neg=True, kicker="Average loss per order",
              sub="Wired estimate · 2023", source="Wired, 2023 (estimate)"),
         {"cols": [{"big": "Free", "sub": "shipping from Guangzhou"}, {"big": "-%", "sub": "discounts"},
                  {"big": "Ads", "sub": "everywhere", "highlight": True}],
          "at": "That's free", "cues": {"c0": "free shipping", "c1": "the discounts", "c2": "the ads"}},
         clip("warehouse:1", 4, at="Add it all", big="Hundreds of millions a year", cues={"big": "hundreds of millions"})]
P[38] = [words(["Temu's own results:", "*not published.*"], cues=["doubted", "own results"], size=120),
         clip("money_burn:3", 6, at="But almost", big="On purpose.", cues={"big": "On purpose"}),
         words(["Not your first order.", "*Every order after.*"], at="Because the real", cues=["first order", "after that"],
               size=130)]
P[39] = [clip("phone_shop:1", 1, big="Open the app", cues={"big": "open the app"}),
         clip("phone_shop:4", 1, at="Then get you", big="Again. And again.", cues={"big": "Again"}),
         words(["A", "*habit.*"], at="Until shopping", cues=["Until shopping", "habit"], size=200)]
P[40] = [words(["The app", "*played games.*"], cues=["the app played", "games"], size=150)]
P[41] = [hf("game_phone", {"pops": ["Spin the wheel!", "Grow a puppy", "Invite friends", "Almost sold out!"]},
            cues={"w0": "Spin a wheel", "w1": "virtual puppy", "w2": "Invite your friends", "w3": "almost sold out"},
            sfx=[["pop", "w0", 0.9], ["pop", "w1", 0.9], ["pop", "w2", 0.9], ["pop", "w3", 1.0]])]
P[42] = [clip("europe:0", 2, big="Europe saw it differently", cues={"big": "saw it differently"}),
         words(["Forced", "*gamification.*"], at="Later that", cues=["Later that year", "forced gamification"],
               size=140),
         real("berlaymont:3", at="Temu agreed", big="The mandatory wheel: removed (EU)", cues={"big": "mandatory wheel"},
              style="lower")]
# ------------------------------------------------------------------ chapitre 5
P[43] = [chapter("Bigger than Alibaba", "Chapter 5", pick="alibaba:0")]
P[44] = [tl(YEARS, 2022, 2023, "30 Nov. 2023", cues={"move": "thirtieth of November"}),
         hf("race", {"kicker": "Market value", "title": "30 Nov. 2023 · New York",
                     "items": [{"name": "PDD (Temu)", "value": 196, "hl": True}, {"name": "Alibaba", "value": 190}],
                     "flash": "PDD passes Alibaba", "source": "Bloomberg"}, at="The company behind",
            cues={"b0": "now called", "b1": "PDD Holdings", "flash": "than Alibaba"},
            sfx=[["impact", "flash", 0.8]])]
P[45] = [real("alibaba:0", label="Alibaba"),
         screen("fortune_alibaba", at="And now,", mark="this younger company"),
         real("jackma:5", at="Inside Alibaba,", label="Jack Ma", big="'Change course'", cues={"big": "change course"},
              style="side")]
P[46] = [screen("fortune_richest", mark="Bloomberg named"),
         hero(48.6, "forty eight billion", at="About forty", pick="hangzhou:6", prefix="$", suffix="B", dec=1,
              kicker="Colin Huang · Aug. 2024", sub="Richest person in China (Bloomberg)")]
P[47] = [real("hangzhou:2", big="At the top", cues={"big": "at the top"}),
         real("dublin:2", at="And PDD", label="Dublin · Ireland", big="New headquarters", cues={"big": "Dublin"},
              style="lower")]
# ------------------------------------------------------------------ chapitre 6
P[48] = [chapter("The questions", "Chapter 6", pick="capitol:6")]
P[49] = [real("capitol:6", label="U.S. House of Representatives · June 2023", move="push"),
         screen("house_report", at="It said", mark="extremely high risk"),
         real("xinjiang:6", at="The report said", label="Xinjiang region", big="No ban. No audits.",
              cues={"big": "didn't run audits"}, style="lower")]
P[50] = [clip("computer:0", 4, big="The app itself", cues={"big": "the app itself"}),
         words(["Pinduoduo (China):", "*pulled by Google*"], at="Google pulled", cues=["Google pulled", "malware"],
               size=120),
         words(["Not Temu.", "*Same parent company.*"], at="That was", cues=["not Temu", "same parent company"],
               size=120)]
P[51] = [real("littlerock:5", label="Arkansas State Capitol · Little Rock", move="push"),
         screen("ark_ag", at="The lawsuit", mark="functionally malware and spyware")]
P[52] = [words(["Temu", "*denies it all.*"], cues=["Temu denied", "all of it"], size=150),
         screen("malwarebytes", at="Those claims", mark="Temu fought them")]
# ------------------------------------------------------------------ chapitre 7
P[53] = [chapter("The rule", "Chapter 7", pick="customs:0"),
         words(["Remember?", "*De minimis.*"], at="Remember?", cues=["Remember?", "De minimis"], size=150)]
P[54] = [tl(YEARS, 2024, 2025, "2 May 2025", cues={"move": "twenty twenty five"}),
         real("customs:0", at="From the second", label="U.S. Customs · 2 May 2025", big="Taxed", cues={"big": "suddenly taxed"}),
         hero(90, "ninety percent", at="Up to", pick="container:7", suffix="%", prefix="up to ",
              kicker="Tax on small parcels from China", sub="From 2 May 2025")]
P[55] = [words(["*Almost immediate.*"], cues=["almost immediate"], size=170, style="stamp")]
P[56] = [hf("crash", {"kicker": "Daily active users · U.S.", "title": "Temu", "pct": "-52%",
                      "source": "Sensor Tower via CNBC",
                      "points": [{"label": "March 2025", "value": 100, "text": "100"},
                                 {"label": "May 2025", "value": 48, "text": "48"}]},
            cues={"p0": "Sensor Tower", "p1": "fell by"}, sfx=[["impact", "p1", 1.1]]),
         screen("nbc_dau", at="compared with", mark="fifty two")]
P[57] = [words(["More than half.", "*In a few weeks.*"], cues=["More than half", "few weeks"], size=150)]
P[58] = [clip("stock:3", 1, big="Ads cut", cues={"big": "cut its ads"}),
         {"phone": True, "speed": 500, "bubbles": ["Prices ↑"], "at": "Prices on", "cues": {"u0": "went up"}},
         clip("warehouse:5", 1, at="It started", label="Goods in U.S. warehouses"),
         {"map": {"from": [-130, 15, -60, 55], "to": [-12, 35, 32, 62], "highlight": [
             "France", "Germany", "Italy", "Spain", "Poland", "Netherlands", "Belgium", "Ireland"], "move_time": 1.4},
          "at": "And it turned", "label": "New focus: Europe"}]
P[59] = [clip("europe:1", 2, big="Europe was waiting", cues={"big": "Europe was waiting"})]
P[60] = [real("berlaymont:1", label="European Commission · Brussels", move="push"),
         hf("fine_stamp", {"title": "Digital Services Act — decision on Temu", "date": "28 May 2026",
                           "stamp": "€200M", "stamp_sub": "FINE"}, at="the European Commission",
            cues={"stamp": "two hundred million"}, sfx=[["impact", "stamp", 1.2]]),
         screen("ec_fine", at="Investigators said", mark="illegal products"),
         {"cols": [{"big": "Dangerous", "sub": "baby toys"}, {"big": "Faulty", "sub": "chargers", "highlight": True}],
          "title": "Mystery shoppers found", "at": "Mystery shoppers", "cues": {"c0": "baby toys", "c1": "chargers"}}]
P[61] = [screen("irish_times", mark="second fine"),
         words(["Temu:", "*'We disagree.'*"], at="Temu said", cues=["Temu said", "disagreed"], size=150)]
# ------------------------------------------------------------------ aujourd'hui
P[62] = [chapter("Today", "Chapter 8", pick="guangzhou:6"),
         real("guangzhou:0", at="leave the", label="Guangzhou", move="push")]
P[63] = [hero(431.8, "four hundred and thirty billion", pick="shanghai:2", prefix="¥", suffix="B", dec=1,
              kicker="PDD Holdings revenue · 2025", sub="≈ $62B · profit down", source="PDD Holdings, 2025 results")]
P[64] = [{"cols": [{"big": "≈0%", "sub": "revenue growth · Q3 2026"}, {"big": "-12%", "sub": "the part linked to Temu",
                                                                       "highlight": True},
                   {"big": "↓", "sub": "marketing spend"}],
          "cues": {"c1": "twelve percent", "c2": "spending less"},
          "source": "PDD Holdings, Q3 2026 results"}]
P[65] = [clip("phone_shop:5", 2, big="Some users came back", cues={"big": "come back"}),
         words(["The old Temu:", "*gone.*"], at="But the old", cues=["the old Temu", "is gone"], size=160)]
P[66] = [words(["What was Temu,", "*really?*"], cues=["what was Temu", "really"], size=150)]
P[67] = [clip("cheap:0", 1, big="A shop?", cues={"big": "A shop"}),
         clip("cargo:5", 2, at="But also", big="A giant experiment", cues={"big": "giant experiment"}),
         words(["Almost everything.", "*Almost no price.*"], at="What happens", cues=["What happens", "no price"], size=130),
         clip("money_burn:3", 4, at="as long as", big="Until it's a habit", cues={"big": "become a habit"})]
P[68] = [real("superbowl:0", label="A 5-month-old app on the biggest stage", move="push"),
         real("shanghai:1", at="A quiet engineer", label="The richest man in China"),
         words(["Bigger than", "*Alibaba.*"], at="A young company", cues=["young company", "passed Alibaba"], size=160)]
P[69] = [real("container:5", big="One rule changed", cues={"big": "one small customs rule"}),
         words(["U.S. users:", "*half gone.*"], at="And half", cues=["half", "were gone"], size=150)]
P[70] = [words(["Shop like", "*a billionaire.*"], cues=["Shop like", "billionaire"], size=150),
         words(["Who paid?", "*The billionaires.*"], at="And for", cues=["for a few years", "the ones paying"],
               size=140)]
P[71] = [real("boston:0", big="Which empire next?", cues={"big": "comments"}),
         clip("city_china:0", 2, at="And if you", big="Subscribe", cues={"big": "subscribe"})]


PALETTE = [[1, ORANGE], [9, [70, 90, 120]], [19, ORANGE], [26, [40, 110, 150]], [31, GOLD], [35, [150, 40, 50]],
           [43, GOLD], [48, [150, 40, 50]], [53, [40, 110, 150]], [62, ORANGE]]

MUSIC = [{"p": 1, "mood": "calm"}, {"p": 5, "mood": "tense"}, {"p": 9, "mood": "calm"}, {"p": 17, "mood": "build"},
         {"p": 19, "mood": "build"}, {"p": 26, "mood": "tense"}, {"p": 31, "mood": "peak"}, {"p": 35, "mood": "tense"},
         {"p": 43, "mood": "peak"}, {"p": 48, "mood": "dark"}, {"p": 53, "mood": "tense"}, {"p": 56, "mood": "dark"},
         {"p": 62, "mood": "calm"}, {"p": 66, "mood": "build"}]

SHORTS = [
    {"key": "superbowl", "title": "A 5-month-old app\\Nat the Super Bowl", "from": 31, "to": 38,
     "start_at": "Temu wasn't just", "cover": "real:superbowl:0", "hook_line": "*$14M* in one night",
     "hook": "In twenty twenty three, a five month old app spent about fourteen million dollars on Super Bowl ads. "
             "In one night."},
    {"key": "huang", "title": "The quiet man\\Nbehind Temu", "from": 10, "to": 18, "cover": "real:hangzhou:2",
     "hook_line": "China's *richest* man",
     "hook": "He left Google, spent a year at home thinking, and came back with an idea that would make him "
             "the richest man in China."},
    {"key": "rule", "title": "The rule that\\Nbroke Temu", "from": 54, "to": 61, "cover": "real:customs:0",
     "hook_line": "The *$800* rule",
     "hook": "For years, any package under eight hundred dollars could enter America almost tax free. "
             "Temu built an empire on that rule. Then it disappeared."},
    {"key": "games", "title": "Why Temu\\Nfeels like a game", "from": 39, "to": 47, "cover": "clips:phone_shop:4",
     "hook_line": "Not an *accident*",
     "hook": "Ever noticed how Temu feels like a casino? That's not an accident."},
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
            "theme": {"accent": ORANGE, "gold": GOLD, "bg": [14, 9, 6],
                      "glows": [[80, 36, 8], [70, 54, 18], [40, 20, 10]]},
            "title": "Temu: The App That Lost Money on Purpose",
            "titles": ["Temu: The App That Lost Money on Purpose",
                       "Shop Like a Billionaire: The Hidden Story of Temu",
                       "How One Tiny Rule Broke Temu"],
            "description": ("In February 2023, a five-month-old app paid around $7 million for 30 seconds at the "
                            "Super Bowl. Its slogan: Shop like a billionaire. Within a year it was the most "
                            "downloaded free iPhone app in America, and by one estimate it was losing about $30 on "
                            "a typical order.\n\n"
                            "The hidden story of Temu: Colin Huang, the former Google engineer who built Pinduoduo, "
                            "'Team up, price down', the fully managed model, the de minimis rule, Super Bowl ads, "
                            "gamification, PDD passing Alibaba, forced-labor and spyware allegations (denied by "
                            "Temu), the end of de minimis in May 2025, the EU's €200 million fine, and where the "
                            "empire stands today.\n\n"
                            "Loss-per-order figures are estimates (Wired, 2023): PDD does not publish Temu's own "
                            "results. Allegations described in the video were contested by Temu."),
            "tags": ["Temu", "PDD Holdings", "Pinduoduo", "Colin Huang", "de minimis", "Super Bowl ad",
                     "Shop like a billionaire", "Alibaba", "e-commerce", "business documentary", "China",
                     "Digital Services Act"],
            "thumbnails": [
                {"style": "photo", "pick": "real:superbowl:0", "dark": 0.5, "lines": [
                    {"text": "TEMU", "x": 60, "y": 40, "size": 190, "color": ORANGE},
                    {"text": "LOST MONEY", "x": 60, "y": 260, "size": 140},
                    {"text": "*ON PURPOSE*", "x": 60, "y": 420, "size": 180}]}],
            "scenes": scenes}
    script = (HERE.parent.parent / "scripts" / "temu.txt").read_text(encoding="utf-8")
    script = "\n".join(l for l in script.splitlines() if not l.startswith("#"))
    errs, n = check(scenes, script)
    print(f"{len(scenes)} paragraphes decoupes sur {n}, {sum(len(s['shots']) for s in scenes)} plans")
    for e in errs:
        print("  repere introuvable :", e)
    (HERE / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
