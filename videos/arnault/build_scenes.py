"""Decoupage de la video Arnault. Lance : python videos/ortega/build_scenes.py"""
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





RED = [200, 30, 40]
YEARS = [1949, 1971, 1981, 1984, 1989, 2010, 2019, 2022, 2026]

P = {}
# ------------------------------------------------------------------ accroche
P[1] = [real("dior:0", big="1984", cues={"big": "nineteen eighty four"}),
        words(["One", "*franc.*"], at="for one franc", cues=["for one franc"], size=190, style="stamp"),
        real("dior:5", at="Inside it was", big="Christian Dior", cues={"big": "Christian Dior"})]
P[2] = [clip("paris:0", 1, big="Richest person on the planet", cues={"big": "richest person on the planet"})]
P[3] = [clip("stockdown:1", 1, big="This year...", cues={"big": "this year"}),
        hero(62, "More than sixty billion dollars", at="More than sixty", pick="clips:storm:1", prefix="-$", suffix="B", kicker="Lost in 2026", sub="Forbes, March to December")]
P[4] = [words(["Bernard", "*Arnault*"], cues=["His name is Bernard Arnault"], size=170),
        words(["The wolf", "*in cashmere*"], at="In France, they", cues=["the wolf in cashmere"], size=160, style="stamp")]
P[5] = [clip("construction:1", 1, big="A construction engineer", cues={"big": "a construction engineer"}),
        clip("office:5", 1, at="Why did his", big="Why did rivals fear him?", cues={"big": "fear him so much"}),
        clip("storm:0", 1, at="And what is", big="What is happening now?", cues={"big": "his fortune right now"})]
P[6] = [chapter("Bernard Arnault", "The hidden story of", pick="vuitton:1")]
# ------------------------------------------------------------------ chapitre 1
P[7] = [chapter("Roubaix", "Chapter 1", pick="clips:factory:3")]
P[8] = [tl(YEARS, 1949, 1949, "March 5, 1949", cues={"move": "March fifth"}),
        words(["Mother: pianist.", "*Father: builder.*"], at="His mother was", cues=["His mother was a pianist", "construction company"], size=130)]
P[9] = [clip("paris:2", 1, big="École Polytechnique", cues={"big": "École Polytechnique"}),
        tl(YEARS, 1949, 1971, "1971", at="He graduated in", cues={"move": "nineteen seventy one"})]
P[10] = [words(["That same", "*year...*"], cues=["that same year"], size=170)]
P[11] = [clip("taxi:0", 1, big="First trip to New York", cues={"big": "first trip to New York"})]
P[12] = [clip("taxi:5", 1, big="A taxi", cues={"big": "he jumped into a taxi"}),
         words(["\"I love", "*France\"*"], at="He said he", cues=["He said he loved France"], size=160)]
P[13] = [clip("taxi:1", 1, big="Do you know the French president?", cues={"big": "who the president of France is"})]
P[14] = [words(["\"No.\""], cues=["No, he said"], size=200),
         words(["\"But I know", "*Christian Dior.\"*"], at="But I know", cues=["But I know Christian Dior"], size=140, style="stamp")]
P[15] = [real("dior:1", big="A brand lives for decades", cues={"big": "live for decades"})]
P[16] = [clip("construction:4", 1, big="Building houses", cues={"big": "building houses"}),
         real("palmbeach:3", at="Holiday homes", big="Holiday homes", cues={"big": "Holiday homes"})]
P[17] = [words(["1978:", "*the boss*"], cues=["nineteen seventy eight", "running the whole company"], size=160)]
P[18] = [tl(YEARS, 1971, 1981, "1981", cues={"move": "nineteen eighty one"}),
         clip("taxi:3", 1, at="He packed his", big="He left for America", cues={"big": "moved his family to the United States"})]
P[19] = [real("palmbeach:0", big="Florida", cues={"big": "apartments in Florida"}),
         clip("office:1", 1, at="He watched how", big="Buy. Cut. Sell.", cues={"big": "sold what they did not need"})]
P[20] = [words(["Learning.", "*Waiting.*"], cues=["He was learning", "he was waiting"], size=170)]
# ------------------------------------------------------------------ chapitre 2 : un franc
P[21] = [chapter("One franc", "Chapter 2", pick="dior:0")]
P[22] = [clip("factory:0", 1, big="Boussac: the king of cotton", cues={"big": "the king of cotton"}),
         real("bonmarche:3", at="The famous Paris", label="Le Bon Marché, Paris", move="push")]
