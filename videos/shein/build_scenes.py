"""Decoupage de la video Shein (version animee). Lance : python videos/shein/build_scenes.py"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent


def img(ref, at=None, **kw):
    s = {"img": True, "pick": "pool1:" + ref, **kw}
    if at:
        s["at"] = at
    return s


def words(lines, at=None, cues=None, **kw):
    s = {"words": lines, **kw}
    if at:
        s["at"] = at
    if cues:
        s["cues"] = {f"w{k}": c for k, c in enumerate(cues) if c}
    return s


def count(to, at=None, cue=None, **kw):
    c = {"to": to}
    for k in ("prefix", "suffix", "dec", "from", "time", "color"):
        if k in kw:
            c[k] = kw.pop(k)
    s = {"count": c, **kw}
    if at:
        s["at"] = at
    if cue:
        s["cues"] = {"count": cue}
    return s


def title(text, kicker=None, at=None, **kw):
    s = {"title": text, **kw}
    if kicker:
        s["kicker"] = kicker
    if at:
        s["at"] = at
    return s


def bg(ref):
    return "pool1:" + ref


RED = [232, 36, 66]
CHINA = ["China"]

P = {}
P[1] = [img("1.1:7", big="$5", cues={"big": "five dollars."}, move="push")]
P[2] = [count(100000000000, prefix="$", kicker="Valued at", cue="one hundred", bg=bg("4.0:6"), time=1.6),
        {"split": ["pool1:5.0:4", "pool1:5.1:6"], "labels": ["Zara", "H&M"], "at": "More than"}]
P[3] = [img("37.0:1", big="No famous designers", cues={"big": "No famous"}),
        img("3.1:0", at="No factories", big="No factories", cues={"big": "No factories"}),
        img("12.0:2", at="not a single", big="No stores", cues={"big": "not a single"})]
P[4] = [count(27, at="Then,", cue="lost almost", **{"from": 100}, prefix="$", suffix="B", color=RED,
              kicker="2022 to 2026", sub="Almost three quarters of its value, gone", time=1.8)]
P[5] = [title("SHEIN", size=280),
        img("10.2:2", at="wedding dress"),
        {"map": {"from": [-160, -50, 190, 75], "to": [72, 15, 140, 52], "highlight": CHINA,
                 "move_time": 1.4}, "at": "from China", "label": "China"},
        img("26.0:0", at="giants of"),
        img("45.2:2", at="the world")]
P[6] = [words(["Who is the man", "*behind Shein?*"], cues=["Most", "man behind"]),
        img("2.0:1", at="But chances"),
        img("12.1:7", at="worn his", move="push")]
P[7] = [title("The invisible founder", kicker="Chapter 1"),
        words(["Xu Yangtian", "*Chris Xu · Sky Xu*"], at="His name", cues=["Xu Yangtian.", "Chris"], size=140),
        {"phone": True, "at": "And for a", "speed": 700},
        words(["Very few photos.", "*Almost no interviews.*"], at="Very few", cues=["Very few", "Almost no"])]
P[8] = [img("37.0:5", big="Not a fashion designer", cues={"big": "not a fashion"}),
        img("9.0:0", at="He was a", big="Search engine expert", cues={"big": "search engine"}),
        img("20.0:3", at="His job")]
P[9] = [{"timeline": {"years": [2008, 2015, 2020, 2022, 2026], "from": 2008, "focus": 2008,
                      "caption": "October 2008", "time": 0.4}},
        img("10.0:1", at="financial crisis", label="2008 financial crisis"),
        {"map": {"from": [72, 15, 140, 52], "to": [108, 26, 128, 38], "highlight": CHINA,
                 "pins": [{"name": "Nanjing", "lon": 118.8, "lat": 32.06}]},
         "at": "he started", "cues": {"p0": "Nanjing"}},
        img("58.0:7", at="And one", big="Wedding dresses", cues={"big": "wedding dresses."})]
P[10] = [{"cols": [{"big": "$1,000s", "sub": "a wedding dress in the US"},
                   {"big": "A fraction", "sub": "made in China", "highlight": True}],
          "at": "A wedding", "cues": {"c0": "thousands", "c1": "a fraction"}},
         img("11.2:3", at="All Xu", big="Online", sub="his specialty", cues={"big": "his specialty."})]
P[11] = [words(["SheInside"], size=200),
         img("12.0:2", at="then moved", move="left"),
         {"timeline": {"years": [2008, 2015, 2020, 2022, 2026], "from": 2008, "focus": 2015,
                       "caption": "A shorter name", "time": 1.0}, "at": "In 2015"}]
P[12] = [title("SHEIN", kicker="2015", size=300)]
P[13] = [{"map": {"from": [108, 26, 128, 38], "to": [106, 18, 122, 28], "highlight": CHINA,
                  "pins": [{"name": "Guangzhou", "lon": 113.26, "lat": 23.13}]}, "cues": {"p0": "Guangzhou,"}},
         img("14.0:0", at="And that move", move="push")]
P[14] = [title("The secret", kicker="Chapter 2")]
P[15] = [img("16.0:5", label="The old way"),
         words(["Months in advance.", "*Guess the trend.*"], at="Designers would", cues=["Designers", "guess"]),
         img("16.1:1", at="Factories would", big="Thousands of pieces", cues={"big": "thousands"}),
         img("16.2:7", at="Then the clothes", move="right"),
         img("16.3:0", at="And if nobody"),
         img("38.1:5", at="dumped,", big="Destroyed", cues={"big": "destroyed."})]
P[16] = [img("17.0:0", label="Zara · 1990s"),
         words(["*FAST FASHION*"], at="That was", size=190)]
P[17] = [words(["Shein pushed it", "*to the extreme.*"], cues=[None, "extreme."], size=150)]
P[18] = [words(["Here is the trick."], size=150),
         img("19.0:1", at="When Shein"),
         words(["*100 to 200*", "pieces. That's it."], at="Between", cues=["Between", "That's it."], size=170),
         {"bars": [{"label": "Shein", "value": 150, "text": "100-200", "highlight": True},
                   {"label": "Zara", "value": 500, "text": "~500"},
                   {"label": "Traditional", "value": 2000, "text": "thousands"}],
          "title": "First batch per new design", "note": "Pieces. Sources: Shein, Fortune",
          "at": "By comparison", "cues": {"b1": "Zara", "b2": "traditional"}}]
P[19] = [img("20.0:3", move="push"),
         words(["Clicks.", "Saves.", "*Purchases.*"], at="Clicks,", cues=["Clicks,", "saves,", "purchases,"]),
         words(["Sells? Make more.", "*Flops? Stop.*"], at="If an item", cues=["If an item", "If it flops"]),
         img("20.1:1", at="Almost no risk", big="Almost no risk", sub="almost no unsold stock",
             cues={"big": "Almost no risk"})]
P[20] = [{"phone": True, "speed": 1700, "bubbles": ["New!", "New!", "New!"]},
         count(4700, at="four thousand", prefix="~", sub="new designs every day", time=1.4),
         count(7500, at="seven thousand", suffix="+", sub="manufacturers, mostly in China", time=1.4)]
P[21] = [words(["4,700.", "*Every day.*"], cues=[None, "Every day."], size=170),
         {"cols": [{"big": "~20,000", "sub": "Zara: new designs per year"},
                   {"big": "< 1 week", "sub": "for Shein", "highlight": True}],
          "at": "Zara,", "cues": {"c0": "twenty thousand", "c1": "Shein can"}}]
P[22] = [{"map": {"from": [106, 18, 122, 28], "to": [111.5, 21.8, 115, 24.4], "highlight": CHINA,
                  "pins": [{"name": "Guangzhou", "lon": 113.26, "lat": 23.13}]}, "cues": {"p0": "Guangzhou,"}},
         img("23.1:0", at="fabric mills"),
         img("23.1:2", at="pattern makers", move="right"),
         img("23.2:2", at="sewing workshops"),
         words(["From idea to product:", "*a matter of days.*"], at="from idea", cues=[None, "matter of days."]),
         img("34.0:5", at="Thousands of small"),
         img("14.0:5", at="Some locals", label="\"Shein Village\"")]
P[23] = [words(["Speed: done."], size=170),
         title("The customers", kicker="Chapter 3", at="Now it")]
P[24] = [img("20.0:4", big="Online marketing", cues={"big": "online marketing"})]
P[25] = [img("26.0:3", big="No billboards", cues={"big": "billboards."}),
         img("25.0:6", at="It went straight"),
         img("26.2:6", at="It sent free", big="Free clothes", sub="to thousands of influencers",
             cues={"big": "free clothes"}),
         {"phone": True, "at": "It made", "speed": 900, "bubbles": ["Points", "Flash sale", "-70%"],
          "cues": {"u0": "points,", "u1": "flash", "u2": "daily"}}]
P[26] = [img("27.0:3", big="#SheinHaul", cues={"big": "Shein haul."}),
         img("27.1:0", at="Someone opens"),
         img("27.2:2", at="tries them"),
         words(["Millions of views.", "*Free advertising.*"], at="Millions", cues=["Millions", "free advertising."])]
P[27] = [{"timeline": {"years": [2008, 2015, 2020, 2022, 2026], "from": 2015, "focus": 2020,
                       "caption": "The world shuts down", "time": 1.0}},
         img("28.1:7", at="Stores closed."),
         img("28.0:2", at="Everyone was", move="left"),
         img("26.1:5", at="on their phones"),
         img("28.2:3", at="It was the perfect")]
P[28] = [count(10, prefix="~$", suffix="B", cue="ten billion", sub="sales in 2020, more than tripled", time=1.2,
               bg=bg("12.0:2")),
         img("54.1:3", at="In some months", big="More downloads than Amazon", sub="in some months, in the US",
             cues={"big": "downloaded"}),
         count(28, at="By 2022", cue="twenty eight", suffix="%", sub="of US fast fashion sales. Number one.",
               time=1.2)]
P[29] = [count(100, prefix="~$", suffix=" BILLION", kicker="April 2022", cue="one hundred", bg=bg("4.0:7"),
               time=1.6)]
P[30] = [{"cols": [{"big": "SHEIN", "highlight": True}, {"big": ">", "size": 200}, {"big": "ZARA + H&M"}],
          "cues": {"c0": "Shein", "c1": "more than", "c2": "combined."}},
         words(["Most valuable private companies, 2022:", "ByteDance", "SpaceX", "*Shein*"], at="It was one",
               cues=[None, "ByteDance,", "SpaceX.", "SpaceX."], size=110)]
P[31] = [img("32.0:5", move="push")]
P[32] = [img("58.0:3", dim=0.2),
         title("The hidden cost", kicker="Chapter 4", at="there was")]
P[33] = [img("34.2:1", label="Guangzhou"),
         img("34.1:2", at="Workers described"),
         count(75, at="weeks of", cue="seventy five", prefix="~", suffix=" HOURS", sub="a week, workers said",
               time=1.2, color=RED),
         words(["*1 day off*", "a month."], at="with sometimes", cues=["one day", "a month."], size=170),
         words(["Against Chinese labor law", "*and Shein's own rules*"], at="That would",
               cues=["break", "Shein's own"], size=110)]
P[34] = [words(["Shein promised", "*to improve things.*"], cues=[None, "improve"]),
         {"timeline": {"years": [2021, 2024], "from": 2021, "focus": 2024, "caption": "Public Eye goes back",
                       "time": 0.8}, "at": "But in 2024"},
         count(75, at="seventy five", prefix="~", suffix=" HOURS", sub="still common, Public Eye said", time=1.0,
               color=RED)]
P[35] = [words(["Shein: the report was based on", "*only 13 people*"], cues=[None, "only thirteen"], size=110),
         count(2, at="But in its own", cue="two cases", suffix=" CASES", sub="of child labor found by Shein's own audits",
               time=0.8, color=RED),
         img("36.0:4", at="It said it")]
P[36] = [words(["Then there were", "*the designers.*"], cues=[None, "designers."]),
         words(["Accused of copying", "*their work*"], at="Independent", cues=["accused", "their work"], size=130),
         img("37.1:6", at="Shein has faced", label="Lawsuits")]
P[37] = [img("38.1:0", label="The environment"),
         img("38.1:5", at="throw away"),
         words(["The symbol of", "*everything wrong*", "with fast fashion."], at="To critics",
               cues=[None, "everything wrong", "fast fashion."], size=120)]
P[38] = [img("27.1:6"),
         title("The loophole", kicker="Chapter 5", at="What finally"),
         img("39.0:3", at="A customs rule.", label="A customs rule")]
P[39] = [words(["*DE MINIMIS*", "since 1938"], cues=[None, "de minimis."], size=200),
         count(800, at="Any package", cue="eight hundred", prefix="< $", sub="no import taxes", time=1.0)]
P[40] = [words(["*Gold.*"], size=230),
         img("41.0:0", at="Instead of"),
         {"map": {"view": [-140, -15, 160, 62], "arcs": [{"from": [113.26, 23.13], "to": [-98, 38], "dots": 14,
                                                           "time": 1.4}],
                  "pins": [{"name": "China", "lon": 105, "lat": 35}, {"name": "USA", "lon": -98, "lat": 38,
                                                                       "side": "left"}]},
          "at": "it sent", "cues": {"a0": "straight from", "p0": "China", "p1": "doors."}},
         img("28.2:0", at="Tax free.", big="TAX FREE", cues={"big": "Tax free."})]
P[41] = [{"boxes": True, "n": 160, "count": {"to": 4000000, "time": 1.8}, "sub": "small packages a day into the US",
          "cues": {"count": "four million"}},
         img("41.1:5", at="many of them")]
P[42] = [words(["*MAY 2, 2025*", "The loophole closes"], cues=["May", "the rule ended"], size=170),
         img("42.0:0", at="Suddenly", big="Heavy tariffs", cues={"big": "heavy tariffs."}),
         img("43.1:7", at="Shein had to", big="Higher prices", cues={"big": "raise"}),
         {"map": {"from": [-15, 33, 35, 62], "to": [-8, 38, 25, 58]}, "at": "And Europe", "label": "Europe"}]
P[43] = [img("44.0:7", label="France", move="push")]
P[44] = [img("45.0:0", label="Paris · November 2025"),
         img("45.1:3", at="Hundreds of"),
         img("45.2:0", at="Protesters"),
         img("46.0:7", at="And on the very", big="Suspend Shein's website?", sub="the French government, the same day",
             cues={"big": "suspend"})]
P[45] = [words(["The reason?", "*Illegal products*"], cues=[None, "illegal products,"], size=150),
         img("8.1:0", at="being sold", dim=0.2, big="Sold by outside sellers", cues={"big": "outside sellers"}),
         words(["Listings removed.", "Marketplace suspended in France."], at="Shein said",
               cues=["removed", "suspended"], size=110),
         img("45.0:7", at="But the damage", dim=0.15, big="The damage was done", cues={"big": "damage"})]
P[46] = [title("The fall", kicker="Chapter 6")]
P[47] = [{"bars": [{"label": "2022", "value": 100, "text": "~$100B"},
                   {"label": "2023", "value": 66, "text": "~$66B", "highlight": True}],
          "title": "Shein's valuation", "cues": {"b0": "In 2023", "b1": "sixty six"}},
         count(41.8, at="When the company", cue="forty one", prefix="$", suffix="B", dec=1,
               sub="revenue in 2025, still growing", time=1.2),
         count(40, at="But profit", cue="almost forty", prefix="-", suffix="%", sub="profit in 2025", time=1.0,
               color=RED),
         count(99, at="And in the first", cue="ninety nine", prefix="-$", suffix="M",
               sub="Q1 2026, partly an accounting charge", time=1.0, color=RED)]
P[48] = [img("49.0:6", label="New York"),
         img("49.1:0", at="Then in London", label="London"),
         words(["Both attempts", "*went nowhere.*"], at="Both attempts", cues=[None, "went nowhere."], size=150)]
P[49] = [{"map": {"from": [72, 15, 140, 52], "to": [110, 19, 118, 25.5], "highlight": CHINA,
                  "pins": [{"name": "Hong Kong", "lon": 114.17, "lat": 22.3}]}, "cues": {"p0": "Hong Kong."}}]
P[50] = [words(["*SEPTEMBER 1, 2026*", "Shein goes public"], cues=["September", "public company."], size=150),
         count(27, at="Its value", cue="twenty seven", prefix="~$", suffix="B", sub="its value at the IPO",
               time=1.0, bg=bg("50.0:7")),
         {"bars": [{"label": "2022", "value": 100, "text": "~$100B"},
                   {"label": "2023", "value": 66, "text": "~$66B"},
                   {"label": "2026", "value": 27, "text": "~$27B", "highlight": True}],
          "title": "What Shein was worth", "at": "About a quarter", "cues": {"b2": "a quarter"}},
         img("51.2:4", at="And on its very", big="Up to -10%", sub="on its first day of trading",
             cues={"big": "ten percent"})]
P[51] = [title("Win or lose?")]
P[52] = [img("53.0:7", move="push")]
P[53] = [words(["No factories.", "No stores.", "*No famous designers.*"], cues=["no factories,", "no stores", "no famous"]),
         words(["Data.", "Speed.", "*A phone screen.*"], at="using nothing", cues=["data,", "speed", "phone screen."],
               size=150),
         img("26.0:4", at="Rivals across")]
P[54] = [words(["Cheap", "*always has a cost.*"], cues=[None, "always has"], size=160),
         img("55.0:1", at="paid by workers.", label="Workers"),
         img("19.0:2", at="Sometimes by designers.", label="Designers"),
         img("38.1:0", at="by the planet.", label="The planet"),
         img("51.2:4", at="And in the end", dim=0.25, label="Shein itself")]
P[55] = [count(27, prefix="$", suffix="B", sub="still a giant company", time=1.0, bg=bg("57.0:0")),
         {"map": {"view": [-170, -55, 190, 75]}, "at": "Shein still", "big": "~160 countries",
          "sub": "hundreds of millions of customers", "cues": {"big": "one hundred and sixty"}},
         words(["*Far from dead.*"], at="It is far", size=190)]
P[56] = [img("57.0:0", move="push", dim=0.1)]
P[57] = [img("58.0:7", move="in"),
         img("1.1:7", at="five dollar", big="$5", sub="once you know the full story", cues={"big": "five dollar"},
             move="push")]
P[58] = [img("50.0:7", label="Comment below"),
         title("Subscribe", kicker="Hidden Empires", at="subscribe,")]

# ---- plans en plus pour couper plus souvent (pas de photo fixe de plus de ~5 s)
P[7] = [title("The invisible founder", kicker="Chapter 1"),
        words(["Xu Yangtian", "*Chris Xu · Sky Xu*"], at="His name", cues=["Xu Yangtian.", "Chris"], size=140),
        {"phone": True, "at": "And for a", "speed": 700},
        img("8.1:5", at="he is almost", big="Almost invisible", cues={"big": "almost invisible."}),
        words(["Very few photos.", "*Almost no interviews.*"], at="Very few", cues=["Very few", "Almost no"])]
P[8] = [img("37.0:5", big="Not a fashion designer", cues={"big": "not a fashion"}),
        img("9.0:0", at="He was a", big="Search engine expert", cues={"big": "search engine"}),
        img("20.0:3", at="His job"),
        img("20.0:5", at="and how to", big="Show up first", cues={"big": "show up first."})]
P[10] = [words(["Think about it."], size=150),
         img("10.2:0", at="A wedding", big="$1,000s", sub="a wedding dress in the US", cues={"big": "thousands"}),
         img("11.1:2", at="A factory", big="A fraction of the price", sub="made in China", cues={"big": "a fraction"}),
         img("11.2:3", at="All Xu"),
         img("27.0:1", at="And that was", big="Online", sub="his specialty", cues={"big": "his specialty."})]
P[11] = [words(["SheInside"], size=200),
         img("12.0:2", at="then moved", move="left"),
         {"timeline": {"years": [2008, 2015, 2020, 2022, 2026], "from": 2008, "focus": 2015,
                       "caption": "A shorter name", "time": 1.0}, "at": "In 2015"},
         img("2.0:0", at="easier to say", move="right")]
P[20] = [{"phone": True, "speed": 1700, "bubbles": ["New!", "New!", "New!"]},
         img("20.1:3", at="According to"),
         count(4700, at="four thousand", prefix="~", sub="new designs every day", time=1.4),
         count(7500, at="seven thousand", suffix="+", sub="manufacturers, mostly in China", time=1.4)]
P[21] = [words(["4,700.", "*Every day.*"], cues=[None, "Every day."], size=170),
         img("5.0:4", at="Zara,", label="Zara"),
         {"cols": [{"big": "~20,000", "sub": "Zara: new designs per year"},
                   {"big": "< 1 week", "sub": "for Shein", "highlight": True}],
          "at": "around twenty", "cues": {"c0": "twenty thousand", "c1": "Shein can"}}]
P[28] = [count(10, prefix="~$", suffix="B", cue="ten billion", sub="sales in 2020, more than tripled", time=1.2,
               bg=bg("12.0:2")),
         img("54.1:3", at="In some months", big="More downloads than Amazon", sub="in some months, in the US",
             cues={"big": "downloaded"}),
         img("26.0:5", at="By 2022,", label="USA · 2022"),
         count(28, at="with about", cue="twenty eight", suffix="%", sub="of US fast fashion sales. Number one.",
               time=1.2),
         {"cols": [{"big": "H&M"}, {"big": "Zara"}, {"big": "Forever 21"}], "title": "Behind Shein",
          "at": "ahead of", "cues": {"c0": "H&M,", "c1": "Zara", "c2": "Forever"}}]
P[33] = [words(["Swiss human rights group", "*Public Eye*"], cues=["Swiss", "Public Eye"], size=130),
         img("34.2:1", at="sent researchers", label="Guangzhou"),
         img("55.0:4", at="to talk"),
         img("34.1:2", at="Workers described"),
         count(75, at="weeks of", cue="seventy five", prefix="~", suffix=" HOURS", sub="a week, workers said",
               time=1.2, color=RED),
         words(["*1 day off*", "a month."], at="with sometimes", cues=["one day", "a month."], size=170),
         words(["Against Chinese labor law", "*and Shein's own rules*"], at="That would",
               cues=["break", "Shein's own"], size=110)]
P[35] = [words(["Shein: the report was based on", "*only 13 people*"], cues=[None, "only thirteen"], size=110),
         img("34.0:0", at="and that it", big="Significant progress", sub="Shein said",
             cues={"big": "significant progress"}),
         words(["Shein's own report"], at="But in its own", size=140),
         count(2, at="had found", cue="two cases", suffix=" CASES", sub="of child labor among its suppliers",
               time=0.8, color=RED),
         img("36.0:4", at="It said it")]
P[36] = [words(["Then there were", "*the designers.*"], cues=[None, "designers."]),
         words(["Accused of copying", "*their work*"], at="Independent", cues=["accused", "their work"], size=130),
         img("37.0:5", at="and selling", big="A few dollars", cues={"big": "a few dollars."}),
         img("37.1:1", at="Shein has faced", label="Lawsuits")]
P[44] = [words(["*November 2025*"], size=180),
         words(["First permanent store", "*in the world*"], at="opened its first", cues=[None, "in the world,"]),
         img("45.0:0", at="inside a famous", label="Paris"),
         img("45.1:3", at="Hundreds of"),
         img("45.2:0", at="Protesters"),
         img("46.0:7", at="And on the very", label="French government"),
         words(["Procedure to", "*suspend Shein's website*"], at="starting a procedure", cues=[None, "suspend"])]
P[47] = [{"bars": [{"label": "2022", "value": 100, "text": "~$100B"},
                   {"label": "2023", "value": 66, "text": "~$66B", "highlight": True}],
          "title": "Shein's valuation", "cues": {"b0": "In 2023", "b1": "sixty six"}},
         words(["The accounts"], at="When the company", size=150),
         count(41.8, at="that revenue", cue="forty one", prefix="$", suffix="B", dec=1,
               sub="revenue in 2025, still growing", time=1.2, bg=bg("49.0:3")),
         count(40, at="But profit", cue="almost forty", prefix="-", suffix="%", sub="profit in 2025", time=1.0,
               color=RED),
         words(["*Q1 2026*"], at="And in the first", size=180),
         count(99, at="lost money,", cue="ninety nine", prefix="-$", suffix="M",
               sub="partly an accounting charge", time=1.0, color=RED)]
P[50] = [words(["*SEPTEMBER 1, 2026*", "Shein goes public"], cues=["September", "public company."], size=150),
         count(27, at="Its value", cue="twenty seven", prefix="~$", suffix="B", sub="its value at the IPO",
               time=1.0, bg=bg("50.0:7")),
         {"bars": [{"label": "2022", "value": 100, "text": "~$100B"},
                   {"label": "2023", "value": 66, "text": "~$66B"},
                   {"label": "2026", "value": 27, "text": "~$27B", "highlight": True}],
          "title": "What Shein was worth", "at": "About a quarter", "cues": {"b2": "a quarter"}},
         img("51.2:4", at="And on its very", big="Up to -10%", sub="on its first day of trading",
             cues={"big": "ten percent"}),
         words(["Then recovered", "*some of the losses*"], at="before recovering", size=130)]
P[58] = [words(["What do you think?"], size=150),
         img("50.0:7", at="And if you", label="Hidden Empires"),
         title("Subscribe", kicker="Hidden Empires", at="subscribe,")]

# ---- version 3 : accroche "Paris" + vraies videos (Wikimedia Commons)
def clip(ref, start=0, at=None, **kw):
    s = {"clip": "clips_old:" + ref, "start": start, **kw}
    if at:
        s["at"] = at
    return s


P[1] = [clip("paris:2", 20, label="Paris · November 2025"),
        img("45.0:0", at="its first permanent", big="First permanent store", cues={"big": "first permanent"}),
        img("46.0:7", at="the French government", label="French government"),
        words(["*Suspend its website?*"], at="moved to", cues=["suspend"], size=170)]
P[2] = [count(100000000000, prefix="$", kicker="Valued at", cue="one hundred", bg=bg("4.0:6"), time=1.6),
        {"split": ["pool1:5.0:4", "pool1:5.1:6"], "labels": ["Zara", "H&M"], "at": "More than"}]
P[3] = [count(27, **{"from": 100}, prefix="$", suffix="B", color=RED, kicker="When it went public",
              cue="barely a quarter", sub="barely a quarter of its value", time=1.4)]
P[4] = [img("37.0:1", big="No famous designers", cues={"big": "No famous"}),
        clip("sewing:2", 5, at="No factories", big="No factories", cues={"big": "No factories"}),
        img("12.0:2", at="not a single", big="No stores", cues={"big": "not a single"})]
P[5] = [title("SHEIN", size=280),
        img("10.2:2", at="wedding dress"),
        {"map": {"from": [-160, -50, 190, 75], "to": [72, 15, 140, 52], "highlight": CHINA, "move_time": 1.4},
         "at": "from China", "label": "China"},
        clip("times_square:2", 30, at="giants of"),
        clip("protest:1", 60, at="And why")]
P[9] = P[9][:3] + [clip("nanjing:0", 30, at="that sold")] + P[9][3:]
P[13] = [P[13][0], clip("china_night:3", 5, at="And that move")]
P[15] = [(clip("port:0", 70, at="Then the clothes") if s.get("at") == "Then the clothes" else s) for s in P[15]]
P[19] = [clip("computer:0", 2)] + P[19][1:]
P[20] = [P[20][0], clip("parcels:3", 2, at="According to")] + P[20][2:]
P[22] = [(clip("sewing:3", 30, at="sewing workshops") if s.get("at") == "sewing workshops" else s) for s in P[22]]
P[27] = [P[27][0], clip("lockdown:5", 30, at="Stores closed."), clip("lockdown:1", 50, at="Everyone was")] + P[27][3:]
P[31] = [clip("nanjing:1", 500)]
P[32] = [clip("shopping:5", 900),
         img("58.0:3", at="How can", big="How is it this cheap?", cues={"big": "How can"})]
P[33] = [title("The hidden cost", kicker="Chapter 4")] + P[33]
P[37] = [clip("waste:4", 5, label="The environment")] + P[37][1:]
P[40] = [(clip("port:4", 10, at="Instead of") if s.get("at") == "Instead of" else s) for s in P[40]]
P[41] = [P[41][0], clip("parcels:4", 2, at="many of them")]
P[42] = [(clip("plane:2", 120, at="Suddenly", big="Heavy tariffs", cues={"big": "heavy tariffs."})
          if s.get("at") == "Suddenly" else s) for s in P[42]]
P[43] = [clip("paris:5", 5, label="France"),
         img("44.0:7", at="And the day", big="The day this story started", cues={"big": "started with."})]
P[46] = [title("The fall", kicker="Chapter 6")]
P[53] = P[53][:2] + [clip("shopping:4", 200, at="Rivals across")]
P[56] = [clip("hongkong:0", 10)]
P[58] = [words(["What do you think?"], size=150),
         clip("hongkong:4", 5, at="And if you", label="Hidden Empires"),
         title("Subscribe", kicker="Hidden Empires", at="subscribe,")]

# ================================================================ version 4
# Videos Pixabay ("clips:"), coupures de journal, courbe qui s'ecroule, couleurs par chapitre.

def pclip(ref, start=0, at=None, **kw):
    s = {"clip": "clips:" + ref, "start": start, **kw}
    if at:
        s["at"] = at
    return s


def news(source, headline, mark, date="", at=None, cue=None, **kw):
    s = {"news": {"source": source, "headline": headline, "mark": mark, "date": date}, **kw}
    if at:
        s["at"] = at
    if cue:
        s["cues"] = {"mark": cue}
    return s


def crash_line(cues, last=26, title_txt="What Shein was worth", at=None, **kw):
    s = {"line": [{"label": "2022", "value": 100, "text": "~$100B"},
                  {"label": "2023", "value": 66, "text": "~$66B"},
                  {"label": "2026", "value": last, "text": f"~${last}B"}],
         "crash": 1, "title": title_txt, "cues": cues, **kw}
    if at:
        s["at"] = at
    return s


SUSPEND = dict(source="Paris", date="November 2025", headline="France moves to suspend Shein's website",
               mark="suspend Shein's website")

# accroche
P[1] = P[1][:3] + [news(**SUSPEND, at="moved to", cue="suspend")]
P[2][0]["source"] = "Reuters, 2022"
P[3] = [crash_line({"p0": "When", "p1": "went public,", "p2": "barely a quarter"}, title_txt="Shein's value",
                   drop=True)]
P[4] = [pclip("design:4", 1, big="No famous designers", cues={"big": "famous"})] + P[4][1:]
P[5][0]["glow"] = True
# naissance du nom
P[12] = [title("SHEIN", kicker="2015", size=300, glow=True, drop=True)]
P[17] = P[17] + [pclip("sewing:1", 0, at="And the way")]
P[27] = [P[27][0], P[27][1], pclip("lockdown:1", 2, at="Everyone was")] + P[27][3:]
P[31] = P[31] + [pclip("chart:5", 0, at="But it was about")]
# conditions de travail : on voit enfin les ateliers
P[33] = [(pclip("sewing:2", 0, at="to talk") if x.get("at") == "to talk" else
          pclip("sewing:4", 0, at="Workers described") if x.get("at") == "Workers described" else x) for x in P[33]]
P[34] = [pclip("workers:1", 0, big="Promised to improve", cues={"big": "promised"})] + P[34][1:]
P[35] = [pclip("workers:2", 0, label="Shein's answer"),
         words(["Only 13 people,", "*said Shein*"], at="the report", cues=["only thirteen", "people,"], size=140)] + \
        P[35][1:3] + \
        [pclip("workers:5", 0, at="had found",
               big="2 CASES", sub="of child labor among suppliers", cues={"big": "two cases"})] + \
        [pclip("sewing:3", 0, at="It said it")]
P[36] = [pclip("design:2", 0, big="The designers", cues={"big": "designers."}),
         pclip("design:4", 3, at="Independent", big="Accused of copying", cues={"big": "accused"})] + \
        [P[36][2], pclip("court:3", 0, at="Shein has faced", label="Lawsuits")]
P[37] = [P[37][0], pclip("store:1", 0, at="Clothes this cheap")] + P[37][1:]
# la fin de la niche douaniere
P[42] = [news("Washington", "The de minimis loophole ends for goods from China", "ends for goods from China",
              date="May 2, 2025", cue="the rule ended")] + P[42][1:]
# la France (rappel de l'accroche)
P[43][0]["drop"] = True
P[44] = P[44][:-1] + [news(**SUSPEND, at="starting a procedure", cue="suspend")]
# les chiffres
P[47] = [pclip("stocks:3", 0, big="~$66B", sub="Shein's valuation in 2023", cues={"big": "sixty six"}),
         pclip("office:5", 0, at="When the company", label="The accounts"),
         P[47][2], P[47][3],
         pclip("chart:5", 0, at="And in the first", label="Q1 2026"),
         P[47][5]]
P[48] = [pclip("nyse:2", 0, label="New York")] + P[48][1:]
P[50] = [pclip("hongkong:5", 0, big="*SEPTEMBER 1, 2026*", sub="Shein goes public in Hong Kong",
               cues={"big": "September"}, drop=True),
         count(26, at="Its value", cue="twenty six", prefix="~$", suffix="B", sub="its value at the IPO",
               time=1.0, source="Reuters / NPR"),
         crash_line({"p0": "About", "p1": "a quarter", "p2": "four years"}, at="About a quarter")] + P[50][3:]
P[55][0]["count"]["to"] = 26
P[56] = [dict(P[56][0], drop=True)]

P[36][2] = pclip("money:1", 0, at="and selling", big="A few dollars", cues={"big": "a few dollars."})
P[53][0]["at"] = "no factories,"
P[54][0]["at"] = "cheap always"
P[54] = [(pclip("sewing:2", 2, at="paid by workers.", label="Workers") if x.get("at") == "paid by workers." else x)
         for x in P[54]]

# ================================================================ version 5
# Vraies pages d'articles, vraies photos (magasin Shein, Bercy, bourse), cartes 3D, collages,
# styles de texte qui changent a chaque plan.

def screen(key, at=None, mark=None, **kw):
    s = {"screen": key, **kw}
    if at:
        s["at"] = at
    if mark:
        s.setdefault("cues", {})["mark"] = mark
    return s


def card(pick, at=None, **kw):
    s = {"img": True, "card": True, "pick": pick, **kw}
    if at:
        s["at"] = at
    return s


# accroche : le vrai article, la vraie facade du ministere
P[1] = [P[1][0], card("pool1:45.0:0", at="its first permanent", label="BHV · Paris"),
        {"img": True, "pick": "real:bercy:5", "at": "the French government", "label": "French Ministry of Economy",
         "move": "push"},
        screen("ap_france", at="moved to", mark="suspend")]
P[2][1] = {"collage": ["real:zara_hm:5", "pool1:5.1:6", "real:shein_store:0"], "labels": ["Zara", "H&M", "Shein"],
           "at": "More than", "cues": {"c0": "Zara", "c1": "H&M", "c2": "combined."}}
P[6] = [P[6][0], card("pool1:2.0:1", at="But chances"), P[6][2]]
P[10][3] = card("pool1:11.2:3", at="All Xu")
P[11] = [screen("shein_site", focus=[0, 0, 1440, 900])] + P[11][1:]
P[24] = [screen("shein_site", focus=[200, 200, 1240, 900], big="Online marketing", cues={"big": "online marketing"})]
P[29] = P[29] + [screen("fortune_100b", at="valuation of", mark="one hundred")]
P[33] = [x if x.get("at") != "sent researchers" else card(x["pick"], at="sent researchers", label="Guangzhou")
         for x in P[33]]
P[34] = P[34][:2] + [screen("fortune_75h", at="seventy five", focus=[20, 370, 720, 600])]
P[42] = [screen("wh_deminimis", mark="the rule ended")] + P[42][1:]
P[44] = P[44][:-1] + [screen("pbs_france", at="starting a procedure", mark="suspend")]
P[48] = [card("real:nyse:3", label="New York Stock Exchange")] + P[48][1:]
P[50] = [P[50][0], screen("npr_ipo", at="Its value", mark="twenty six")] + P[50][2:]
P[56] = [card("real:shein_store:1", label="A Shein store, Warsaw", drop=True)]

# v5.1 : derniers dessins anciens remplaces, accroche sur l'article PBS (propre), cadrages serres
P[8][0] = pclip("design:4", 2, big="Not a fashion designer", cues={"big": "not a fashion"}, style="stamp")
P[15][4] = pclip("store:1", 0, at="And if nobody")
P[18][1] = pclip("sewing:5", 0, at="When Shein")
P[1][3] = screen("pbs_france", at="moved to", mark="suspend")
P[44][-1] = screen("ap_france", at="starting a procedure", mark="suspend", focus=[140, 60, 880, 200], tight=True,
                    whiteout=[[0, 172, 1440, 1600], [890, 0, 1440, 1600]])
P[3][0]["cues"].pop("p0", None)
P[2][1]["cues"].pop("c0", None)

P[44][4] = words(["Protesters outside."], at="Protesters", size=150)

# v6 : ouverture choc (sans voix, ~2,6 s) : tampon SUSPENDED, article, file d'attente, courbe qui s'ecroule
INTRO = [
    {"img": True, "pick": "real:shein_store:0", "big": "SUSPENDED", "style": "stamp", "cues": {"big": 0.05},
     "dur": 0.8},
    {"screen": "pbs_france", "tight": True, "cues": {"mark": 0.1}, "dur": 0.6},
    {"img": True, "card": True, "pick": "real:shein_store:1", "dur": 0.55},
    dict(crash_line({"p0": 0.0, "p1": 0.12, "p2": 0.3}, title_txt="$100B → $26B"), dur=0.65),
]
P[1][0]["speed"] = P[1][0].get("speed", 1.0) * 1.6

SHORTS = [
    {"key": "france", "title": "France vs Shein", "from": 1, "to": 8},
    {"key": "cheap", "title": "How Shein makes\\Nclothes this cheap", "from": 16, "to": 21},
    {"key": "75hours", "title": "75 hours a week\\Nfor your clothes", "from": 31, "to": 35},
    {"key": "crash", "title": "Shein lost $74 billion\\Nin value", "from": 46, "to": 53},
]

# v7 : la voix demarre des la 1re seconde (plus d'ouverture muette)
P[1] = [card("pool1:45.0:0", label="BHV · Paris"),
        dict(P[1][0], at="in the heart", speed=1.0),
        P[1][2], P[1][3]]

PALETTE = [[1, [60, 110, 220]], [14, [40, 170, 120]], [28, [235, 175, 40]], [32, [220, 40, 60]],
           [38, [240, 120, 40]], [43, [220, 40, 60]], [46, [150, 160, 185]], [51, [60, 110, 220]]]

MUSIC = [{"p": 1, "mood": "tense"}, {"p": 7, "mood": "calm"}, {"p": 14, "mood": "build"},
         {"p": 28, "mood": "peak"}, {"p": 32, "mood": "dark"}, {"p": 38, "mood": "tense"},
         {"p": 46, "mood": "dark"}, {"p": 51, "mood": "calm"}, {"p": 58, "mood": "build"}]


def norm(w):
    return re.sub(r"[^a-z0-9$%]", "", w.lower())


def check(scenes, script):
    """Verifie que chaque repere existe bien dans le paragraphe (avant de lancer GitHub)."""
    paras = [p.strip() for p in script.split("\n\n") if p.strip() and not p.startswith("#")]
    errs = []
    for sc in scenes:
        toks = [norm(w) for w in paras[sc["p"] - 1].split() if norm(w)]
        for s in sc["shots"]:
            phrases = ([s["at"]] if s.get("at") else []) + list((s.get("cues") or {}).values())
            for ph in phrases:
                t = [norm(x) for x in ph.split() if norm(x)]
                if not any(toks[i:i + len(t)] == t for i in range(len(toks))):
                    errs.append(f"p{sc['p']}: '{ph}'")
    return errs, len(paras)


if __name__ == "__main__":
    scenes = [{"p": k, "shots": P[k]} for k in sorted(P)]
    data = {"engine": "motion", "ready": True, "crf": 22, "music": MUSIC, "palette": PALETTE, "shorts": SHORTS,
            "outro": 16, "channel": "Hidden Empires",
            "title": "How Shein Beat Zara and H&M (And Why the World Turned Against It)",
            "titles": ["How Shein Beat Zara and H&M (And Why the World Turned Against It)",
                       "Shein: From $100 Billion to a Quarter of That",
                       "The Day France Turned Against Shein"],
            "description": ("In 2022, investors valued Shein at 100 billion dollars, more than Zara and H&M combined. "
                            "When it finally went public in 2026, it was worth barely a quarter of that.\n\n"
                            "How did a wedding dress website from Nanjing beat the giants of fashion, with no famous "
                            "designers, no factories of its own and no stores? And why did the world turn against it? "
                            "Small batches, real-time data, TikTok hauls, a customs loophole, labor investigations, "
                            "a scandal in Paris and a disappointing IPO in Hong Kong."),
            "tags": ["Shein", "Shein IPO", "fast fashion", "Zara", "H&M", "Temu", "business documentary",
                     "Chinese companies", "de minimis", "Shein Paris", "Xu Yangtian", "Asian business"],
            "thumbnail": {"pick": "pool1:12.0:2", "top": "SHEIN", "line1": "$100B", "line2": "→ $26B"},
            "thumbnails": [
                {"style": "crash", "lines": [
                    {"text": "SHEIN", "x": 60, "y": 20, "size": 190, "color": [232, 36, 66]},
                    {"text": "$100B", "x": 60, "y": 250, "size": 150},
                    {"text": "*$26B*", "x": 700, "y": 430, "size": 200}]},
                {"style": "photo", "pick": "pool1:45.0:0", "dark": 0.45, "lines": [
                    {"text": "FRANCE", "x": 60, "y": 40, "size": 160},
                    {"text": "*VS*", "x": 60, "y": 230, "size": 120},
                    {"text": "SHEIN", "x": 60, "y": 360, "size": 230, "color": [232, 36, 66]}]}],
            "scenes": scenes}
    script = (HERE.parent.parent / "scripts" / "shein.txt").read_text(encoding="utf-8")
    script = "\n".join(l for l in script.splitlines() if not l.startswith("#"))
    errs, n = check(scenes, script)
    print(f"{len(scenes)} paragraphes decoupes sur {n}, {sum(len(s['shots']) for s in scenes)} plans")
    for e in errs:
        print("  repere introuvable :", e)
    (HERE / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
