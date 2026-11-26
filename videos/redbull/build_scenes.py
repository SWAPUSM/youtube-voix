"""Decoupage de la video Red Bull. Lance : python videos/redbull/build_scenes.py"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
RED = [232, 36, 66]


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


def count(to, at=None, cue=None, **kw):
    c = {"to": to}
    for k in ("prefix", "suffix", "dec", "from", "time", "color"):
        if k in kw:
            c[k] = kw.pop(k)
    s = {"count": c, **kw}
    if cue:
        s["cues"] = {"count": cue}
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


def news(source, headline, mark, date="", at=None, cue=None, **kw):
    s = {"news": {"source": source, "headline": headline, "mark": mark, "date": date}, **kw}
    if cue:
        s["cues"] = {"mark": cue}
    return at_(s, at)


def tl(years, frm, focus, caption=None, at=None, **kw):
    t = {"years": years, "from": frm, "focus": focus}
    if caption:
        t["caption"] = caption
    return at_({"timeline": t, **kw}, at)


def owners2(at=None, cues=None, title_txt="Who owns Red Bull", **kw):
    """Vue simple : Autriche 49 % contre Thailande 51 % (49 % famille + 2 % Chalerm)."""
    s = {"bars": [{"label": "Mateschitz · Austria", "value": 49, "text": "49%"},
                  {"label": "Yoovidhya family · Thailand", "value": 51, "text": "51%", "highlight": True}],
         "title": title_txt, "note": "Thai side: 49% family + 2% Chalerm Yoovidhya", **kw}
    if cues:
        s["cues"] = cues
    return at_(s, at)


def owners(at=None, cues=None, title_txt="Who owns Red Bull", **kw):
    s = {"bars": [{"label": "Mateschitz", "value": 49, "text": "49%"},
                  {"label": "Yoovidhya family", "value": 49, "text": "49%", "highlight": True},
                  {"label": "Chalerm Yoovidhya", "value": 2, "text": "2%", "highlight": True}],
         "title": title_txt, **kw}
    if cues:
        s["cues"] = cues
    return at_(s, at)


YEARS = [1976, 1982, 1984, 1987, 2012, 2022]
THAI = ["Thailand"]
AUSTRIA = ["Austria"]

P = {}
# ---------------------------------------------------------------- accroche
P[1] = [clip("bangkok:0", 3, label="Somewhere in the world"),
        clip("party:2", 5, at="opens a can"),
        clip("bangkok:5", 2, at="a family in Thailand", big="Thailand", cues={"big": "Thailand"})]
P[2] = [real("fuschl:0", label="Fuschl am See · Austria", big="Not Austria", cues={"big": "Not in Austria"}),
        {"map": {"from": [-20, 20, 140, 65], "to": [92, 4, 110, 22], "highlight": THAI, "move_time": 1.2},
         "at": "In Thailand.", "label": "Thailand"}]
P[3] = [owners(cues={"b0": "That family", "b1": "fifty one", "b2": "percent"}, title_txt="Red Bull GmbH"),
        screen("forbes_thai", at="And today,", mark="richest family")]
P[4] = [count(14, cue="fourteen billion", suffix=" billion", kicker="Cans sold in 2025", source="Red Bull",
              time=1.4),
        clip("earth_space:3", 2, at="That's more", big="1+ can per person on Earth",
             cues={"big": "every person"})]
P[5] = [clip("truck_night:4", 3, label="A cheap tonic for truck drivers"),
        clip("racecar:3", 2, at="one of the most powerful", big="A global empire", cues={"big": "most powerful"}),
        words(["Why does almost no one", "*know where it comes from?*"], at="And why", size=120,
              cues=["almost none", "where it really"])]
# ---------------------------------------------------------------- chapitre 1
P[6] = [title("The red bull of Bangkok", kicker="Chapter 1"),
        clip("rural_thai:3", 1, at="rural Thailand", label="Rural Thailand")]
P[7] = [clip("rural_thai:0", 4, label="Chaleo Yoovidhya"),
        {"map": {"from": [70, 0, 140, 45], "to": [95, 5, 125, 30], "highlight": ["China", "Thailand"],
                 "move_time": 1.2}, "at": "Chinese immigrants", "label": "Hainan → Thailand"},
        clip("ducks:1", 5, at="His parents raised ducks"),
        words(["No money.", "*No plan.*"], at="There was no money,", cues=["no money", "no plan"], size=150)]
P[8] = [clip("thai_market:2", 2, label="A salesman"),
        clip("pills:1", 2, at="selling antibiotics", big="Antibiotics", cues={"big": "antibiotics"}),
        clip("bangkok:5", 2, at="He learned")]
P[9] = [tl([1960, 1976, 1982, 1984, 1987], 1960, 1960, "TC Pharmaceuticals", cues={"move": "In"}),
        clip("pills:0", 1, at="Cough syrups,"),
        clip("thai_market:3", 3, at="Nothing that")]
P[10] = [tl(YEARS, 1976, 1976, "Something new", cues={"move": "Then,"}),
         words(["Caffeine.", "Taurine.", "*B vitamins.*"], at="A sweet,", size=140,
               cues=["caffeine,", "taurine", "B vitamins."]),
         screen("wiki_krating", at="It came", mark="small brown")]
P[11] = [title("KRATING DAENG", kicker="1976", size=230, glow=True, drop=True),
         words(["กระทิงแดง", "*= Red Bull*"], at="In Thai,", cues=[None, "red bull."], size=150)]
P[12] = [words(["Not students.", "Not athletes."], cues=["not students", "athletes."], size=150),
         clip("truck_night:0", 2, at="They were truck drivers", label="Night shifts"),
         clip("workers:0", 1, at="Construction workers."),
         clip("rural_thai:5", 2, at="Farmers."),
         clip("workers:5", 3, at="People who needed", big="Stay awake", cues={"big": "stay awake"}),
         clip("night_road:0", 1, at="And for them,")]
P[13] = [clip("bangkok:2", 3, label="Southeast Asia"),
         clip("plane:1", 4, at="Until a jet", big="Bangkok", cues={"big": "Bangkok."})]
# ---------------------------------------------------------------- chapitre 2
P[14] = [title("The toothpaste salesman", kicker="Chapter 2"),
         news("Profile", "Dietrich Mateschitz, international marketing director at Blendax", "Blendax",
              date="Early 1980s", at="In the early", cue="Blendax,"),
         clip("plane:1", 15, at="He travelled", label="Always travelling")]
P[15] = [clip("night_road:5", 2, big="Close to 40", cues={"big": "close to forty."}),
         words(["The next ten years", "*like the last ten?*"], at="Did he want", size=130,
               cues=["next ten years", "last ten?"])]
P[16] = [tl(YEARS, 1976, 1982, "A business trip to Thailand", cues={"move": "In"}),
         clip("bangkok_night:0", 3, at="Mateschitz tried"),
         words(["“One glass,", "*and the jet lag was gone.”*"], at="He would later", size=130,
               cues=["one glass,", "was gone."], source="Dietrich Mateschitz")]
P[17] = [clip("bangkok:5", 8, label="Asia"),
         {"cols": [{"big": "Asia", "sub": "a huge business"}, {"big": "Europe", "sub": "didn't exist", "highlight": True}],
          "at": "In Asia,", "cues": {"c0": "In Asia,", "c1": "In Europe,"}}]
P[18] = [clip("bangkok:4", 2, big="The man who made it", cues={"big": "the man"})]
P[19] = [tl(YEARS, 1982, 1984, "The deal", cues={"move": "In"}),
         words(["The toothpaste salesman", "*+ the son of duck farmers*"], at="the toothpaste", size=120,
               cues=["toothpaste salesman", "duck farmers"])]
P[20] = [count(500000, prefix="$", cue="five hundred", kicker="Each partner put in", time=1.2),
         owners(at="Each took", cues={"b0": "forty nine", "b1": "percent", "b2": "last two"}),
         real("fuschl:0", at="based in", label="Fuschl am See · Austria", move="push")]
P[21] = [words(["Remember", "*that 2%.*"], cues=["Remember", "two percent."], size=170, style="stamp")]
P[22] = [clip("bangkok_night:2", 3, label="Chaleo · in the background", at=None),
         clip("austria:0", 2, at="Mateschitz would run", label="Mateschitz · runs the business")]
P[23] = [{"cols": [{"big": "1984"}, {"big": "1987", "highlight": True}], "title": "Almost three years",
          "cues": {"c0": "almost three", "c1": "No launch."}},
         words(["No launch.", "*Zero sales.*"], at="No launch.", cues=["No launch.", "sales."], size=150)]
P[24] = [clip("austria:4", 3, label="Fuschl am See"),
         clip("pills:2", 3, at="The formula", big="Made fizzy", cues={"big": "made fizzy."}),
         card("redbull_car:0", at="The brown bottle", label="The slim silver and blue can"),
         words(["Two red bulls.", "*One yellow sun.*"], at="The logo,", size=140, cues=["two red", "yellow sun,"])]
P[25] = [clip("stock:2", 2, big="Market research", sub="went terribly", cues={"big": "market research"})]
P[26] = [words(["“Strange.”", "“Like *medicine*.”"], cues=["strange.", "medicine."], size=150),
         {"cols": [{"big": "Odd", "sub": "taste"}, {"big": "$$$", "sub": "more than a Coke"},
                   {"big": "Tiny", "sub": "can"}],
          "at": "A drink", "cues": {"c0": "tastes odd,", "c1": "costs more", "c2": "tiny can."}},
         words(["On paper:", "*a disaster.*"], at="On paper,", cues=["paper,", "disaster."], size=160,
               style="stamp")]
P[27] = [words(["“There is no market for Red Bull.", "*But we will create one.*”"], size=110,
               cues=["no market", "create one."], source="Dietrich Mateschitz")]
# ---------------------------------------------------------------- chapitre 3
P[28] = [title("No market? Create one.", kicker="Chapter 3"),
         tl(YEARS, 1984, 1987, "April 1, 1987 · Austria", at="On April", cues={"move": "April"}),
         clip("austria:4", 8, at="And instead", big="Not cheap", cues={"big": "the opposite."})]
P[29] = [{"bars": [{"label": "Soft drink", "value": 1, "text": "$"},
                   {"label": "Red Bull", "value": 2.2, "text": "$$$", "highlight": True}],
          "title": "Price", "cues": {"b0": "He priced", "b1": "far above"}},
         words(["Not a soda.", "*Something you need.*"], at="This is not", cues=["not a soda.", "something you need."],
               size=150)]
P[30] = [words(["It broke", "*every rule.*"], cues=["broke", "every rule."], size=170)]
P[31] = [words(["No big TV ads."], cues=["no big TV"], size=150),
         clip("campus:5", 2, at="Instead, Red Bull", label="Where young people were"),
         clip("party:0", 3, at="Students were recruited", big="Free cases", cues={"big": "free cases"}),
         card("redbull_car:0", at="Small cars", label="A Red Bull Mini with a giant can")]
P[32] = [clip("party:4", 1, label="Clubbers"),
         clip("campus:0", 2, at="students before"),
         clip("night_road:0", 5, at="and drivers"),
         words(["He let them", "*discover it.*"], at="Mateschitz didn't", cues=["let them", "discover it,"], size=150)]
# ---------------------------------------------------------------- chapitre 4
P[33] = [title("Banned", kicker="Chapter 4", drop=True)]
P[34] = [{"map": {"from": [-15, 35, 35, 72], "to": [-10, 40, 32, 72], "highlight": ["Norway", "Denmark", "France"],
                  "move_time": 1.0}, "label": "Europe", "cues": {"highlight": "Norway"}},
         screen("france_ban", at="And France", mark="twelve years.")]
P[35] = [words(["Caffeine.", "*Taurine.*"], cues=["caffeine", "taurine."], size=160),
         news("France", "Red Bull sold without taurine in France", "without taurine", date="1996 - 2008",
              at="Red Bull was forced", cue="different version"),
         clip("police:4", 2, at="Rumours spread", big="“Dangerous”", cues={"big": "dangerous,"})]
P[36] = [words(["The end?", "*Fuel.*"], cues=["the end.", "fuel."], size=170, style="stamp")]
P[37] = [clip("party:2", 30),
         words(["Forbidden.", "Extreme.", "*A little bit dangerous.*"], at="Forbidden.", size=140,
               cues=["Forbidden.", "Extreme.", "dangerous."])]
P[38] = [{"map": {"from": [-10, 30, 40, 65], "to": [-130, -10, 130, 65],
                  "highlight": ["Austria", "Singapore", "Hungary", "United Kingdom", "Germany",
                                "United States of America"], "move_time": 2.0},
          "label": "Red Bull goes global", "cues": {"highlight": "Singapore"}},
         tl([1987, 1997, 2008, 2012, 2025], 1997, 2008, "France gives in", at="In two thousand eight,",
            cues={"move": "eight,"})]
# ---------------------------------------------------------------- chapitre 5
P[39] = [title("Not a drink company", kicker="Chapter 5")]
P[40] = [clip("extreme:1", 3, label="Mateschitz's idea"),
         words(["People don't remember an ad.", "*They remember a moment.*"], at="People don't", size=110,
               cues=["an ad.", "a moment."])]
P[41] = [clip("cliff:2", 0, label="Cliff diving", at="Cliff diving."),
         clip("airshow:0", 2, at="Air races.", label="Air races"),
         {"collage": ["real:flugtag:4", "real:flugtag:7", "real:flugtag:3"], "labels": ["Flugtag", "", ""],
          "at": "Crazy flying", "cues": {"c1": "jumped off", "c2": "homemade"}},
         clip("extreme:4", 10, at="Every event", label="Filmed, edited, given away")]
P[42] = [tl([1987, 2007, 2012, 2025], 1987, 2007, "Red Bull Media House", cues={"move": "In"}),
         clip("extreme:5", 20, at="Films, magazines,", big="A media company", cues={"big": "full production"}),
         screen("rb_site", at="and later,")]
P[43] = [clip("earth_space:0", 1, big="The biggest moment", cues={"big": "biggest moment"})]
P[44] = [tl([1987, 2007, 2012, 2025], 2007, 2012, "October 14, 2012", cues={"move": "October"}),
         real("stratos:0", at="an Austrian skydiver", label="The Red Bull Stratos capsule and suit · museum",
              move="push"),
         count(39, at="almost thirty", cue="thirty nine", suffix=" km", kicker="Above New Mexico", time=1.2)]
P[45] = [{"cols": [{"big": "5", "sub": "years"}, {"big": "$20M", "sub": "budget"}],
          "cues": {"c0": "five years", "c1": "twenty million"}},
         count(8, at="More than eight", cue="eight million", suffix="M+", kicker="Watching live on YouTube",
               color=RED, time=1.0),
         screen("yt_stratos", at="At the time,", mark="more than")]
P[46] = [clip("earth_space:3", 4, big="He jumped.", cues={"big": "Baumgartner jumped."}),
         clip("parachute:3", 3, at="He fell", big="4+ minutes", cues={"big": "four minutes,"}),
         words(["Faster than", "*the speed of sound.*"], at="and became", cues=["break", "speed of sound"],
               size=140)]
P[47] = [card("stratos:0", label="On the suit, on the capsule"),
         words(["*One logo.*"], at="there was", cues=["one logo."], size=200, style="stamp")]
P[48] = [screen("guinness_stratos", mark="largest audience"),
         words(["The biggest ad", "*nobody felt was an ad.*"], at="And most people", size=120,
               cues=["most people", "watching an ad."])]
P[49] = [clip("stadium:3", 2, big="Sports teams", cues={"big": "sports teams"})]
P[50] = [card("jaguar_f1:2", label="Jaguar F1 · 2004"),
         real("rbr_car:2", at="turned it into", label="Red Bull Racing", move="push"),
         words(["“The party team.”"], at="The paddock laughed", cues=["party team"], size=150)]
P[51] = [tl([2005, 2010, 2013, 2021, 2024], 2005, 2010, "They stopped laughing", cues={"move": "They"}),
         card("vettel:6", at="Sebastian Vettel", label="Sebastian Vettel · 2010-2013"),
         real("verstappen:1", at="Max Verstappen", label="Max Verstappen · 2021-2024", move="push"),
         {"cols": [{"big": "8", "sub": "drivers' titles"}, {"big": "6", "sub": "constructors' titles"}],
          "at": "Eight drivers'", "cues": {"c0": "Eight", "c1": "six constructors'"}}]
P[52] = [{"map": {"from": [-120, -40, 40, 65], "to": [-110, -35, 30, 62],
                  "highlight": ["Austria", "Germany", "United States of America", "Brazil"], "move_time": 1.2},
          "label": "Red Bull football", "cues": {"highlight": "Austria,"}},
         {"collage": ["real:leipzig:1", "real:ny_arena:1", "real:ny_arena:2"],
          "labels": ["Leipzig", "New York", "Red Bull Arena"], "at": "Salzburg.",
          "cues": {"c0": "Leipzig.", "c1": "New York.", "c2": "Bragantino."}},
         real("ny_arena:4", at="Each one", label="Two bulls on every badge")]
P[53] = [{"cols": [{"big": "900+", "sub": "athletes and teams"}, {"big": "2", "sub": "Formula One teams"}],
          "cues": {"c0": "nine hundred", "c1": "two Formula"}},
         clip("extreme:2", 3, at="It is often", big="A media company that sells drinks",
              cues={"big": "media company"})]
P[54] = [clip("party:2", 15, label="2025"),
         screen("rb_company", at="In twenty twenty five,", mark="fourteen billion"),
         count(12.2, at="Revenue reached", cue="twelve point", prefix="€", suffix="B", dec=1,
               kicker="Record revenue · 2025", time=1.2, source="Red Bull")]
# ---------------------------------------------------------------- chapitre 6
P[55] = [title("The hidden owners", kicker="Chapter 6", drop=True)]
P[56] = [clip("austria:0", 6, label="Fuschl am See"),
         words(["The Austrian billionaire.", "*The genius marketer.*"], at="The Austrian", size=120,
               cues=["Austrian billionaire.", "genius marketer."])]
P[57] = [owners(cues={"b0": "Mateschitz owned", "b1": "Yoovidhya family", "b2": "last two"},
                title_txt="Remember the deal")]
P[58] = [{"cols": [{"big": "49%", "sub": "Austria"}, {"big": "51%", "sub": "Thailand", "highlight": True}],
          "cues": {"c1": "the majority."}, "title": "Together"}]
P[59] = [tl(YEARS, 1987, 2012, "Chaleo dies", cues={"move": "Chaleo"}),
         tl(YEARS, 2012, 2022, "Mateschitz dies, at 78", at="Mateschitz died", cues={"move": "October"}),
         words(["Mark Mateschitz", "*inherits 49%*"], at="His only son,", cues=["Mark,", "forty nine"], size=140)]
P[60] = [words(["Not the power."], cues=["power."], size=160),
         words(["3 managers", "take over"], at="Three managers", cues=["Three managers", "took over"], size=150,
               style="side"),
         screen("autosport_2pct", at="And the Thai", mark="Thai family,")]
P[61] = [clip("racecar:1", 4, label="A struggle for control"),
         screen("horner_fired", at="In July", mark="fired"),
         card("horner:4", at="the man who", label="Christian Horner"),
         card("horner:6", at="According to", label="Red Bull Racing, 2025")]
P[62] = [clip("bangkok_night:2", 6, big="At the centre", cues={"big": "the centre"})]
P[63] = [count(47, cue="forty seven", prefix="$", suffix="B", kicker="Chalerm Yoovidhya & family", source="Forbes",
               color=RED, time=1.4),
         screen("forbes_thai", at="The richest family", mark="richest family")]
# ---------------------------------------------------------------- chapitre 7
P[64] = [title("The shadow", kicker="Chapter 7", drop=True)]
P[65] = [tl([2012, 2017, 2020, 2025, 2026], 2012, 2012, "Bangkok, September 2012", cues={"move": "In"}),
         clip("sportscar:0", 2, at="his grandson", label="Vorayuth “Boss” Yoovidhya"),
         clip("police:2", 0, at="was accused", big="Accused", cues={"big": "accused"}),
         clip("night_road:5", 4, at="The officer was killed.")]
P[66] = [words(["Never stood", "*trial.*"], cues=["never stood", "trial."], size=170),
         clip("plane:1", 25, at="He missed", label="Left the country"),
         news("Bangkok", "Prosecutors drop charges against Red Bull heir", "drop charges", date="2020",
              at="In twenty twenty,", cue="dropped"),
         clip("bangkok:4", 8, at="After the public", big="Case reopened", cues={"big": "reopened."})]
P[67] = [screen("prosecutors", mark="two former"),
         screen("khaosod_boss", at="Boss himself", tight=True)]
P[68] = [clip("bangkok_night:0", 8),
         words(["The law", "*and the very rich.*"], at="how differently", cues=["the law", "very rich."], size=140)]
# ---------------------------------------------------------------- fin
P[69] = [title("The original drink", kicker="Chapter 8"),
         clip("thai_market:2", 6, at="The little brown")]
P[70] = [screen("wiki_krating", mark="still cheap,"),
         {"bars": [{"label": "M-150", "value": 50, "text": "#1"},
                   {"label": "Krating Daeng", "value": 15, "text": "#3", "highlight": True}],
          "title": "Energy drinks in Thailand", "at": "But in its own", "cues": {"b0": "lost first", "b1": "years ago"},
          "note": "Market position, mid-2010s"}]
P[71] = [{"cols": [{"big": "A drink", "sub": "Thailand"}, {"big": "An empire", "sub": "Austria", "highlight": True}],
          "cues": {"c0": "stayed a drink.", "c1": "became an empire."}}]
P[72] = [words(["Not the taste."], cues=["taste."], size=160),
         words(["*A story.*"], at="It was a story.", cues=["story."], size=200, style="stamp"),
         words(["Wings.", "Danger.", "*Freedom.*"], at="Wings.", cues=["Wings.", "Danger.", "Freedom."], size=150),
         card("redbull_car:0", at="Sold in", label="A small silver can")]
P[73] = [clip("truck_night:4", 10, label="A tonic for truck drivers"),
         clip("ducks:4", 3, at="And the son", big="Half of it", cues={"big": "half of it."})]
P[74] = [count(14, cue="fourteen billion", suffix=" billion", kicker="Times a year", time=1.4),
         clip("party:4", 3, at="someone pays")]
P[75] = [owners(cues={"b1": "biggest share", "b2": "a family"}, title_txt="Who gets the biggest share"),
         clip("bangkok:5", 12, at="belongs to", big="Thailand", cues={"big": "Thailand."})]
P[76] = [words(["What hidden empire", "*should we cover next?*"], size=120, cues=["hidden empires", "brands"]),
         title("Subscribe", kicker="Hidden Empires", at="subscribe.")]

# ---- v2 : moins de cartes de texte de suite, plans trop longs coupes
P[14] = [P[14][0], P[14][1], clip("pills:0", 5, at="a German company", label="Toothpaste & cosmetics"),
         clip("bangkok_night:2", 2, at="He travelled", label="Always travelling")]
P[20] = P[20] + [clip("austria:4", 14, at="The last two", big="2% · Chalerm", cues={"big": "Chalerm."})]
P[24] = [clip("austria:4", 3, label="Fuschl am See"),
         clip("pills:2", 3, at="The formula", big="Made fizzy", cues={"big": "made fizzy."}),
         clip("thai_market:2", 8, at="The brown bottle", label="Goodbye, brown bottle"),
         card("redbull_car:0", at="tall,", label="The slim silver and blue can"),
         clip("bangkok:2", 12, at="The logo,", big="Two bulls · one sun", cues={"big": "yellow sun,"})]
P[25] = [clip("stock:2", 2, big="Market research", sub="went terribly", cues={"big": "market research"})]
P[26] = [clip("pills:1", 6, big="“Like medicine”", cues={"big": "medicine."})] + P[26][1:]
P[27] = [clip("night_road:5", 8, big="“There is no market for Red Bull.”", cues={"big": "no market"}),
         words(["*“But we will create one.”*"], at="But we will", cues=["create one."], size=130)]
P[29] = [P[29][0], clip("party:4", 5, at="This is not", big="Not a soda", cues={"big": "not a soda."})]
P[31] = [clip("bangkok:2", 10, big="No big TV ads", cues={"big": "no big TV"})] + P[31][1:] + \
        [clip("extreme:5", 40, at="drove around", label="Free drinks, on the spot")]
P[35] = [clip("pills:0", 4, big="Caffeine + taurine", cues={"big": "taurine."})] + P[35][1:]
P[45][2] = screen("yt_stratos", at="At the time,", mark="biggest live")
P[42][1] = clip("extreme:5", 20, at="a full production", big="A media company", cues={"big": "full production"})
P[57] = [owners(cues={"b0": "Mateschitz owned", "b1": "Yoovidhya family"}, title_txt="Remember the deal"),
         clip("bangkok_night:2", 12, at="And that last", big="2% · Chalerm", cues={"big": "Chalerm."})]
P[59] = [P[59][0], clip("austria:0", 12, at="Mateschitz died", big="October 2022", cues={"big": "October"}),
         P[59][2]]
P[60] = [clip("racecar:1", 1, big="Not the power", cues={"big": "power."})] + P[60][1:]
P[61] = P[61][:3] + [real("verstappen:3", at="According to", label="Red Bull Racing, 2025", move="push")]
P[67] = [P[67][0], clip("bangkok:2", 20, at="Boss himself", big="Still not back", cues={"big": "still not"})]
P[71] = [clip("bangkok:5", 20, big="A drink", cues={"big": "stayed a drink."}),
         clip("austria:4", 12, at="The Austrian", big="An empire", cues={"big": "empire."})]
P[72] = [clip("party:0", 20, big="Not the taste", cues={"big": "taste."})] + P[72][1:]
P[76] = [clip("bangkok_night:2", 20, big="Hidden empires", cues={"big": "hidden empires"}), P[76][1]]

P[19] = [P[19][0], clip("ducks:4", 10, at="the toothpaste", big="The deal", cues={"big": "made a deal."})]
P[61] = P[61] + [clip("racecar:3", 2, at="Mark Mateschitz,", label="Red Bull's owners")]

# ---- v3 : corrections apres revue
P[12][-1] = clip("truck_night:4", 6, at="And for them,")
P[52][-1] = card("leipzig:1", at="Each one", label="Two bulls on every badge")

# ---- v4 : corrections apres revue complete (coherence 51 %, images, pages vides, repetitions)
P[3] = [owners2(cues={"b0": "That family", "b1": "fifty one"}, title_txt="Red Bull GmbH"),
        clip("rural_thai:3", 4, at="And today,", big="Thailand's richest family", cues={"big": "richest family"})]
P[8] = [P[8][0], P[8][1], clip("rural_thai:5", 6, at="He learned")]
P[9] = [P[9][0], P[9][1], card("bangkok_thonglor:3", at="Nothing that", label="Bangkok")]
P[11] = [title("KRATING DAENG", kicker="1976", size=230, glow=True, drop=True),
         words(["In Thai:", "*Red Bull*"], at="In Thai,", cues=["Thai,", "red bull."], size=170)]
P[14] = [P[14][0], P[14][1], clip("stock:2", 10, at="a German company", label="Blendax · marketing director"),
         clip("plane:1", 15, at="He travelled", label="Always travelling")]
P[15] = [clip("plane:1", 28, big="Close to 40", cues={"big": "close to forty."}), P[15][1]]
P[17] = [clip("bangkok_night:0", 4, label="Asia"), P[17][1]]
P[19] = [P[19][0], clip("money:5", 2, at="the toothpaste", big="The deal", cues={"big": "made a deal."})]
P[20] = [P[20][0], P[20][1], P[20][2],
         words(["49% + 2%", "*= 51% Thai*"], at="The last two", cues=["last two", "Chalerm."], size=160)]
P[21] = [words(["Remember", "*that 2%.*"], cues=["Remember", "two percent."], size=170, style="stamp")]
P[22] = [clip("bangkok:0", 6, label="Chaleo · in the background"), P[22][1]]
P[24][-1] = clip("party:4", 10, at="The logo,", big="Two bulls · one sun", cues={"big": "yellow sun,"})
P[27] = [clip("campus:0", 6, big="“There is no market for Red Bull.”", cues={"big": "no market"}), P[27][1]]
P[28] = [P[28][0], P[28][1], clip("money:1", 6, at="And instead", big="Not cheap", cues={"big": "the opposite."})]
P[34] = [P[34][0], news("France", "France finally allows the original Red Bull", "original Red Bull",
                        date="1996 - 2008", at="And France", cue="twelve years.")]
P[42] = [P[42][0], P[42][1], clip("cliff:2", 8, at="and later,", label="Films · magazines · TV · YouTube")]
P[45] = [clip("parachute:3", 0, label="Red Bull Stratos"),
         {"cols": [{"big": "5", "sub": "years"}, {"big": "$20M", "sub": "budget"}],
          "at": "five years", "cues": {"c0": "five years", "c1": "twenty million"}},
         P[45][1], P[45][2]]
P[54] = [clip("party:2", 15, label="2025"),
         {"cols": [{"big": "14B", "sub": "cans"}, {"big": "178", "sub": "countries"}],
          "at": "In twenty twenty five,", "cues": {"c0": "fourteen billion", "c1": "seventy eight"}},
         P[54][2]]
P[56] = [P[56][0], clip("money:5", 8, at="The Austrian", big="The Austrian billionaire", cues={"big": "billionaire."})]
P[57] = [owners(cues={"b0": "Mateschitz owned", "b1": "Yoovidhya family", "b2": "last two"},
                title_txt="Remember the deal")]
P[58] = [words(["49% + 2%", "*= 51% Thai*"], cues=["Together,", "majority."], size=160)]
P[60] = [clip("money:1", 3, big="Not the power", cues={"big": "power."})] + P[60][1:]
P[61] = [real("rbr_car:2", label="A struggle for control", move="push"), P[61][1], P[61][2],
         real("verstappen:3", at="According to", label="Red Bull Racing, 2025", move="push"),
         card("verstappen:0", at="Mark Mateschitz,", label="Red Bull Racing")]
P[63] = [count(47, cue="forty seven", prefix="$", suffix="B", kicker="Chalerm Yoovidhya & family", source="Forbes",
               color=RED, time=1.4),
         news("Forbes", "Thailand's 50 Richest: the Yoovidhya family is No. 1", "No. 1", date="2026",
              at="The richest family", cue="richest family")]
P[71] = [clip("truck_night:0", 6, big="A drink", cues={"big": "stayed a drink."}),
         clip("stadium:1", 2, at="The Austrian", big="An empire", cues={"big": "empire."})]
P[75] = [owners2(cues={"b0": "biggest share", "b1": "a family"}, title_txt="Who gets the biggest share"),
         clip("bangkok:5", 12, at="belongs to", big="Thailand", cues={"big": "Thailand."})]
P[76] = [clip("earth_space:0", 10, big="Hidden empires", cues={"big": "hidden empires"}), P[76][1]]


PALETTE = [[1, [220, 40, 60]], [6, [40, 170, 120]], [14, [60, 110, 220]], [28, [235, 175, 40]],
           [33, [220, 40, 60]], [39, [60, 110, 220]], [55, [235, 175, 40]], [64, [150, 160, 185]],
           [69, [220, 40, 60]]]

MUSIC = [{"p": 1, "mood": "tense"}, {"p": 6, "mood": "calm"}, {"p": 14, "mood": "build"},
         {"p": 28, "mood": "peak"}, {"p": 33, "mood": "dark"}, {"p": 39, "mood": "build"},
         {"p": 43, "mood": "peak"}, {"p": 55, "mood": "tense"}, {"p": 64, "mood": "dark"},
         {"p": 69, "mood": "calm"}, {"p": 74, "mood": "build"}]

SHORTS = [
    {"key": "thai", "title": "Red Bull is secretly\\NThai", "from": 55, "to": 63},
    {"key": "origin", "title": "How a $500,000 deal\\Ncreated Red Bull", "from": 13, "to": 21},
    {"key": "banned", "title": "When France\\Nbanned Red Bull", "from": 33, "to": 40},
    {"key": "stratos", "title": "The most watched\\Nad in history", "from": 42, "to": 48},
]


def norm(w):
    return re.sub(r"[^a-z0-9$%]", "", w.lower())


def check(scenes, script):
    paras = [p.strip() for p in script.split("\n\n") if p.strip() and not p.startswith("#")]
    errs = []
    for sc in scenes:
        toks = [norm(w) for w in paras[sc["p"] - 1].split() if norm(w)]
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
            "title": "Red Bull Is Secretly Thai: The Hidden Empire Behind the Can",
            "titles": ["Red Bull Is Secretly Thai: The Hidden Empire Behind the Can",
                       "How a Thai Truck Driver Tonic Became Red Bull",
                       "The Thai Family That Secretly Owns Red Bull"],
            "description": ("Red Bull sold almost 14 billion cans in 2025. But the biggest share of the company "
                            "doesn't belong to an Austrian. It belongs to a family in Thailand, now the richest in "
                            "the country.\n\n"
                            "How a cheap tonic for Thai truck drivers, Krating Daeng, became one of the most powerful "
                            "brands on Earth: a jet-lagged toothpaste salesman, a $500,000 deal, the famous 2%, bans "
                            "in Europe, the Stratos space jump, Formula One, football clubs, a power struggle after "
                            "Dietrich Mateschitz's death, and the shadow over the Yoovidhya fortune."),
            "tags": ["Red Bull", "Krating Daeng", "Dietrich Mateschitz", "Chaleo Yoovidhya", "Chalerm Yoovidhya",
                     "Red Bull Stratos", "Red Bull Racing", "energy drinks", "business documentary",
                     "Thailand", "marketing", "Asian business"],
            "thumbnails": [
                {"style": "photo", "pick": "real:redbull_car:0", "dark": 0.45, "lines": [
                    {"text": "RED BULL", "x": 60, "y": 40, "size": 170, "color": [232, 36, 66]},
                    {"text": "IS SECRETLY", "x": 60, "y": 240, "size": 120},
                    {"text": "*THAI*", "x": 60, "y": 380, "size": 240}]}],
            "scenes": scenes}
    script = (HERE.parent.parent / "scripts" / "redbull.txt").read_text(encoding="utf-8")
    script = "\n".join(l for l in script.splitlines() if not l.startswith("#"))
    errs, n = check(scenes, script)
    print(f"{len(scenes)} paragraphes decoupes sur {n}, {sum(len(s['shots']) for s in scenes)} plans")
    for e in errs:
        print("  repere introuvable :", e)
    (HERE / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