P[23] = [real("dior:5", big="Christian Dior", cues={"big": "Christian Dior"}, style="lower")]
P[24] = [clip("factory:1", 1, big="Bankrupt", cues={"big": "collapsed into bankruptcy"}),
         words(["Thousands", "*of jobs at risk*"], at="Thousands of jobs", cues=["Thousands of jobs", "at risk"], size=140)]
P[25] = [words(["35 years", "*old*"], cues=["only thirty five"], size=170),
         clip("money:5", 1, at="But he came", big="Lazard + family money", cues={"big": "his family's money on the table"})]
P[26] = [clip("money:4", 1, big="One symbolic franc", cues={"big": "one symbolic franc"}),
         words(["1", "*franc*"], at="for the whole", cues=["for the whole group"], size=230, style="stamp")]
P[27] = [words(["A saviour?", "*Wrong.*"], cues=["found a saviour", "It was wrong"], size=160)]
P[28] = [clip("storm:3", 1, big="He took it apart", cues={"big": "He took it apart"})]
P[29] = [hero(9000, "around nine thousand workers", pick="clips:factory:4", suffix="", kicker="Jobs cut in two years", sub="1984-1986"),
         words(["Sold. Sold.", "*Sold.*"], at="He sold the", cues=["He sold the diaper business", "most of the textile factories"], size=150)]
P[30] = [real("bonmarche:2", big="Le Bon Marché", cues={"big": "Le Bon Marché"}),
         real("dior:2", at="And Christian Dior", big="And Dior", cues={"big": "And Christian Dior"})]
P[31] = [words(["\"My promise:", "*profit.\"*"], cues=["he had promised to save jobs", "make the company profitable"], size=140),
         clip("money:1", 1, at="By nineteen eighty", big="Profitable again", cues={"big": "making money again"})]
P[32] = [words(["The", "*Terminator.*"], cues=["The Terminator"], size=190, style="stamp")]
# ------------------------------------------------------------------ chapitre 3 : LVMH
P[33] = [chapter("The wolf", "Chapter 3", pick="vuitton:6")]
P[34] = [real("vuitton:2", big="Louis Vuitton", cues={"big": "Louis Vuitton, the trunk maker"}),
         real("moet:0", at="And Moët Hennessy", label="Moët & Chandon cellars, Épernay", move="left"),
         words(["*LVMH*"], at="Together they became", cues=["Together they became LVMH"], size=230, style="stamp")]
P[35] = [clip("office:2", 1, big="The bosses fight", cues={"big": "started to fight"}),
         words(["Henry Racamier", "*invites him in*"], at="Henry Racamier, who", cues=["Henry Racamier", "invited a young investor in"], size=130)]
P[36] = [words(["Bernard", "*Arnault.*"], cues=["Bernard Arnault"], size=180)]
P[37] = [words(["A huge", "*mistake.*"], cues=["a huge mistake"], size=180, style="stamp")]
P[38] = [clip("stockdown:1", 6, big="Buying shares", cues={"big": "buying LVMH shares"}),
         clip("office:3", 1, at="And then, he", big="He turned on Racamier", cues={"big": "the man who had invited him"})]
P[39] = [hero(43.5, "forty three and a half percent", pick="vuitton:4", suffix="%", kicker="Arnault's stake in LVMH", sub="January 1989"),
         tl(YEARS, 1984, 1989, "Jan. 13, 1989", at="On January thirteenth", cues={"move": "January thirteenth"})]
P[40] = [clip("court:5", 1, big="To court", cues={"big": "fought back in court"}),
         words(["Racamier:", "*pushed out*"], at="He lost", cues=["the company his own family had built"], size=150)]
P[41] = [real("vuitton:6", big="The wolf in cashmere", cues={"big": "the wolf in cashmere"}),
         words(["Elegant outside.", "*Ruthless inside.*"], at="Elegant on the", cues=["Elegant on the outside", "Ruthless underneath"], size=130)]
P[42] = [clip("luxury:3", 1, big="The buying machine", cues={"big": "he used it to buy"})]
P[43] = [words(["Givenchy. Celine.", "*Kenzo. Sephora.*"], cues=["Givenchy", "Sephora"], size=120),
         words(["Fendi. Bulgari.", "*Loro Piana.*"], at="Fendi", cues=["Fendi", "Loro Piana"], size=120)]
P[44] = [hero(75, "more than seventy five houses", pick="clips:luxury:1", suffix="+", kicker="LVMH houses", sub="Fashion, wine, jewels, perfume"),
         clip("fashion:0", 1, at="Take a famous", big="Star designers. Big stores.", cues={"big": "Open spectacular stores"}),
         words(["Never", "*sell cheap.*"], at="And never, ever", cues=["never, ever sell cheap"], size=160, style="stamp")]
