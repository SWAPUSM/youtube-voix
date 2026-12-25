"""Decoupage de la video LEGO. Lance : python videos/ortega/build_scenes.py"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent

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





RED = [228, 40, 32]      # rouge LEGO (accent)
YEARS = [1891, 1916, 1932, 1942, 1958, 1998, 2004, 2014, 2025]

P = {}
# ------------------------------------------------------------------ accroche
P[1] = [clip("blocks:5", 1, big="2003", cues={"big": "In two thousand three"}),
        real("store:1", at="was losing money", big="Losing money on every box", cues={"big": "very boxes it sold"}),
        words(["Nobody", "*knew.*"], at="And nobody inside", cues=["And nobody inside", "the company knew"], size=170)]
P[2] = [hero(800, "eight hundred million dollars", pick="clips:money:0", prefix="$", suffix="M", kicker="LEGO's debt", sub="2003"),
        clip("storm:1", 1, at="And the people", big="A question nobody dared ask", cues={"big": "no one had dared"})]
P[3] = [words(["The end", "*of LEGO?*"], cues=["Was this the end", "of LEGO"], size=170, style="stamp")]
P[4] = [hero(13, "thirteen billion dollars", pick="campus:0", prefix="$", suffix="B", kicker="LEGO revenue", sub="2025, a record"),
        real("legohouse:0", at="It is the", big="Biggest toy maker on Earth", cues={"big": "biggest toy maker on the planet"})]
P[5] = [clip("fire:3", 1, big="Two fires", cues={"big": "two fires"}),
        clip("storm:0", 1, at="Who nearly destroyed", big="Who nearly destroyed it?", cues={"big": "Who nearly destroyed it"}),
        words(["Who", "*saved it?*"], at="And who saved", cues=["And who saved it"], size=170)]
P[6] = [chapter("LEGO", "The hidden story of", pick="legohouse:2")]
# ------------------------------------------------------------------ chapitre 1
P[7] = [chapter("The carpenter", "Chapter 1", pick="billund:1")]
P[8] = [profile("ole_pt:0", "Ole Kirk Christiansen", ["Born April 7, 1891", "Jutland, Denmark", "10th child of a poor family"],
                kicker="The founder", cues=["eighteen ninety one", "Jutland", "tenth child"]),
        real("jutland:0", at="He was the tenth", label="Danish farmland · painting by J. T. Lundbye, 1843", move="left")]
P[9] = [tl(YEARS, 1891, 1916, "1916", cues={"move": "In nineteen sixteen"}),
        real("billund:0", at="Billund, a tiny", label="Billund, Denmark", move="push"),
        clip("carpenter:0", 1, at="He made doors", big="Doors. Ladders. Ironing boards.", cues={"big": "stepladders and ironing boards"})]
P[10] = [words(["1924.", "*Disaster.*"], cues=["nineteen twenty four", "disaster"], size=170, style="stamp")]
P[11] = [clip("carpenter:3", 1, big="Wood shavings", cues={"big": "playing with wood shavings"}),
         clip("fire:0", 1, at="A fire started", big="Fire", cues={"big": "A fire started"}),
         clip("fire:4", 1, at="And in a", big="Workshop and home: gone", cues={"big": "family home were gone"})]
P[12] = [words(["He built", "*again.*"], cues=["Ole did not give up", "He built again"], size=170)]
P[13] = [clip("snow:0", 1, big="The Great Depression", cues={"big": "the Great Depression hit"}),
         words(["No money.", "*No furniture.*"], at="The farmers had", cues=["The farmers had no money", "buying furniture anymore"], size=140)]
P[14] = [clip("carpenter:2", 1, big="An idea", cues={"big": "he had an idea"}),
         words(["A small gift", "*for children*"], at="If people could", cues=["could still afford", "for their children"], size=140)]
P[15] = [tl(YEARS, 1916, 1932, "1932", cues={"move": "In nineteen thirty two"}),
         real("woodtoys:0", at="Little cars", label="Wooden toy cars", move="push"),
         real("woodtoys:2", at="and a wooden duck", big="The wooden duck", cues={"big": "a wooden duck"})]
# ------------------------------------------------------------------ le canard
P[16] = [words(["Obsessed", "*with quality*"], cues=["obsessed with quality"], size=150)]
P[17] = [clip("varnish:1", 1, big="3 coats of varnish", cues={"big": "three coats of varnish"}),
         words(["He used", "*only two.*"], at="he had used", cues=["he had used only two"], size=170)]
P[18] = [words(["Not", "*impressed.*"], cues=["Ole was not impressed"], size=170),
         clip("train:0", 1, at="He ordered his", big="Back to the station", cues={"big": "go back to the train station"}),
         clip("snow:1", 1, at="Alone. Through the", big="Alone. All night.", cues={"big": "Through the night"})]
P[19] = [clip("carpenter:5", 1, big="A lesson for life", cues={"big": "rest of his life"}),
         words(["Only the best", "*is good enough.*"], at="Only the best", cues=["Only the best", "is good enough"], size=140, style="stamp")]
P[20] = [words(["One day, LEGO", "*would forget it.*"], cues=["Keep that sentence in mind", "LEGO would forget it"], size=130)]
# ------------------------------------------------------------------ le nom
P[21] = [real("billund:3", big="A name", cues={"big": "needed a name"}, style="lower")]
P[22] = [words(["The prize:", "*homemade wine*"], cues=["organized a competition", "his own homemade wine"], size=150)]
P[23] = [words(["The winner:", "*Ole himself.*"], cues=["And the winner", "was Ole himself"], size=160, style="stamp")]
P[24] = [words(["LEG GODT", "*= play well*"], cues=["leg godt", "mean play well"], size=160),
         words(["*LEGO*"], at="LEGO", cues=["joined them together"], size=230, style="stamp")]
P[25] = [words(["Latin: lego =", "*I put together*"], cues=["In Latin", "I put together"], size=140)]
P[26] = [clip("fire:1", 1, big="Fire, again", cues={"big": "fire struck again"})]
P[27] = [tl(YEARS, 1932, 1942, "March 20, 1942", cues={"move": "March twentieth"}),
         clip("fire:2", 1, at="a fire tore", big="The factory burns", cues={"big": "a fire tore through the LEGO factory"}),
         screen("lego_fire", at="Every model, every", mark="all of it")]
P[28] = [clip("embers:1", 1, big="He almost gave up", cues={"big": "almost broke his will"}),
         words(["For his sons.", "*For his workers.*"], at="What made him", cues=["What made him rebuild", "to his workers"], size=130)]
P[29] = [real("ole_pt:3", big="Every toy, redrawn by hand", cues={"big": "He drew every toy again"}),
         words(["1943:", "*a new factory*"], at="And one year", cues=["one year later", "a new factory was standing"], size=150)]
# ------------------------------------------------------------------ la brique
P[30] = [chapter("The brick", "Chapter 2", pick="molding:6")]
P[31] = [real("molding:3", big="A plastic injection machine", cues={"big": "plastic injection molding machine"}, style="lower"),
         words(["A crazy", "*risk.*"], at="His family thought", cues=["His family thought", "a crazy risk"], size=170)]
P[32] = [clip("blocks:1", 1, big="Plastic bricks", cues={"big": "small plastic bricks"}),
         words(["They didn't", "*hold together.*"], at="But there was", cues=["But there was a problem", "hold together very well"], size=140)]
P[33] = [tl(YEARS, 1942, 1958, "Jan. 28, 1958", cues={"move": "January twenty eighth"}),
         real("copenhagen:0", at="LEGO filed a", label="Copenhagen · the patent is filed", move="left"),
         words(["Studs on top.", "*Tubes underneath.*"], at="Studs on top", cues=["Studs on top", "hollow tubes underneath"], size=140)]
P[34] = [words(["The", "*secret.*"], cues=["That was the secret"], size=180, style="stamp"),
         clip("blocks:2", 1, at="Press two bricks", big="Click.", cues={"big": "they stay together"})]
P[35] = [real("ole_pt:0", big="March 11, 1958", cues={"big": "March eleventh"}, style="lower"),
         words(["Ole dies", "*at 66*"], at="Ole Kirk Christiansen died", cues=["died of a heart attack", "sixty six"], size=160)]
P[36] = [words(["He never saw", "*what it became.*"], cues=["He never saw", "would become"], size=140)]
P[37] = [real("bricks:5", big="Same brick since 1958", cues={"big": "same basic brick ever since"}),
         words(["1958 still clicks", "*onto today.*"], at="A brick made", cues=["nineteen fifty eight still clicks", "a brick made today"], size=130)]
P[38] = [real("minifig:1", big="Colors. Figures. Trains.", cues={"big": "little figures"}),
         real("billund:6", at="Legoland opened next", label="Legoland Billund · the entrance in 1968", move="push")]
P[39] = [real("billund:2", big="One of the most loved brands", cues={"big": "most loved brands on Earth"})]
# ------------------------------------------------------------------ chapitre 3 : la chute
P[40] = [chapter("The fall", "Chapter 3", pick="storm:3")]
P[41] = [clip("gaming:2", 1, big="Game Boys. PlayStations.", cues={"big": "They had PlayStations"}),
         clip("office:1", 1, at="And the people", big="Panic", cues={"big": "started to panic"}),
         words(["\"Bricks are", "*the past.\"*"], at="They believed plastic", cues=["They believed plastic", "were the past"], size=140)]
P[42] = [tl(YEARS, 1958, 1998, "1998", cues={"move": "In nineteen ninety eight"}),
         words(["First loss", "*in its history*"], at="LEGO posted its", cues=["posted its first loss", "in its history"], size=150, style="stamp")]
P[43] = [clip("gaming:5", 1, big="Video games", cues={"big": "Video games"}),
         clip("park:1", 1, at="Clothes. Watches.", big="Clothes. Watches. TV. Parks.", cues={"big": "More theme parks"}),
         words(["Almost nothing", "*to do with building*"], at="New toys that", cues=["almost nothing", "to do with building"], size=130)]
P[44] = [clip("factory:0", 1, big="Inside the factories", cues={"big": "inside the factories"})]
P[45] = [hero(14000, "more than fourteen thousand", pick="bricks:4", suffix="+", kicker="Different LEGO pieces", sub="2004 · about 6,000 in 1997")]
P[46] = [words(["6 colors", "*→ 50+*"], cues=["The colors went from six", "more than fifty"], size=170)]
P[47] = [hero(90, "ninety percent", pick="clips:blocks:3", suffix="%", kicker="New pieces used in only one set", sub="1997–2004"),
         words(["Just", "*once.*"], at="Just once", cues=["Just once"], size=190, style="stamp")]
P[48] = [clip("factory:3", 1, big="A new mold for every piece", cues={"big": "needs a new mold"}),
         words(["Every mold:", "*a fortune*"], at="And every mold", cues=["And every mold", "costs a fortune"], size=150)]
P[49] = [real("minifig:0", big="8 police officers. 6 chefs.", cues={"big": "six different chefs"}),
         words(["Almost", "*identical.*"], at="so similar that", cues=["so similar", "barely tell them apart"], size=170)]
P[50] = [words(["The worst", "*discovery*"], cues=["the worst discovery"], size=160)]
P[51] = [real("bricks:3", big="A motor. Fiber optics.", cues={"big": "fiber optic tubes"}),
         words(["Parts > price", "*of the box*"], at="And for some", cues=["the parts alone", "the whole box in the shop"], size=140)]
P[52] = [words(["Sold at", "*a loss.*"], cues=["sold at a loss"], size=180, style="stamp"),
         words(["Nobody", "*knew.*"], at="And nobody actually", cues=["And nobody actually knew"], size=180)]
# ------------------------------------------------------------------ chapitre 4 : le gouffre
P[53] = [chapter("The abyss", "Chapter 4", pick="storm:1")]
P[54] = [hero(300, "three hundred million dollars", pick="clips:money:4", prefix="-$", suffix="M", kicker="LEGO's loss", sub="2003"),
         words(["Next year:", "*up to -$400M*"], at="And the forecast", cues=["even worse", "four hundred million"], size=140)]
P[55] = [hero(800, "eight hundred million dollars", pick="clips:papers:5", prefix="$", suffix="M", kicker="LEGO's debt", sub="DKK 5 billion")]
P[56] = [words(["Running out", "*of cash*"], cues=["running out of cash"], size=150),
         words(["Broken up", "*or sold?*"], at="And there was", cues=["a real risk", "broken up, or sold"], size=150)]
P[57] = [clip("office:3", 1, big="A choice never made before", cues={"big": "never made before"})]
P[58] = [words(["Founder → son", "*→ grandson*"], cues=["The founder, then his son", "then his grandson"], size=140),
         words(["Kjeld Kirk", "*Kristiansen*"], at="Kjeld Kirk Kristiansen", cues=["Kjeld Kirk Kristiansen"], size=150)]
P[59] = [tl(YEARS, 1998, 2004, "2004", cues={"move": "But in two thousand four"}),
         words(["Outside", "*the family*"], at="And for the", cues=["for the first time ever", "outside the family"], size=160, style="stamp")]
P[60] = [clip("office:4", 1, big="Jørgen Vig Knudstorp", cues={"big": "Jørgen Vig Knudstorp"}),
         words(["Never ran", "*a big company*"], at="He had never", cues=["He had never run", "a big company"], size=140)]
P[61] = [quote("If we continue like this, in a few years, there will be no LEGO.", "Jørgen Vig Knudstorp",
               cue="If we continue like this")]
# ------------------------------------------------------------------ chapitre 5 : le sauvetage
P[62] = [chapter("The rescue", "Chapter 5", pick="minifig:2")]
P[63] = [words(["Back to", "*the brick.*"], cues=["not a brick", "went back to its core"], size=170, style="stamp"),
         clip("blocks:0", 1, at="Building toys, for", big="Building toys, for children", cues={"big": "Building toys, for children"})]
P[64] = [words(["Pieces", "*cut by half*"], cues=["He cut the number", "more than half"], size=160),
         words(["Add one.", "*Remove one.*"], at="If you wanted", cues=["wanted to add one", "remove another"], size=150)]
P[65] = [clip("papers:4", 1, big="Thousands of jobs cut", cues={"big": "Thousands of them"}),
         real("billund:0", at="In Billund, almost", big="Almost half of Billund's workers", cues={"big": "almost half of the local workers"}),
         real("monterrey:0", at="as production moved", label="Monterrey, Mexico", move="left")]
P[66] = [words(["It shocked", "*Denmark.*"], cues=["shocked Denmark"], size=170)]
P[67] = [tl(YEARS, 2004, 2004, "2005", cues={"move": "In two thousand five"}),
         real("legoland:2", at="LEGO sold seventy", big="70% of Legoland sold", cues={"big": "seventy percent"}),
         real("legoland:1", at="The four parks", label="Billund · Windsor · Günzburg · California", move="push"),
         screen("blackstone_2005", at="went to the", mark="three hundred and seventy five million euros")]
P[68] = [real("legoland:0", big="Selling the family jewels", cues={"big": "the family jewels"})]
P[69] = [screen("rte_2005", mark="exactly the right time"),
         words(["Debt", "*paid down.*"], at="LEGO paid down", cues=["paid down its debt"], size=170)]
P[70] = [real("bricks:2", big="Listening to the fans", cues={"big": "listening to the fans"}),
         clip("bricks:3", 1, at="The adults who", big="Adult builders", cues={"big": "their own creations"})]
P[71] = [words(["The numbers", "*turned.*"], cues=["And slowly", "the numbers turned"], size=170)]
# ------------------------------------------------------------------ chapitre 6 : le retour
P[72] = [chapter("The comeback", "Chapter 6", pick="legoland2:6")]
P[73] = [tl(YEARS, 2004, 2014, "2014", cues={"move": "In two thousand fourteen"}),
         clip("cinema:1", 1, at="a film called", big="The LEGO Movie", cues={"big": "The LEGO Movie"}),
         words(["Sales", "*exploded.*"], at="Sales exploded", cues=["Sales exploded"], size=180)]
P[74] = [screen("rte_2014", mark="LEGO passed Mattel"),
         words(["World's", "*#1 toy maker*"], at="to become the", cues=["the biggest toy maker", "by sales"], size=150, style="stamp")]
P[75] = [words(["Plastic:", "*$1 a kilo*"], cues=["Business reporters", "one dollar a kilo"], size=150),
         words(["Bricks:", "*$75 a kilo*"], at="And it sells", cues=["And it sells it", "seventy five dollars a kilo"], size=150)]
P[76] = [words(["The real", "*magic.*"], cues=["the real magic"], size=180, style="stamp")]
P[77] = [real("legoland:3", big="The parks they had to sell", cues={"big": "had to sell"}),
         screen("fortune_2019", at="In twenty nineteen", mark="buy the whole company"),
         hero(6, "six billion pounds", at="A deal worth", pick="clips:money:2", prefix="£", suffix="B", kicker="Merlin deal", sub="2019")]
P[78] = [words(["14 years later:", "*bought back.*"], cues=["Fourteen years", "bought them back"], size=140, style="stamp")]
# ------------------------------------------------------------------ aujourd'hui
P[79] = [real("legohouse:1", big="LEGO today", cues={"big": "where is LEGO today"})]
P[80] = [screen("lego_2025", mark="eighty three and a half billion"),
         hero(13, "about thirteen billion dollars", at="That is about", pick="clips:city:2", prefix="$", suffix="B", kicker="Revenue 2025", sub="DKK 83.5 billion"),
         words(["Record profit:", "*$2.6 billion*"], at="Its net profit", cues=["Its net profit", "biggest in its history"], size=140)]
P[81] = [words(["2x faster", "*than the market*"], cues=["twice as fast", "the toy market"], size=150),
         real("store:3", at="It sells more", big="860+ sets", cues={"big": "eight hundred and sixty"}),
         words(["33,000+", "*employees*"], at="And it employs", cues=["thirty three thousand people"], size=170)]
P[82] = [words(["Still the", "*same family.*"], cues=["the same family"], size=160),
         real("legoland2:3", at="The grandchildren and", big="A carpenter from Billund", cues={"big": "a carpenter from Billund"})]
P[83] = [words(["The", "*lesson?*"], cues=["the lesson of LEGO"], size=180)]
P[84] = [clip("storm:5", 1, big="Trying to be everything", cues={"big": "tried to be everything"}),
         clip("blocks:4", 1, at="When it went", big="Back to the brick", cues={"big": "the little brick"}),
         words(["An", "*empire.*"], at="it became an", cues=["it became an empire"], size=200, style="stamp")]
P[85] = [clip("fire:5", 1, big="Two fires", cues={"big": "twice to fire"}),
         clip("carpenter:4", 1, at="He started making", big="Toys instead of furniture", cues={"big": "afford his furniture"}),
         real("legohouse:2", at="And the brick", big="Still clicking", cues={"big": "still clicking together"})]
P[86] = [words(["*Play well.*"], cues=["Play well"], size=220, style="stamp")]
P[87] = [clip("city:1", 1, big="Which empire next?", cues={"big": "Which empire should we uncover next"}),
         words(["Subscribe:", "*Hidden Empires*"], at="And if you", cues=["subscribe to Hidden Empires"], size=140)]


PALETTE = [[1, WHITE], [7, [214, 178, 120]], [21, GOLD], [30, RED], [40, [170, 170, 170]], [53, RED],
           [62, GOLD], [72, RED], [79, GOLD], [83, WHITE]]

MUSIC = [{"p": 1, "mood": "calm"}, {"p": 2, "mood": "tense"}, {"p": 6, "mood": "build"}, {"p": 7, "mood": "calm"},
         {"p": 10, "mood": "tense"}, {"p": 13, "mood": "calm"}, {"p": 26, "mood": "dark"}, {"p": 30, "mood": "build"},
         {"p": 35, "mood": "calm"}, {"p": 38, "mood": "build"}, {"p": 40, "mood": "tense"}, {"p": 50, "mood": "dark"},
         {"p": 53, "mood": "dark"}, {"p": 57, "mood": "tense"}, {"p": 62, "mood": "build"}, {"p": 72, "mood": "peak"},
         {"p": 79, "mood": "peak"}, {"p": 83, "mood": "calm"}]

SHORTS = [
    {"key": "loss", "title": "LEGO sold sets\\Nat a loss", "from": 50, "to": 59, "cover": "real:bricks:3",
     "hook_line": "Sold at a *loss*",
     "hook": "In two thousand three, some LEGO sets cost more to make than the price on the box. And nobody at LEGO knew."},
    {"key": "pieces", "title": "14,000 pieces\\Nalmost killed LEGO", "from": 40, "to": 48, "cover": "real:bricks:4",
     "hook_line": "*14,000* pieces",
     "hook": "LEGO almost went bankrupt because of fourteen thousand different pieces. Ninety percent of them were used just once."},
    {"key": "fire", "title": "LEGO started\\Nwith a fire", "from": 7, "to": 14, "cover": "clips:fire:0",
     "hook_line": "It started with a *fire*",
     "hook": "Before LEGO existed, the founder's two little boys burned down his workshop and his house."},
    {"key": "duck", "title": "The wooden duck\\Nbehind LEGO", "from": 14, "to": 20, "cover": "real:woodtoys:2",
     "hook_line": "One missing *coat*",
     "hook": "The LEGO founder once sent his son back out, alone, all night, because of one missing coat of varnish."},
    {"key": "name", "title": "How LEGO\\Ngot its name", "from": 21, "to": 29, "cover": "real:legohouse:2",
     "hook_line": "The prize: *wine*",
     "hook": "LEGO got its name from a contest. The prize was a bottle of homemade wine. And the boss won it himself."},
    {"key": "legoland", "title": "They sold Legoland.\\NThen bought it back", "from": 66, "to": 78, "cover": "real:legoland:2",
     "hook_line": "Sold, then *bought back*",
     "hook": "To survive, LEGO had to sell its Legoland parks. Fourteen years later, the family bought them back."},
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
                      "glows": [[120, 18, 14], [90, 72, 10], [50, 14, 14]]},
            "title": "LEGO Almost Went Bankrupt. Now It Makes $13 Billion.",
            "titles": ["LEGO Almost Went Bankrupt. Now It Makes $13 Billion."],
            "description": ("In 2003, LEGO was selling some sets at a loss, owed $800 million and was close to running out of cash. "
                            "Today it makes more than $13 billion a year and is the biggest toy maker on the planet.\n\n"
                            "The hidden story of LEGO: a carpenter from Billund, two fires, the wooden duck and \"only the best is good enough\", "
                            "the contest for the name, the 1958 brick patent, 14,000 different pieces, the first boss from outside the family, "
                            "Legoland sold in 2005 and bought back in 2019, and the record results of 2025.\n\n"
                            "Sources: LEGO Group annual results 2025, LEGO History, Blackstone (2005), RTÉ, Fortune, Irish Times, "
                            "Wharton (David Robertson, Brick by Brick), Brick Architect."),
            "tags": ["LEGO", "LEGO history", "LEGO bankruptcy", "Ole Kirk Christiansen", "Jørgen Vig Knudstorp", "Legoland",
                     "Billund", "toy industry", "business documentary", "corporate turnaround", "billionaire family"],
            "thumbnails": [],
            "scenes": scenes}
    script = (HERE.parent.parent / "scripts" / "lego.txt").read_text(encoding="utf-8")
    script = "\n".join(l for l in script.splitlines() if not l.startswith("#"))
    errs, n = check(scenes, script)
    print(f"{len(scenes)} paragraphes decoupes sur {n}, {sum(len(s['shots']) for s in scenes)} plans")
    for e in errs:
        print("  repere introuvable :", e)
    (HERE / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
