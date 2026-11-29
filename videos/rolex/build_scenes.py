"""Decoupage de la video Rolex. Lance : python videos/rolex/build_scenes.py"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
GREEN = [14, 146, 98]
GOLD = [214, 178, 104]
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


YEARS = [1881, 1905, 1908, 1919, 1926, 1931, 1945, 1960, 1970, 2026]

P = {}
# ------------------------------------------------------------------ accroche
P[1] = [real("datejust:2", big="1,000,000+ watches a year", cues={"big": "million watches"}, style="lower", move="push"),
        stat("foundation:1", 11, at="Over eleven", cue="eleven billion", prefix="CHF ", suffix="B+",
             kicker="Sales · 2025 (estimate)", sub="About 1/3 of the Swiss watch industry", side="right",
             source="Morgan Stanley / LuxeConsult estimates")]
P[2] = [words(["And yet, Rolex has", "*no owner.*"], cues=["yet", "no owner"], size=150)]
P[3] = [words(["No shareholders.", "No billionaire family.", "*No stock.*"],
              cues=["No shareholders.", "No billionaire", "No stock"], size=120)]
P[4] = [real("foundation:0", label="Geneva", move="push"),
        clip("clock:1", 2, at="And since then,", big="Answers to almost no one", cues={"big": "almost no one"})]
P[5] = [real("london1900:1", label="London"),
        clip("letters:2", 2, at="Why did he", big="Why give it away?", cues={"big": "give it all away"}),
        {"file": {"header": "SECURITY SERVICE · 1941", "lines": ["Subject: the founder of Rolex", "*???*"]},
         "at": "And what were", "cues": {"l0": "British spies", "l1": "Second World War"}}]
# ------------------------------------------------------------------ chapitre 1
P[6] = [title("The orphan", kicker="Chapter 1"),
        real("kulmbach:6", at="a small town", label="Kulmbach · Bavaria")]
P[7] = [profile("london1900:6", "Hans Wilsdorf", ["Born 1881 · Kulmbach, Germany", "Mother dies", "Then his father",
                                                "*An orphan at 12*"],
                kicker="The founder of Rolex", cues=["eighteen eighty one", "His mother", "Then his father",
                                                     "age of twelve"])]
P[8] = [clip("orphan:1", 1, label="Boarding school"),
        clip("orphan:1", 4, at="And he learned", big="Nobody would build his life for him", cues={"big": "nobody"},
             style="side")]
P[9] = [clip("watch_macro:2", 2, label="Learning the trade"),
        clip("clock:3", 3, at="and learned", big="From the inside", cues={"big": "from the inside"})]
P[10] = [tl(YEARS, 1881, 1905, "London", cues={"move": "nineteen oh three"}),
         real("hatton:3", at="Two years later,", label="Hatton Garden · London"),
         clip("watch_macro:2", 3, at="They called it", big="Wilsdorf & Davis", sub="London · 1905",
              cues={"big": "Wilsdorf and Davis."})]
P[11] = [real("pocketwatch:1", label="1905", big="A serious man: a pocket watch", cues={"big": "pocket watch"}),
         real("pocketwatch:3", at="Wristwatches", big="Fragile? Inaccurate? For women?", cues={"big": "fragile"},
              style="side"),
         real("datejust:1", at="Wilsdorf believed", big="The future: on the wrist", cues={"big": "on the wrist"})]
P[12] = [real("biel:0", label="Bienne · Switzerland", move="left"),
         real("pocketwatch:4", at="put them in cases,", move="push"),
         {"map": {"from": [-30, -45, 160, 65], "to": [-15, -40, 155, 62], "highlight": [
             "United Kingdom", "India", "Australia", "Canada", "South Africa", "New Zealand"], "move_time": 1.2},
          "at": "and sold them", "label": "The British Empire"}]
P[13] = [words(["Wilsdorf & Davis", "*Forgettable.*"], cues=["Wilsdorf and Davis", "remember"], size=150,
               style="stamp")]
P[14] = [clip("watch_wrist:2", 1, big="One short word", cues={"big": "one short word"}),
         real("datejust:6", at="Easy to say", big="Any language. A tiny dial.", cues={"big": "any language"},
              style="lower")]
P[15] = [real("omnibus:0", label="Horse-drawn bus · London", move="right"),
         real("london1900:1", at="riding through Cheapside", label="Cheapside · London", move="push"),
         quote("A good genie whispered in my ear: Rolex.", "Hans Wilsdorf", at="And in his words,", cue="good genie")]
P[16] = [title("ROLEX", kicker="1908", size=260, glow=True),
         clip("watch_macro:2", 6, at="And Wilsdorf understood", big="He understood legends",
              cues={"big": "understood legends"})]
P[17] = [words(["A name", "is not enough.", "*Proof.*"], cues=["name", "not enough", "proof"], size=140)]
P[18] = [real("datejust:2", big="1910", sub="First certified wristwatch in the world", cues={"big": "nineteen ten"},
              style="side"),
         real("kew:0", at="Four years later,", tag={"name": "Kew Observatory", "role": "England · 1914 · Class A"}),
         real("kew:3", at="Until then,", big="Only marine chronometers", cues={"big": "marine chronometers"}),
         clip("sea_waves:1", 3, at="the clocks", label="Guiding ships")]
P[19] = [clip("steam_train:2", 1, label="War · 1915"),
         {"cols": [{"big": "33%", "sub": "British tax on luxury imports", "highlight": True}],
          "at": "Britain put", "cues": {"c0": "one third"}},
         {"map": {"from": [-12, 40, 20, 58], "to": [2, 44, 12, 50], "highlight": ["Switzerland"], "move_time": 1.2},
          "at": "So Wilsdorf moved", "label": "Switzerland"},
         clip("geneva:0", 2, at="In nineteen nineteen,", label="Geneva · 1919"),
         real("foundation:2", at="And that is where", label="Rolex · Geneva", move="push")]
# ------------------------------------------------------------------ chapitre 2
P[20] = [title("The sea test", kicker="Chapter 2"),
         clip("sea_waves:2", 4, at="But wristwatches", big="Enemy no. 1: water", cues={"big": "Water."})]
P[21] = [tl(YEARS, 1919, 1926, "The Oyster", cues={"move": "nineteen twenty six"}),
         real("datejust:6", at="A sealed case,", label="Screwed crown · sealed case", move="push"),
         words(["The first", "*waterproof wristwatch*"], at="The first", cues=["first", "waterproof"], size=140)]
P[22] = [clip("sea_waves:2", 2, big="Survive the sea?", cues={"big": "survive the sea"}),
         clip("letters:4", 1, at="Wilsdorf found", label="A London typist")]
P[23] = [profile("gleitze:1", "Mercedes Gleitze", ["London typist", "Channel swim · Oct 1927",
                                                  "*8th attempt*", "First British woman to do it"],
                 kicker="Swimmer", cues=["Mercedes Gleitze", "October", "eighth attempt", "first British"]),
         clip("swimmer:3", 2, at="But another swimmer", big="People doubted her", cues={"big": "doubted her"})]
P[24] = [real("gleitze:2", label="The vindication swim", move="push"),
         clip("sea_waves:1", 20, at="And this time,", big="A gold Rolex Oyster", sub="tied on a ribbon around her neck",
              cues={"big": "gold Rolex Oyster"})]
P[25] = [real("channel:0", label="21 October 1927", move="left"),
         clip("sea_waves:1", 10, at="Reporters followed"),
         clip("swimmer:0", 2, at="After more than ten hours,", big="10+ hours in freezing water",
              cues={"big": "ten hours"}),
         real("channel:1", at="she had to", big="She had to give up", cues={"big": "give up"}, style="lower")]
P[26] = [words(["She failed.", "*The watch didn't.*"], cues=["She failed.", "watch didn't"], size=160),
         clip("clock:1", 2, at="It was still", big="Still running perfectly", cues={"big": "running perfectly"})]
P[27] = [clip("newspaper:1", 2, label="Daily Mail · 24 Nov 1927"),
         words(["The whole front page.", "*Daily Mail · 1927*"], at="A photo of Mercedes.",
               cues=["photo of Mercedes", "kept time"], size=130)]
P[28] = [real("gleitze:4", big="The first Rolex ambassador", cues={"big": "first ambassador"}, style="side"),
         clip("newspaper:1", 8, at="A swimmer who", big="A marketing machine", cues={"big": "marketing machine"})]
P[29] = [tl(YEARS, 1926, 1931, "Perpetual rotor", cues={"move": "nineteen thirty one"}),
         real("rotor:1", at="a small weight", big="It winds itself", cues={"big": "your wrist moves"}, style="side"),
         clip("clock:0", 2, at="Most automatic", label="Still used today")]
# ------------------------------------------------------------------ chapitre 3
P[30] = [title("The secret file", kicker="Chapter 3"),
         clip("barbed:2", 1, at="And this is where", big="It gets complicated", cues={"big": "complicated"})]
P[31] = [clip("barbed:4", 2, label="1939 - 1945"),
         real("pow:7", at="captured by", label="Allied prisoners of war", move="push")]
P[32] = [clip("letters:2", 4, label="Write to Rolex"),
         clip("letters:5", 1, at="You can pay", big="Pay after the war", cues={"big": "after the war"}),
         quote("You must not even think of settlement during the war.", "Hans Wilsdorf, letter to a prisoner",
               at="In his letters,", cue="not to even think")]
P[33] = [{"cols": [{"big": "3,000+", "sub": "watches sent into the camps"}],
          "cues": {"c0": "three thousand"}},
         real("pow:0", at="One of them", tag={"name": "Stalag Luft III", "role": "the camp of the Great Escape"}),
         {"cols": [{"big": "£15", "sub": "his bill after the war"},
                   {"big": "£66,000", "sub": "sold in 2007", "highlight": True}],
          "at": "After the war,", "cues": {"c0": "fifteen pounds", "c1": "sixty six thousand"}}]
P[34] = [real("pow:2", big="The hero story", cues={"big": "hero story"}, style="side")]
P[35] = [real("mi5:3", label="August 2025", big="A secret file", cues={"big": "secret file"}, style="lower")]
P[36] = [real("national_archives:1", label="The National Archives · London"),
         {"file": {"header": "MI5 · SECURITY SERVICE · 1941-1943",
                   "lines": ["Subject: Hans WILSDORF, Geneva", "*\"Most objectionable\"*",
                             "*\"Suspected of espionage\"*", "\"Strong Nazi sympathies\" - British consul"],
                   "stamp": "Suspected"},
          "at": "In them,", "cues": {"l0": "MI5", "l1": "most objectionable", "l2": "espionage",
                                    "l3": "strong Nazi", "stamp": "historian"}},
         screen("jpost_mi5", at="And one watch historian", mark="win favour")]
P[37] = [words(["Suspicions.", "*Not proof.*"], cues=["suspicions,", "not proof"], size=170),
         words(["Never charged."], at="Wilsdorf was never", cues=["never charged"], size=150, style="stamp"),
         screen("yahoo_mi5", at="Rolex said", mark="Swiss historian"),
         clip("archive:0", 2, at="It promised", big="Results to be published", cues={"big": "publish"})]
# ------------------------------------------------------------------ chapitre 4
P[38] = [title("No owner", kicker="Chapter 4"),
         real("foundation:3", at="And it explains", label="Geneva", move="push")]
P[39] = [tl(YEARS, 1926, 1945, "The foundation", cues={"move": "nineteen forty four"}),
         {"org": {"title": "1945 · Geneva", "top": "Hans Wilsdorf Foundation", "top_sub": "CHARITABLE FOUNDATION",
                  "kids": [{"label": "Rolex", "sub": "100% of the shares", "highlight": True}]},
          "at": "The next year,", "cues": {"top": "Hans Wilsdorf Foundation", "k0": "All of them"}}]
P[40] = [{"org": {"title": "Who owns Rolex today", "top": "Hans Wilsdorf Foundation",
                  "top_sub": "GENEVA · CHARITABLE FOUNDATION",
                  "kids": [{"label": "Rolex SA", "highlight": True}, {"label": "Tudor"}],
                  "none": ["Shareholders", "Quarterly results", "Public accounts"]},
          "cues": {"n0": "no shareholders", "n1": "three months", "n2": "publishes nothing"}},
         words(["Every number", "*= an estimate*"], at="Every number", cues=["Every number", "estimate"],
               size=150)]
P[41] = [clip("geneva:3", 1, label="Geneva", big="A charity", cues={"big": "charity"}),
         real("foundation:1", at="And because", big="Huge tax advantages", cues={"big": "tax advantages"}),
         words(["No corporate tax?", "*Never explained.*"], at="Many reports", cues=["corporate tax",
                                                                                    "never explained"], size=140)]
# ------------------------------------------------------------------ chapitre 5
P[42] = [title("The legend machine", kicker="Chapter 5"),
         clip("everest:5", 2, at="That job", big="It needed big stories", cues={"big": "Big ones."})]
P[43] = [clip("everest:1", 1, label="1953 · Mount Everest"),
         real("everest:7", at="Edmund Hillary", tag={"name": "Mount Everest", "role": "Hillary & Tenzing · first on the summit, 1953"}),
         clip("everest:5", 4, at="That same year,", big="Rolex Explorer · 1953", cues={"big": "Explorer."})]
P[44] = [real("trieste:0", label="Trieste · January 1960", move="push"),
         {"depth": {"to": 10916, "kicker": "Mariana Trench · 1960",
                    "mark": {"at": 8849, "label": "Height of Everest: 8,849 m"}, "sub": "The deepest point on Earth"},
          "at": "The deepest", "cues": {"count": "experimental Rolex"}},
         real("trieste:1", at="When the Trieste", tag={"name": "Trieste & USS Lewis", "role": "over the Mariana Trench, 1960"}),
         quote("Happy announce to you your watch as precise at 11,000 metres as on surface.", "Jacques Piccard · telegram, 1960",
               at="The watch, he said,", cue="as precise")]
P[45] = [real("rolex_sign:1", label="1960s · André Heiniger", move="push"),
         clip("success:0", 2, at="It stopped", big="Not the watch", cues={"big": "about the watch"}),
         real("wimbledon:4", at="It started", big="The people who wore it", cues={"big": "who wore it"}, style="lower"),
         words(["Explorers.", "Champions.", "*People who made it.*"], at="Explorers.", _alt=True,
               cues=["Explorers.", "Champions.", "made it"], size=130)]
P[46] = [clip("city_night:0", 2, big="Not to know the time", cues={"big": "know the time"}),
         real("submariner:1", at="You buy it", big="To show who you've become", cues={"big": "who you have become"})]
P[47] = [quote("Rolex is not in the watch business.", "André Heiniger (as reported)", cue="Rolex is not")]
P[48] = [words(["That idea", "*saved the company.*"], cues=["idea", "saved"], size=150)]
P[49] = [tl(YEARS, 1960, 1970, "The quartz crisis", cues={"move": "nineteen seventies"}),
         clip("quartz:2", 1, at="cheap quartz", label="Quartz watches · Japan"),
         {"cols": [{"big": "-2/3", "sub": "Swiss watchmaking jobs lost", "highlight": True}],
          "at": "The Swiss watch", "cues": {"c0": "two thirds"}}]
P[50] = [clip("clock:3", 2, big="Not selling time", sub="Quartz can't hurt you", cues={"big": "not really"}),
         real("datejust:4", at="Rolex kept", label="The same watches, year after year", move="push"),
         real("foundation:0", at="And it came out", big="Stronger", cues={"big": "stronger"})]
# ------------------------------------------------------------------ chapitre 6
P[51] = [title("The madness", kicker="Chapter 6")]
P[52] = [real("newman:2", label="Paul Newman & Joanne Woodward", move="push"),
         real("newman:1", at="a steel Rolex Daytona", label="Paul Newman · racing driver", move="push"),
         words(["\"Drive carefully", "*me\"*"], at="On the back,", cues=["Drive carefully", "me."], size=150),
         clip("race:4", 1, at="Years later,", big="Given away", sub="to James Cox", cues={"big": "gave it away"})]
P[53] = [screen("phillips_newman", mark="ten million dollars"),
         stat(None, 17.8, at="Twelve minutes later,", cue="seventeen point eight", prefix="$",
              suffix="M", dec=1, kicker="Paul Newman's Daytona · 2017", sub="Most expensive wristwatch at auction",
              side="left"),
         clip("race:3", 4, at="At the time,", big="A world record", cues={"big": "most expensive"})]
P[54] = [words(["Not a watch.", "*An investment.*"], cues=["not just a watch", "investment"], size=150)]
P[55] = [real("rolex_store:3", label="2020 - 2022", big="The craze", cues={"big": "craze exploded"}),
         words(["\"There is a", "*waiting list.\"*"], at="there is a", cues=["there is", "waiting list"], size=150),
         clip("phone_online:4", 1, at="Online,", big="Sold for far more", cues={"big": "far more"})]
P[56] = [clip("money:4", 2, big="On purpose?", cues={"big": "on purpose"}),
         quote("The scarcity of our products is not a strategy on our part.", "Rolex", at="In a rare",
               cue="scarcity"),
         real("rolex_sign:5", at="Since then,", big="Prices came down", cues={"big": "come down"}, style="lower"),
         real("datejust:7", at="But for the most", big="The lists never went away", cues={"big": "never fully"},
              style="lower")]
# ------------------------------------------------------------------ aujourd'hui
P[57] = [title("Today", kicker="2026")]
P[58] = [real("rolex_store:4", label="2023", big="Rolex buys a seller", cues={"big": "its own sellers"}),
         real("rolex_store:2", at="Bucherer,", big="Bucherer: 100+ shops", sub="selling Rolex since 1924",
              cues={"big": "hundred shops"}, style="side")]
P[59] = [real("gold:2", label="Its own gold foundry", move="push"),
         screen("rolex_bulle", at="And it is building", mark="huge new factory"),
         {"cols": [{"big": "CHF 1B", "sub": "investment"}, {"big": "2,000+", "sub": "jobs"},
                   {"big": "2029", "sub": "first opening", "highlight": True}],
          "at": "Around one billion", "cues": {"c0": "one billion", "c1": "two thousand jobs",
                                               "c2": "twenty twenty nine"}}]
P[60] = [{"cols": [{"big": "1.1M", "sub": "watches"}, {"big": "CHF 11B+", "sub": "sales", "highlight": True}],
          "title": "Rolex in 2025 · estimates", "cues": {"c0": "one point one million", "c1": "eleven billion"},
          "note": "Source: Morgan Stanley / LuxeConsult"}]
P[61] = [clip("money:1", 1, big="Prices keep rising", cues={"big": "prices keep rising"}),
         stat("submariner:1", 10000, at="the basic steel", cue="ten thousand dollars", prefix="$", suffix="+",
              kicker="Submariner · steel · USA", sub="For the first time · January 2026", side="right")]
# ------------------------------------------------------------------ fin
P[62] = [clip("watch_macro:2", 8, big="What is a Rolex, really?", cues={"big": "really"})]
P[63] = [clip("clock:0", 4, big="A machine.", cues={"big": "machine"}),
         words(["The real product:", "*the story.*"], at="But the real", cues=["real product", "story."], size=140),
         real("omnibus:0", at="A genie", label="A genie on a bus"),
         real("gleitze:2", at="A swimmer", label="A swimmer in a freezing sea"),
         real("trieste:0", at="A watch at", label="A watch at the bottom of the ocean"),
         real("newman:7", at="A movie star's", label="$17.8 million")]
P[64] = [words(["An orphan built it.", "A foundation owns it.", "*A secret file.*"],
               cues=["orphan", "foundation owns", "secret file"], size=120),
         real("foundation:2", at="whose name", label="Hans Wilsdorf Foundation", move="push")]
P[65] = [real("rolex_store:1", big="1,000,000+ buyers a year", cues={"big": "million people"}, move="push"),
         words(["Owners of", "*Rolex: 0*"], at="And not one", cues=["not one", "company."], size=170)]
P[66] = [real("foundation:1", big="Which empire next?", cues={"big": "comments"}),
         clip("clock:3", 0, at="And if you want", big="Subscribe", cues={"big": "subscribe"})]


PALETTE = [[1, GREEN], [6, [70, 90, 120]], [20, [40, 110, 150]], [30, [150, 40, 50]], [38, GREEN],
           [42, GOLD], [51, GOLD], [57, GREEN]]

MUSIC = [{"p": 1, "mood": "tense"}, {"p": 6, "mood": "calm"}, {"p": 17, "mood": "build"},
         {"p": 25, "mood": "peak"}, {"p": 30, "mood": "dark"}, {"p": 38, "mood": "calm"},
         {"p": 42, "mood": "build"}, {"p": 44, "mood": "peak"}, {"p": 49, "mood": "tense"},
         {"p": 51, "mood": "peak"}, {"p": 57, "mood": "build"}, {"p": 62, "mood": "calm"}]

SHORTS = [
    {"key": "owner", "title": "Rolex has\\Nno owner", "from": 38, "to": 42},
    {"key": "swim", "title": "The swim that\\Nmade Rolex", "from": 21, "to": 28},
    {"key": "file", "title": "Rolex founder's\\Nsecret MI5 file", "from": 30, "to": 37},
    {"key": "newman", "title": "The $17.8M\\NRolex", "from": 51, "to": 56},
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
            "theme": {"accent": GREEN, "gold": GOLD, "bg": [7, 13, 11],
                      "glows": [[12, 70, 48], [70, 54, 18], [10, 44, 40]]},
            "title": "Rolex Has No Owner: The Hidden Empire Behind the Crown",
            "titles": ["Rolex Has No Owner: The Hidden Empire Behind the Crown",
                       "The Orphan Who Built Rolex (and Gave It All Away)",
                       "Rolex's Secret: No Owner, No Shareholders, One Hidden File"],
            "description": ("Rolex sells more than a million watches a year, an estimated 11 billion Swiss francs. "
                            "And yet the company has no owner: no shareholders, no billionaire family, no stock you "
                            "can buy.\n\n"
                            "How a German orphan in London built the most famous watch brand on Earth: a name "
                            "whispered by a 'genie' on a horse-drawn bus, a swimmer in the freezing English Channel, "
                            "watches sent to prisoners of war, a secret MI5 file revealed in 2025, a foundation that "
                            "owns everything, the bottom of the Mariana Trench, the quartz crisis, Paul Newman's "
                            "$17.8 million Daytona, waiting lists, Bucherer and the new factory in Bulle.\n\n"
                            "All Rolex figures are analyst estimates (Morgan Stanley / LuxeConsult): Rolex does not "
                            "publish its results. The MI5 documents describe suspicions, not proof; Rolex has "
                            "commissioned a historian to investigate."),
            "tags": ["Rolex", "Hans Wilsdorf", "Hans Wilsdorf Foundation", "Mercedes Gleitze", "Rolex Oyster",
                     "Rolex history", "Paul Newman Daytona", "Submariner", "Swiss watches", "luxury watches",
                     "business documentary", "MI5"],
            "thumbnails": [
                {"style": "photo", "pick": "real:foundation:2", "dark": 0.5, "lines": [
                    {"text": "ROLEX", "x": 60, "y": 40, "size": 190, "color": GOLD},
                    {"text": "HAS NO", "x": 60, "y": 260, "size": 140},
                    {"text": "*OWNER*", "x": 60, "y": 420, "size": 220}]}],
            "scenes": scenes}
    script = (HERE.parent.parent / "scripts" / "rolex.txt").read_text(encoding="utf-8")
    script = "\n".join(l for l in script.splitlines() if not l.startswith("#"))
    errs, n = check(scenes, script)
    print(f"{len(scenes)} paragraphes decoupes sur {n}, {sum(len(s['shots']) for s in scenes)} plans")
    for e in errs:
        print("  repere introuvable :", e)
    (HERE / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