# ------------------------------------------------------------------ chapitre 4 : Hermès
P[45] = [chapter("Hermès", "Chapter 4", pick="hermes:0")]
P[46] = [tl(YEARS, 1989, 2010, "October 2010", cues={"move": "October twenty ten"}),
         clip("newspaper:0", 1, at="the luxury world", big="A shock", cues={"big": "woke up to a shock"})]
P[47] = [hero(17, "about seventeen percent", pick="hermes:1", suffix="%", kicker="LVMH's secret stake in Hermès", sub="Revealed October 2010")]
P[48] = [clip("stockdown:1", 9, big="Equity swaps", cues={"big": "called equity swaps"}),
         words(["Then: real", "*shares.*"], at="Then, almost overnight", cues=["almost overnight", "into real shares"], size=150)]
P[49] = [real("hermes:0", big="Attacked in secret", cues={"big": "attacked in secret"})]
P[50] = [screen("iw_amf", mark="eight million euros"),
         words(["€8 million", "*record fine*"], at="a record at", cues=["a record at the time"], size=150)]
P[51] = [words(["The wolf", "*lost this one.*"], cues=["The wolf had lost this one"], size=150, style="stamp")]
P[52] = [clip("paris:3", 1, big="He kept hunting", cues={"big": "he kept hunting"})]
# ------------------------------------------------------------------ chapitre 5 : la France contre lui
P[53] = [chapter("France vs Arnault", "Chapter 5", pick="senat:0")]
P[54] = [real("brussels:0", big="A Belgian passport?", cues={"big": "Belgian nationality"}),
         hero(75, "seventy five percent tax", at="At that moment", pick="clips:money:4", suffix="%", kicker="Planned top tax rate", sub="France, 2012")]
P[55] = [clip("newspaper:3", 1, big="Libération, front page", cues={"big": "on its front page"}),
         words(["\"Get lost,", "*rich idiot\"*"], at="The headline was", cues=["Get lost, rich idiot"], size=150, style="stamp")]
P[56] = [clip("court:0", 1, big="He sued", cues={"big": "Arnault sued the newspaper"}),
         words(["April 2013:", "*request withdrawn*"], at="And in April", cues=["withdrew his request"], size=140)]
P[57] = [tl(YEARS, 2010, 2019, "April 2019", cues={"move": "April twenty nineteen"}),
         real("notredame:1", at="the whole world", big="Notre-Dame de Paris", cues={"big": "Notre-Dame de Paris burn"})]
P[58] = [words(["Pinault:", "*€100 million*"], cues=["the Pinault family", "one hundred million euros"], size=150),
         screen("rte_notredame", at="The next morning", mark="the Arnault family and LVMH answered"),
         words(["Arnault:", "*€200 million*"], at="Two hundred million", cues=["Two hundred million euros", "Twice as much"], size=150, style="stamp")]
P[59] = [words(["Number one.", "*Always.*"], cues=["he wanted to be number one"], size=160)]
# ------------------------------------------------------------------ chapitre 6 : le sommet
P[60] = [screen("rte_tiffany", mark="fifteen point eight billion dollars"),
         hero(15.8, "fifteen point eight billion dollars", at="It bought the", pick="clips:jewelry:3", prefix="$", suffix="B", kicker="Tiffany & Co.", sub="Biggest deal in luxury")]
P[61] = [clip("court:5", 6, big="LVMH tried to walk away", cues={"big": "tried to walk away"}),
         words(["$425 million", "*cheaper*"], at="And in the", cues=["four hundred and twenty five million dollars"], size=150)]
P[62] = [clip("paris:4", 1, big="The top of the world", cues={"big": "the top of the world"})]
P[63] = [tl(YEARS, 2019, 2022, "December 2022", cues={"move": "December twenty twenty two"}),
         words(["Richest person", "*on Earth*"], at="Bernard Arnault passed", cues=["passed Elon Musk", "the richest person on the planet"], size=150, style="stamp")]
P[64] = [hero(200, "above two hundred billion dollars", pick="clips:paris:1", prefix="$", suffix="B+", kicker="Arnault's fortune", sub="2023"),
         real("lvmh_hq:0", at="LVMH became the", big="Europe's most valuable company", cues={"big": "most valuable company in Europe"})]
P[65] = [words(["5 children.", "*All inside.*"], cues=["His five children", "work inside the empire"], size=150),
         real("dior:5", at="His daughter Delphine", big="Delphine runs Dior", cues={"big": "Delphine runs Dior"}),
         words(["Who takes", "*the crown?*"], at="Everyone in Paris", cues=["Who will take the crown"], size=150)]
