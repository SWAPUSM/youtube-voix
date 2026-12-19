"""Decoupage de la video Amancio Ortega. Lance : python videos/ortega/build_scenes.py"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
RED = [214, 178, 120]   # beige sable (accent)
GOLD = [255, 212, 0]
WHITE = [240, 236, 228]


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





YEARS = [1936, 1950, 1963, 1975, 1985, 1999, 2001, 2015, 2026]

P = {}
# ------------------------------------------------------------------ accroche
P[1] = [clip("newspaper:2", 1, big="No photo. Until 1999.", cues={"big": "nineteen ninety nine"}),
        words(["Did he even", "*exist?*"], at="Some people even", cues=["Some people even", "doubted he existed"], size=150)]
P[2] = [clip("racks:1", 1, big="You may be wearing his clothes", cues={"big": "wearing his clothes"})]
P[3] = [real("zara2:4", big="He built Zara", cues={"big": "He built Zara"}),
        clip("stock:0", 1, at="He became, for", big="Richest man on Earth", cues={"big": "richest man on Earth"}),
        hero(200, "more than two hundred buildings", at="And today, while", pick="miami:3", suffix="+",
             kicker="Buildings he owns", sub="around the world")]
P[4] = [clip("street:4", 1, big="Who is he?", cues={"big": "So who is he"}),
        real("busdongo:1", at="How does a", big="Left school at 14", cues={"big": "left school at fourteen"}, style="lower"),
        clip("camera:0", 1, at="And why did", big="Hiding from the cameras", cues={"big": "hiding from the cameras"})]
P[5] = [chapter("Amancio Ortega", "The hidden story of", pick="zara_city:0")]
# ------------------------------------------------------------------ chapitre 1
P[6] = [chapter("The shirt shop", "Chapter 1", pick="coruna_old:1")]
P[7] = [tl(YEARS, 1936, 1936, "March 1936", cues={"move": "March nineteen thirty six"}),
        real("busdongo:1", at="in Busdongo, a", label="Busdongo de Arbas station · León, Spain", move="push"),
        clip("train:0", 1, at="His father worked", big="His father: a railway worker", cues={"big": "worked on the railways"})]
P[8] = [real("train:0", label="Steam trains of Spain", move="left"),
        real("coruna_old:0", at="And in the end", label="A Coruña, Galicia", move="push")]
P[9] = [words(["At 14,", "*he left school.*"], cues=["Money was tight", "Amancio left school"], size=150)]
P[10] = [real("coruna2:4", big="Delivery boy at Gala", cues={"big": "shirt shop called Gala"}, style="lower"),
         clip("racks:0", 1, at="He carried packages", big="He watched", cues={"big": "he watched"}),
         clip("fabric:0", 1, at="How the fabric", big="What sold. What didn't.", cues={"big": "what they left on the shelf"})]
P[11] = [words(["Remember", "*that shop.*"], cues=["Remember that shop"], size=150),
         real("coruna2:0", at="Because one day", big="200 meters away", cues={"big": "two hundred meters"}, style="lower")]
P[12] = [real("fabric:1", big="La Maja", cues={"big": "called La Maja"}, style="lower"),
         words(["Antonio", "*and Josefa*"], at="His brother Antonio", cues=["His brother Antonio", "his sister Josefa"], size=130)]
P[13] = [words(["*Rosalía Mera*"], cues=["Rosalía Mera"], size=170, style="stamp")]
P[14] = [clip("sewing:1", 1, big="His wife. His partner.", cues={"big": "his partner in everything"})]
P[15] = [tl(YEARS, 1950, 1963, "1966", cues={"move": "nineteen sixty six"}),
         words(["One of the richest", "*women in Spain*"], at="But Rosalía kept", cues=["kept her shares", "richest women in Spain"], size=130)]
# ------------------------------------------------------------------ chapitre 2
P[16] = [chapter("The bathrobe", "Chapter 2", pick="fabric:2"),
         real("fabric:0", at="Quilted bathrobes", big="Quilted bathrobes", cues={"big": "Quilted bathrobes"}),
         words(["Beautiful.", "*Too expensive.*"], at="And expensive", cues=["And expensive", "Too expensive"], size=150)]
P[17] = [clip("fabric:1", 1, big="They cut it open", cues={"big": "cut it open"})]
P[18] = [clip("sewing:2", 1, big="Every seam", cues={"big": "every seam"}),
         words(["Same thing.", "*Much less.*"], at="And they asked", cues=["the same thing", "for much less"], size=150)]
P[19] = [words(["*Yes.*"], cues=["The answer was yes"], size=220, style="stamp")]
P[20] = [tl(YEARS, 1950, 1963, "1963", cues={"move": "nineteen sixty three"}),
         words(["*GOA*"], at="He called it", cues=["He called it GOA"], size=230, style="stamp")]
P[21] = [words(["Amancio Ortega Gaona", "*→ G.O.A.*"], cues=["initials, backwards", "Amancio Ortega Gaona"], size=120)]
P[22] = [real("singer:2", big="Bathrobes and dresses", cues={"big": "bathrobes and dresses"}),
         real("tailor:1", at="And soon, Amancio", big="Thousands of seamstresses", cues={"big": "thousands of women"})]
P[23] = [clip("truck:4", 1, big="Shops all over Spain", cues={"big": "shops all over Spain"}),
         words(["Make it fast.", "*Make it cheap.*"], at="Do not wait", cues=["Make what people want, fast", "price they can pay"], size=140)]
P[24] = [clip("shop:3", 1, big="No control", cues={"big": "did not control"})]
P[25] = [words(["Sell directly", "*to the customer.*"], cues=["sell directly", "to the customer"], size=140)]
# ------------------------------------------------------------------ chapitre 3
P[26] = [tl(YEARS, 1963, 1975, "May 1975", cues={"move": "May nineteen seventy five"}),
         real("coruna2:1", at="Juan Flórez Street", label="A Coruña · the first store opened on Juan Flórez Street", move="push")]
P[27] = [words(["*ZORBA*"], cues=["call it Zorba"], size=230, style="stamp"),
         words(["After", "*Zorba the Greek*"], at="After the famous", cues=["After the famous film", "Zorba the Greek"], size=130)]
P[28] = [words(["Name", "*already taken.*"], cues=["already had that name"], size=150)]
P[29] = [words(["ZORBA", "*→ ZARA*"], cues=["rearranged the letters"], size=180, style="stamp"),
         real("zara2:4", at="And Zorba became", big="Zara", cues={"big": "Zorba became Zara"})]
P[30] = [chapter("Speed", "Chapter 3", pick="zara2:2"),
         clip("shop:2", 1, at="Zara sold copies", big="Fashion at ordinary prices", cues={"big": "ordinary people could afford"})]
P[31] = [words(["*Speed.*"], cues=["Speed"], size=230, style="stamp")]
P[32] = [hero(48, "forty eight hours", pick="clips:truck:2", suffix="h", kicker="Max time for a store order"),
         clip("warehouse:0", 1, at="Stores received new", big="New clothes twice a week", cues={"big": "twice a week"}),
         clip("racks:1", 1, at="When a style", big="Sold out = gone", cues={"big": "gone for good"})]
P[33] = [words(["Rivals: months.", "*Zara: weeks.*"], cues=["many months in advance", "in a few weeks"], size=140)]
P[34] = [clip("shop:0", 1, big="Buy it now", cues={"big": "buy it now"}),
         words(["Next week,", "*it's gone.*"], at="Because next week", cues=["Because next week", "will not be here"], size=150)]
P[35] = [clip("sewing:3", 1, big="Production close to home", cues={"big": "close to home"})]
P[36] = [hf("model_flow", {"title": "Where the clothes were made (2011)", "labels": ["Spain", "Portugal", "Morocco"],
                           "icons": ["store", "store", "store"], "chips": ["Close to the stores", "Hours by truck", "About half of all clothes"]},
            cues={"top": "about half", "k0": "made in Spain", "k1": "Portugal", "k2": "and Morocco"},
            sfx=[["pop", "k0", 0.8], ["pop", "k1", 0.9], ["pop", "k2", 1.0]]),
         clip("truck:0", 1, at="A truck could", big="Stores in days", cues={"big": "stores in days"})]
P[37] = [words(["Costs more.", "*Reacts faster.*"], cues=["cost more per shirt", "react in weeks"], size=150),
         clip("warehouse:2", 1, at="And it was", big="No mountains of unsold clothes", cues={"big": "mountains of clothes"})]
P[38] = [tl(YEARS, 1975, 1985, "1985", cues={"move": "nineteen eighty five"}),
         words(["*Inditex*"], at="Inditex", cues=["Inditex"], size=210, style="stamp")]
P[39] = [real("arteixo:6", big="Still in Arteixo", cues={"big": "still in Arteixo"}),
         real("coruna_old:1", at="A few kilometers", label="A Coruña", move="left")]
P[40] = [real("porto:1", big="1988: first store abroad", cues={"big": "first store outside Spain"}, move="push"),
         real("nyc2:0", at="The next year", big="New York", cues={"big": "New York"}),
         real("paris:1", at="Then Paris", big="Paris", cues={"big": "Then Paris"})]
P[41] = [real("zara_city:2", big="The man behind it was vanishing", cues={"big": "was vanishing"})]
# ------------------------------------------------------------------ chapitre 4
P[42] = [chapter("The man with no face", "Chapter 4", pick="coruna2:2")]
P[43] = [words(["He refused", "*to be seen.*"], cues=["refused to be seen"], size=160)]
P[44] = [words(["No interviews.", "No TV.", "*No red carpet.*"], cues=["No interviews", "No television", "red carpet"], size=130)]
P[45] = [clip("newspaper:0", 1, big="Almost no picture", cues={"big": "almost no picture"}),
         words(["*\"Armando\"*"], at="Some articles even", cues=["called him Armando"], size=180, style="stamp")]
P[46] = [clip("street:5", 1, big="Did he exist?", cues={"big": "existed at all"})]
P[47] = [real("zara2:1", big="One of Europe's biggest companies", cues={"big": "biggest companies in Europe"}),
         clip("street:1", 1, at="And almost nobody", big="Unrecognized", cues={"big": "recognize him on the street"})]
P[48] = [words(["A shy man.", "*Work in peace.*"], cues=["describe a shy man", "work in peace"], size=150),
         real("coruna2:3", at="and walk around", label="A Coruña", move="push")]
P[49] = [tl(YEARS, 1985, 1999, "1999", cues={"move": "nineteen ninety nine"}),
         words(["No", "*choice.*"], at="he had no", cues=["had no choice"], size=180)]
P[50] = [real("bolsa:1", label="Madrid Stock Exchange", move="push"),
         clip("camera:2", 1, at="And investors want", big="Investors want a face", cues={"big": "see the man"})]
P[51] = [words(["First official photo:", "*the 1999 annual report*"], cues=["annual report", "official photo of its founder"], size=130)]
P[52] = [clip("camera:5", 1, big="Age 63: a face, at last", cues={"big": "finally discovered his face"}),
         words(["A normal", "*looking man.*"], at="A normal looking", cues=["A normal looking man", "without a second look"], size=150)]
P[53] = [tl(YEARS, 1999, 2001, "May 2001", cues={"move": "May two thousand one"}),
         real("bolsa:5", at="About a quarter", big="About 26% sold", cues={"big": "About a quarter"}),
         words(["Richest man", "*in Spain.*"], at="And with that", cues=["former delivery boy", "richest man in Spain"], size=140)]
P[54] = [clip("city:0", 1, big="Only the beginning", cues={"big": "only the beginning"})]
P[55] = [words(["2011: steps down.", "*2022: Marta.*"], cues=["two thousand eleven", "his daughter Marta"], size=130)]
P[56] = [words(["He never sold", "*his shares.*"], cues=["never sold his shares"], size=150)]
P[57] = [real("brands2:3", big="Massimo Dutti", cues={"big": "Massimo Dutti"}),
         real("brands:0", at="Bershka", big="Bershka", cues={"big": "Bershka"}),
         real("zara_city:0", at="One brand after", big="One brand after another", cues={"big": "One brand after another"})]
P[58] = [tl(YEARS, 2001, 2015, "Oct. 23, 2015", cues={"move": "October twenty third"})]
P[59] = [clip("stock:0", 1, big="Record share price", cues={"big": "hit a record"}),
         hero(80, "eighty billion dollars", at="And for a", pick="clips:building:4", prefix="$", suffix="B", kicker="Ortega's fortune", sub="Forbes, Oct. 23, 2015")]
P[60] = [words(["More than", "*Bill Gates.*"], cues=["More than Bill Gates"], size=160, style="stamp")]
P[61] = [screen("fortune_gates", mark="richest person on the planet"),
         words(["Richest on Earth.", "*Zero interviews.*"], at="Without one interview", cues=["Without one interview"], size=130)]
# ------------------------------------------------------------------ chapitre 5
P[62] = [clip("city:2", 1, big="The turn nobody sees", cues={"big": "most people never see"})]
P[63] = [words(["Not", "*Zara.*"], cues=["not Zara itself"], size=200)]
P[64] = [chapter("The landlord", "Chapter 5", pick="picasso:0")]
P[65] = [clip("money:3", 1, big="The numbers today", cues={"big": "numbers today"})]
P[66] = [hero(39.9, "almost forty billion euros", pick="zara2:3", prefix="€", suffix="B", dec=1,
              kicker="Inditex sales", sub="last financial year"),
         words(["5,460 stores.", "*8 brands.*"], at="More than five", cues=["five thousand four hundred stores", "Eight brands"], size=140)]
P[67] = [hero(59, "fifty nine percent", pick="zara2:0", suffix="%", kicker="Ortega's stake in Inditex")]
P[68] = [clip("money:2", 1, big="A dividend", cues={"big": "A dividend"})]
P[69] = [hero(3.2, "three point two billion euros", pick="euros:0", prefix="€", suffix="B", dec=1,
              kicker="His dividend this year")]
P[70] = [screen("naira_div", mark="Three point two billion"),
         words(["In one year.", "*Without selling a share.*"], at="In one year", cues=["In one year", "single share"], size=130)]
P[71] = [hero(9, "almost nine million euros", pick="coins:4", prefix="€", suffix="M", kicker="Every single day")]
P[72] = [clip("money:0", 1, big="So what does he do with it?", cues={"big": "all that money"})]
P[73] = [words(["He buys", "*buildings.*"], cues=["He buys buildings"], size=180, style="stamp")]
P[74] = [real("office:0", big="Pontegadea", cues={"big": "called Pontegadea"}),
         clip("building:0", 1, at="Office towers", big="Towers. Hotels. Streets.", cues={"big": "Office towers"})]
P[75] = [real("picasso:0", label="Madrid · Torre Picasso", move="push"),
         real("london:0", at="In London", label="London", move="left"),
         real("miami:0", at="In Miami", label="Miami", move="push"),
         real("nyc:1", at="In New York", label="New York", move="right"),
         real("seoul:0", at="In Seoul", label="Seoul", move="push")]
P[76] = [hero(3, "more than three billion dollars", pick="clips:building:2", prefix="$", suffix="B+", kicker="Spent on buildings in 2025", sub="8 countries")]
P[77] = [real("vancouver:5", label="Vancouver", move="push"),
         words(["Rented to", "*Amazon.*"], at="A giant office", cues=["giant office complex", "rented to Amazon"], size=150)]
P[78] = [hero(850, "eight hundred and fifty million dollars", pick="clips:building:1", prefix="$", suffix="M", kicker="Paid for one building"),
         words(["*In cash.*"], at="In cash", cues=["In cash"], size=200, style="stamp")]
P[79] = [clip("city:5", 1, big="The most surprising number", cues={"big": "most surprising number"})]
P[80] = [{"cols": [{"big": "216", "sub": "properties bought"}, {"big": "10", "sub": "sold", "highlight": True}],
          "cues": {"c0": "two hundred and sixteen properties", "c1": "sold just ten"}}]
P[81] = [words(["He doesn't flip.", "*He keeps.*"], cues=["does not flip buildings", "He keeps them"], size=150)]
P[82] = [clip("building:5", 1, big="Rent, every year", cues={"big": "year after year"}),
         words(["Taxes saved:", "*hundreds of millions*"], at="And according to", cues=["according to Forbes", "hundreds of millions"], size=130)]
P[83] = [screen("trd_landlord", mark="Forbes looked at all of it"),
         hero(25, "around twenty five billion dollars", at="And it found", pick="miami:7", prefix="$", suffix="B",
              kicker="Real estate portfolio", sub="Forbes, April 2026"),
         words(["200+ buildings.", "*13 countries.*"], at="More than two", cues=["two hundred buildings", "thirteen countries"], size=140)]
P[84] = [words(["The richest", "*real estate owner on Earth*"], cues=["richest real estate owner"], size=130)]
P[85] = [real("seoul:1", big="Bigger than any property king", cues={"big": "Bigger than any property king"})]
P[86] = [clip("street:0", 1, big="Few know his name", cues={"big": "know his name"})]
P[87] = [hero(140, "more than one hundred and forty billion dollars", pick="london:1", prefix="$", suffix="B+",
              kicker="His total fortune", sub="Forbes estimate")]
P[88] = [words(["About €300M", "*for cancer machines*"], cues=["three hundred million euros", "cancer machines"], size=140),
         words(["Praised by many.", "*Criticized by some.*"], at="A gift that", cues=["praised by many", "criticized by some"], size=130)]
P[89] = [clip("sea:0", 1, big="Let's put it together", cues={"big": "put it together"})]
P[90] = [real("singer:0", big="Left school at 14", cues={"big": "left school at fourteen"})]
P[91] = [real("singer:2", big="A bathrobe, cut open", cues={"big": "cut open at home"})]
P[92] = [words(["Almost", "*Zorba.*"], cues=["almost called Zorba"], size=180, style="stamp")]
P[93] = [real("zara:2", big="Invisible", cues={"big": "stayed invisible"})]
P[94] = [real("brands2:2", big="He dressed the planet", cues={"big": "dressed the planet"}),
         real("miami:1", at="Then, quietly", big="Then he started buying it", cues={"big": "started buying it"})]
P[95] = [clip("sea:1", 1, big="Which billionaire next?", cues={"big": "comments"})]
P[96] = [clip("city:0", 2, big="Subscribe", cues={"big": "subscribe"})]


PALETTE = [[1, WHITE], [6, RED], [16, [200, 170, 120]], [26, WHITE], [30, GOLD], [42, [170, 170, 170]],
           [54, GOLD], [62, RED], [89, WHITE]]

MUSIC = [{"p": 1, "mood": "calm"}, {"p": 4, "mood": "tense"}, {"p": 6, "mood": "calm"}, {"p": 16, "mood": "build"},
         {"p": 26, "mood": "build"}, {"p": 30, "mood": "peak"}, {"p": 38, "mood": "build"}, {"p": 42, "mood": "dark"},
         {"p": 49, "mood": "tense"}, {"p": 53, "mood": "build"}, {"p": 58, "mood": "peak"}, {"p": 62, "mood": "tense"},
         {"p": 66, "mood": "build"}, {"p": 73, "mood": "peak"}, {"p": 79, "mood": "tense"}, {"p": 83, "mood": "peak"},
         {"p": 89, "mood": "calm"}]

SHORTS = [
    {"key": "faceless", "title": "The billionaire\\Nnobody had seen", "from": 42, "to": 53, "cover": "real:coruna2:2",
     "hook_line": "No *photo* until 1999",
     "hook": "Until nineteen ninety nine, no newspaper had ever published a photo of the man who built Zara. "
             "Some people even doubted he existed."},
    {"key": "bathrobe", "title": "Zara started\\Nwith a bathrobe", "from": 16, "to": 29, "cover": "real:singer:2",
     "hook_line": "One *bathrobe*",
     "hook": "Zara started with a bathrobe. The founder and his wife cut one open at home, to make it for much less."},
    {"key": "richest", "title": "Richest man on Earth\\Nfor a few hours", "from": 58, "to": 71, "cover": "real:zara_city:0",
     "hook_line": "Richest for *hours*",
     "hook": "For a few hours in twenty fifteen, the founder of Zara was the richest man on Earth. "
             "And today, Zara pays him about three point two billion euros a year."},
    {"key": "landlord", "title": "Zara's founder\\Nbuys buildings", "from": 72, "to": 86, "cover": "real:picasso:0",
     "hook_line": "*216* buildings",
     "hook": "The founder of Zara has bought about two hundred and sixteen buildings. And he has sold just ten."},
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
            "theme": {"accent": RED, "gold": GOLD, "bg": [10, 6, 6],
                      "glows": [[110, 20, 20], [80, 66, 12], [50, 14, 14]]},
            "title": "The Invisible Billionaire Behind Zara",
            "titles": ["The Invisible Billionaire Behind Zara",
                       "The Zara Founder Nobody Had Ever Seen",
                       "Zara's Founder Is Secretly the World's Biggest Landlord"],
            "description": ("Until 1999, no newspaper had ever published a photo of Amancio Ortega. Yet he built Zara, "
                            "became for a few hours the richest man on Earth, and quietly turned his fortune into the "
                            "world's biggest private real estate empire.\n\n"
                            "The hidden story of Amancio Ortega: the delivery boy at the Gala shirt shop, the quilted "
                            "bathrobe he and Rosalía Mera cut open, GOA, the store that was almost called Zorba, Zara's "
                            "obsession with speed, the man with no face, the 2001 IPO, October 23, 2015, the €3.2 billion "
                            "dividend and Pontegadea's 200+ buildings.\n\n"
                            "Figures: Inditex FY2025 results, Forbes (March and April 2026), Fortune, The Real Deal, "
                            "ARA, El Español. The Zorba story is how it is usually told."),
            "tags": ["Amancio Ortega", "Zara", "Inditex", "Rosalía Mera", "Pontegadea", "fast fashion",
                     "billionaire", "richest man", "Spain", "business documentary", "real estate"],
            "thumbnails": [],
            "scenes": scenes}
    script = (HERE.parent.parent / "scripts" / "ortega.txt").read_text(encoding="utf-8")
    script = "\n".join(l for l in script.splitlines() if not l.startswith("#"))
    errs, n = check(scenes, script)
    print(f"{len(scenes)} paragraphes decoupes sur {n}, {sum(len(s['shots']) for s in scenes)} plans")
    for e in errs:
        print("  repere introuvable :", e)
    (HERE / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