# ------------------------------------------------------------------ le Sénat
P[66] = [clip("storm:5", 1, big="Questions", cues={"big": "brings questions too"})]
P[67] = [real("senat:0", big="The French Senate", cues={"big": "a French Senate committee"}),
         clip("newspaper:0", 6, at="LVMH owns several", big="LVMH owns newspapers", cues={"big": "owns several of them"})]
P[68] = [real("senat:1", big="Under oath", cues={"big": "swear to tell the truth"})]
P[69] = [quote("We are criticised even though we employ a lot of people, even though we are the biggest contributor of taxes in France.",
               "Bernard Arnault, French Senate hearing, Jan. 20, 2022", cue="He said, we are criticised")]
P[70] = [words(["A national", "*champion?*"], cues=["a national champion"], size=150),
         words(["Too much", "*power?*"], at="To his critics", cues=["too much power"], size=170),
         clip("paris:5", 1, at="Both sides agree", big="Nothing like it in France", cues={"big": "built anything like it"})]
# ------------------------------------------------------------------ 2026
P[71] = [words(["The", "*twist.*"], cues=["the twist"], size=190, style="stamp")]
P[72] = [chapter("2026", "Chapter 6", pick="clips:storm:1")]
P[73] = [hero(28, "fell twenty eight percent", pick="clips:stockdown:1", prefix="-", suffix="%", kicker="LVMH shares, Q1 2026", sub="Worst quarter ever"),
         words(["Worse than", "*2008 and 2020*"], at="Worse than the", cues=["Worse than the financial crisis", "Worse than the pandemic"], size=140)]
P[74] = [real("vuitton:3", big="Sales slowed in China", cues={"big": "slowed in China"}),
         clip("storm:3", 6, at="And investors started", big="Is the boom over?", cues={"big": "the luxury boom was over"})]
P[75] = [clip("stockdown:1", 4, big="September 2026", cues={"big": "In September"}),
         words(["Out of", "*the top 10*"], at="Arnault dropped out", cues=["dropped out"], size=170, style="stamp")]
P[76] = [hero(171, "one hundred and seventy one billion dollars", pick="clips:money:0", prefix="$", suffix="B", kicker="Forbes, March 2026", sub="Arnault family"),
         hero(109, "around one hundred and nine billion", at="to around one", pick="clips:storm:0", prefix="$", suffix="B", kicker="Forbes, December 2026", sub="Arnault family")]
P[77] = [words(["-$62 billion"], cues=["sixty two billion dollars gone"], size=180, style="stamp"),
         words(["$200 million", "*a day*"], at="Around two hundred", cues=["two hundred million dollars a day"], size=150)]
P[78] = [clip("money:3", 1, big="Biggest loser on Earth", cues={"big": "no one on Earth lost more money"})]
# ------------------------------------------------------------------ fin
P[79] = [words(["Don't feel", "*too sorry*"], cues=["do not feel too sorry for him"], size=150)]
P[80] = [hero(100, "more than one hundred billion dollars", pick="vuitton:1", prefix="$", suffix="B+", kicker="Still worth", sub="Arnault family"),
         words(["€80.8B sales", "*€10.9B profit*"], at="LVMH still made", cues=["eighty billion euros", "eleven billion euros in profit"], size=130),
         words(["211,000+", "*employees*"], at="It still employs", cues=["two hundred and eleven thousand people"], size=160)]
P[81] = [real("dior:0", big="77 years old. Still the boss.", cues={"big": "still running it"})]
P[82] = [words(["The real", "*secret?*"], cues=["the real secret"], size=170)]
P[83] = [clip("taxi:5", 6, big="That taxi ride", cues={"big": "that taxi ride"}),
         words(["Presidents come", "*and go.*"], at="Presidents come and", cues=["Presidents come and go"], size=150),
         words(["*Dior stays.*"], at="Dior stays", cues=["Dior stays"], size=200, style="stamp")]
P[84] = [clip("storm:0", 4, big="The worst year of his life", cues={"big": "worst year of his life"})]
P[85] = [words(["Finished?", "*Or about to strike?*"], cues=["Is the wolf in cashmere finished", "about to strike again"], size=130),
         clip("paris:2", 1, at="And tell us", big="Which empire next?", cues={"big": "which empire we should uncover next"}),
         words(["Subscribe:", "*Hidden Empires*"], at="If you enjoyed", cues=["subscribe to Hidden Empires"], size=140)]


PALETTE = [[1, GOLD], [7, [180, 170, 160]], [21, GOLD], [33, [214, 178, 120]], [45, [255, 140, 40]],
           [53, RED], [60, GOLD], [66, WHITE], [71, RED], [79, GOLD]]

MUSIC = [{"p": 1, "mood": "calm"}, {"p": 3, "mood": "tense"}, {"p": 6, "mood": "build"}, {"p": 7, "mood": "calm"},
         {"p": 11, "mood": "build"}, {"p": 18, "mood": "calm"}, {"p": 21, "mood": "build"}, {"p": 28, "mood": "dark"},
         {"p": 33, "mood": "tense"}, {"p": 42, "mood": "peak"}, {"p": 45, "mood": "tense"}, {"p": 53, "mood": "dark"},
         {"p": 57, "mood": "calm"}, {"p": 60, "mood": "peak"}, {"p": 66, "mood": "tense"}, {"p": 71, "mood": "dark"},
         {"p": 79, "mood": "build"}, {"p": 82, "mood": "calm"}]

SHORTS = [
    {"key": "taxi", "title": "A taxi driver\\Ncreated LVMH", "from": 7, "to": 15, "cover": "clips:taxi:5",
     "hook_line": "\"I know *Dior*\"",
     "hook": "A New York taxi driver did not know the French president. But he knew Christian Dior. That answer built the biggest luxury empire on Earth."},
    {"key": "franc", "title": "He bought Dior\\Nfor one franc", "from": 21, "to": 32, "cover": "real:dior:0",
     "hook_line": "*One* franc",
     "hook": "In nineteen eighty four, Bernard Arnault bought a bankrupt empire for one franc. Inside it was Christian Dior."},
    {"key": "wolf", "title": "The wolf\\Nin cashmere", "from": 34, "to": 41, "cover": "real:vuitton:6",
     "hook_line": "He was *invited* in",
     "hook": "The boss of Louis Vuitton invited Bernard Arnault in to help him. Two years later, Arnault threw him out."},
    {"key": "hermes", "title": "LVMH's secret\\Nstake in Hermès", "from": 45, "to": 52, "cover": "real:hermes:0",
     "hook_line": "*17%* in secret",
     "hook": "One morning in twenty ten, the Hermès family found out that LVMH secretly owned seventeen percent of their company."},
    {"key": "notredame", "title": "Notre-Dame:\\Ntwice as much", "from": 53, "to": 59, "cover": "real:notredame:1",
     "hook_line": "Twice *as much*",
     "hook": "When Notre-Dame burned, his rival gave one hundred million euros. The next morning, Bernard Arnault gave twice as much."},
    {"key": "loss", "title": "He lost\\N$62 billion", "from": 71, "to": 81, "cover": "clips:stockdown:1",
     "hook_line": "*-$62* billion",
     "hook": "This year, Bernard Arnault lost more money than anyone on Earth. More than sixty two billion dollars."},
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
            "title": "The Man Who Bought Dior for One Franc Just Lost $62 Billion",
            "titles": ["The Man Who Bought Dior for One Franc Just Lost $62 Billion"],
            "description": ("In 1984, Bernard Arnault bought a bankrupt French empire for one symbolic franc. Inside it was Christian Dior. "
                            "He became the richest person on the planet. And in 2026, he lost more money than anyone else on Earth.\n\n"
                            "The hidden story of Bernard Arnault: the New York taxi driver, the Terminator, the LVMH takeover, "
                            "the wolf in cashmere, the secret Hermès stake, the Belgian passport, Notre-Dame, Tiffany, the Senate hearing, "
                            "and the worst year of his career.\n\n"
                            "Sources: Forbes, Bloomberg Billionaires Index, LVMH 2025 results, Fortune, Business of Fashion, AFP, "
                            "UPI (1989), RTÉ, French Senate (Jan. 20, 2022)."),
            "tags": ["Bernard Arnault", "LVMH", "Christian Dior", "Louis Vuitton", "wolf in cashmere", "Hermès", "Tiffany",
                     "richest man", "billionaire", "luxury", "business documentary", "Forbes"],
            "thumbnails": [],
            "scenes": scenes}
    script = (HERE.parent.parent / "scripts" / "arnault.txt").read_text(encoding="utf-8")
    script = "\n".join(l for l in script.splitlines() if not l.startswith("#"))
    errs, n = check(scenes, script)
    print(f"{len(scenes)} paragraphes decoupes sur {n}, {sum(len(s['shots']) for s in scenes)} plans")
    for e in errs:
        print("  repere introuvable :", e)
    (HERE / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
