"""Decoupage de la video Coca-Cola. Lance : python videos/cocacola/build_scenes.py"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
RED = [232, 30, 40]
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



YEARS = [1865, 1886, 1899, 1919, 1941, 2010, 2026]

P = {}
# ------------------------------------------------------------------ accroche
P[1] = [tl(YEARS, 1886, 1899, "1899", cues={"move": "eighteen ninety nine"}),
        real("bottle_pt:3", at="sold the right", card=True, big="The right to bottle Coke",
             cues={"big": "put his drink in bottles"}, style="lower"),
        hero(1, "For one dollar", at="Across almost", pick="contour:1", prefix="$",
             kicker="Price of the bottling rights", sub="almost the entire United States")]
P[2] = [clip("money:5", 1, big="He never collected it", cues={"big": "never even collected"})]
P[3] = [hero(48, "forty eight billion dollars", pick="cans:0", prefix="$", suffix="B", kicker="Coca-Cola's sales per year"),
        words(["Coca-Cola doesn't bottle", "*most of its Coke.*"], at="The company still",
              cues=["does not put", "own drink in bottles"], size=120)]
P[4] = [clip("bottles:0", 1, big="So who does?", cues={"big": "So who does"}),
        clip("money:3", 1, at="Why would anyone", big="Given away for $1", cues={"big": "single dollar"}),
        clip("contract:0", 1, at="And how did", big="One bad contract", cues={"big": "one bad contract"})]
P[5] = [chapter("Coca-Cola", "The hidden story of", pick="worldofcoke:3")]
# ------------------------------------------------------------------ chapitre 1
P[6] = [chapter("The wounded soldier", "Chapter 1", pick="pharmacy:2")]
P[7] = [tl(YEARS, 1865, 1865, "April 1865", cues={"move": "April eighteen sixty five"}),
        profile("pemberton_pt:0", "John Pemberton", ["Confederate officer", "Slashed by a saber", "Columbus, Georgia"],
                kicker="The man who created Coca-Cola", at="a Confederate officer",
                cues=["Confederate officer", "slashed across the chest", "battle of Columbus"])]
P[8] = [real("morphine:2", big="Morphine", cues={"big": "given morphine"}),
        words(["He could not", "*stop.*"], at="Then he could", cues=["could not", "stop taking it"], size=150)]
P[9] = [real("pharmacy:1", label="A 19th-century pharmacy", move="push"),
        real("morphine:0", at="Tonics, syrups", big="Tonics. Syrups. Cures.", cues={"big": "Tonics, syrups"})]
P[10] = [card("pemberton_pt:1", big="A wine with coca", cues={"big": "coca leaves"}),
         words(["Atlanta bans", "*alcohol.*"], at="When his city", cues=["his city voted", "ban alcohol"], size=150)]
P[11] = [tl(YEARS, 1865, 1886, "May 8, 1886", cues={"move": "May eighth"}),
         clip("pour:1", 1, at="Mixed with soda", big="5 cents a glass", cues={"big": "five cents a glass"}),
         card("pemberton_pt:2", at="His bookkeeper", big="Named by Frank Robinson", cues={"big": "Frank Robinson"})]
P[12] = [words(["*Coca-Cola.*"], cues=["Coca-Cola"], size=210, style="stamp")]
P[13] = [hero(9, "nine glasses a day", pick="sodafountain:0", kicker="Glasses sold per day", sub="first year")]
P[14] = [real("pharmacy:4", big="Sick. Out of money.", cues={"big": "running out of money"}),
         clip("money:0", 1, at="So he sold", big="Sold piece by piece", cues={"big": "piece by piece"})]
P[15] = [real("pemberton_pt:6", big="August 1888: he died poor", cues={"big": "Poor, and still addicted"})]
P[16] = [profile("candler_pt:0", "Asa Candler", ["Atlanta pharmacist", "Owner by 1891", "Paid about *$2,300*"],
                 kicker="The new owner", cues=["Atlanta pharmacist", "eighteen ninety one", "two thousand three hundred"])]
# ------------------------------------------------------------------ chapitre 2
P[17] = [chapter("The one dollar deal", "Chapter 2", pick="contour:1")]
P[18] = [card("ad_pt:0", big="A brilliant salesman", cues={"big": "brilliant salesman"}),
         real("cokesign:5", at="He put the", label="The logo, everywhere", move="push"),
         real("cokesign:6", at="By eighteen ninety", big="Sold in every state", cues={"big": "every state in America"})]
P[19] = [real("sodafountain:2", label="A drugstore soda fountain", move="push"),
         clip("pour:2", 1, at="You walked into", big="Mixed at the counter", cues={"big": "mixed the syrup"})]
P[20] = [words(["Bottles?", "*He did not trust them.*"], cues=["Bottles", "did not trust them"], size=130),
         card("bottle_pt:2", at="Bottles could explode", big="Explode. Go bad.", cues={"big": "could explode"})]
P[21] = [real("biedenharn:1", label="Vicksburg, Mississippi · Coca-Cola first bottled here, 1894", move="push"),
         real("biedenharn:0", at="He sent Candler", big="Candler did nothing", cues={"big": "And did nothing"})]
P[22] = [words(["The fountain.", "*Not the bottle.*"], cues=["the fountain", "Not the bottle"], size=150)]
P[23] = [tl(YEARS, 1886, 1899, "Summer 1899", cues={"move": "summer of eighteen ninety nine"}),
         real("chattanooga:6", at="They came from", label="Chattanooga, Tennessee", move="left"),
         words(["Benjamin Thomas", "& *Joseph Whitehead*"], at="Benjamin Thomas",
               cues=["Benjamin Thomas", "Joseph Whitehead"], size=120)]
P[24] = [clip("bottles:1", 1, big="Coke in bottles", cues={"big": "put Coca-Cola in bottles"}),
         words(["Rights for", "*almost all of America.*"], at="And they wanted", cues=["they wanted the rights", "almost the entire country"],
               size=120)]
P[25] = [clip("contract:1", 1, big="July 21, 1899", cues={"big": "July twenty first"}),
         hero(1, "one dollar", at="The price of", pick="bottle_pt:1", prefix="$", kicker="The bottling rights"),
         screen("coke_dollar", at="And the story")]
P[26] = [words(["Hidden in the contract:", "*one line.*"], cues=["Hidden inside the contract", "a single line"], size=130)]
P[27] = [words(["Fixed price.", "*No end date.*"], cues=["fixed price", "no end date"], size=160, style="stamp")]
P[28] = [words(["*None.*"], cues=["None"], size=230, style="stamp")]
P[29] = [clip("pour:3", 1, big="Same price. Forever.", cues={"big": "Forever"})]
P[30] = [clip("truck:2", 1, big="Too big for two men", cues={"big": "whole country by themselves"}),
         hf("model_flow", {"title": "How the bottling system worked", "labels": ["Coca-Cola", "Parent bottlers", "Local bottlers"],
                           "icons": ["key", "store", "store"], "chips": ["Sells the syrup", "Hold the rights", "Build the plants"]},
            at="So they did", cues={"top": "something clever", "k0": "So they did", "k1": "cut America into territories",
                                    "k2": "local businessmen"},
            sfx=[["pop", "k0", 0.8], ["pop", "k1", 0.9], ["pop", "k2", 1.0]])]
P[31] = [real("bottling:0", label="A local Coca-Cola bottling plant", move="push"),
         real("truck:0", at="bought the trucks", big="Their trucks. Their drivers.", cues={"big": "hired the drivers"}),
         words(["Syrup at the", "*fixed price.*"], at="And each one", cues=["bought syrup", "fixed price"], size=140)]
P[32] = [words(["1st plant: Chattanooga.", "*2nd: Atlanta.*"], cues=["first plant opened in Chattanooga", "second one in Atlanta"],
               size=120),
         hero(1000, "one thousand", at="Within thirty years", pick="plant2:5", kicker="Bottling plants", sub="within 30 years")]
P[33] = [clip("money:3", 1, big="Huge fortunes", cues={"big": "huge fortunes"}),
         words(["Coca-Cola:", "*same old price.*"], at="And the company", cues=["owned the recipe", "same old price"], size=140)]
P[34] = [real("nickel:0", big="5 cents", cues={"big": "five cents"}),
         words(["1886 → 1959", "*still 5 cents.*"], at="Not for a", cues=["Not for ten years", "nineteen fifty nine"], size=140)]
P[35] = [clip("city:2", 1, big="It gets darker", cues={"big": "gets darker"})]
# ------------------------------------------------------------------ chapitre 3
P[36] = [chapter("The war over a contract", "Chapter 3", pick="court:2")]
P[37] = [tl(YEARS, 1899, 1919, "1919", cues={"move": "nineteen nineteen"}),
         hero(25, "twenty five million dollars", pick="bankny:5", prefix="$", suffix="M", kicker="Coca-Cola sold", sub="1919"),
         real("bankny:6", at="The buyer was", big="A group of investors", cues={"big": "group of investors"}, style="lower")]
P[38] = [clip("contract:0", 1, big="A loan", cues={"big": "borrowed money"}),
         clip("money:5", 1, at="And he needed", big="A guarantee", cues={"big": "a guarantee"})]
P[39] = [words(["Write the", "*secret formula*", "on paper."], cues=["Candler's son", "the secret formula", "on paper"], size=130)]
P[40] = [real("vaultdoor:0", label="A bank vault in New York", move="push"),
         words(["The recipe,", "*pawned to a bank.*"], at="The most famous", cues=["most famous recipe", "pawned to a bank"],
               size=140)]
P[41] = [real("sugar1920:0", big="Sugar prices explode", cues={"big": "sugar exploded"}),
         real("sugar1920:2", at="And sugar is", big="Coke is mostly sugar", cues={"big": "mostly made of"}, style="lower")]
P[42] = [real("sugar1920:3", big="Sugar: up and up", cues={"big": "more and more for sugar"}),
         words(["Syrup price:", "*frozen.*"], at="But they still", cues=["old fixed price"], size=150),
         clip("money:0", 1, at="Every new bottle", big="Losing money", cues={"big": "costing them money"})]
P[43] = [words(["*Cancel* the contract."], cues=["cancel the contract"], size=150, style="stamp")]
P[44] = [real("court:2", big="To court", cues={"big": "took them to court"}),
         words(["The contract was", "*perpetual.*"], at="The contract was", cues=["The contract was", "perpetual"], size=160,
               style="stamp")]
P[45] = [words(["A $1 deal,", "*stronger than the company.*"], cues=["one dollar", "stronger than the company"], size=130)]
P[46] = [clip("contract:1", 1, big="1921: a new deal", cues={"big": "nineteen twenty one"}),
         real("bottle_pt:3", at="But the bottlers", big="Bottlers keep their land", cues={"big": "kept their territories"})]
P[47] = [words(["The accident became", "*a secret weapon.*"], cues=["that accident", "secret weapon"], size=130)]
# ------------------------------------------------------------------ chapitre 4
P[48] = [chapter("Coca-Cola goes to war", "Chapter 4", pick="ww2_pt:0")]
P[49] = [profile("rwoodruff_pt:6", "Robert Woodruff", ["Took over in 1923", "Just *33* years old", "Led Coca-Cola for decades"],
                 kicker="The son", cues=["nineteen twenty three", "thirty three years old", "about sixty years"])]
P[50] = [words(["Not the enemy.", "*An army.*"], cues=["were not the enemy", "an army"], size=160),
         clip("truck:1", 1, at="They were an", big="An army of bottlers", cues={"big": "an army"})]
P[51] = [hf("model_flow", {"title": "The Coca-Cola model", "labels": ["Coca-Cola", "Concentrate", "Local partners"],
                           "icons": ["key", "money", "store"], "chips": ["Keeps the recipe", "Cheap to ship", "Do the heavy work"]},
            cues={"top": "did not need", "k0": "build factories", "k1": "small amount of concentrate", "k2": "local partners"},
            sfx=[["pop", "k0", 0.8], ["pop", "k1", 0.9], ["pop", "k2", 1.0]])]
P[52] = [tl(YEARS, 1919, 1941, "1941", cues={"move": "nineteen forty one"}),
         screen("woodruff_ww2", at="Every man in", mark="Every man in uniform")]
P[53] = [words(["Not a slogan.", "*A business plan.*"], cues=["sounds like a slogan", "business plan"], size=150)]
P[54] = [hero(64, "sixty four", pick="ww2_pt:2", kicker="Bottling plants shipped overseas", sub="World War II"),
         hero(5, "five billion bottles", at="More than five", pick="ww2_pt:0", suffix="B", kicker="Bottles for the troops")]
P[55] = [clip("ship:1", 1, big="Factories around the world", cues={"big": "other side of the world"}),
         card("ww2_pt:2", at="Millions of young", big="They came home loving Coke", cues={"big": "loving the drink"})]
P[56] = [clip("city:4", 1, big="One more twist", cues={"big": "one more twist"})]
P[57] = [words(["Germany.", "*No more syrup.*"], cues=["In Germany", "could not make Coke"], size=150),
         real("fanta:3", at="When the war", big="Max Keith's problem", cues={"big": "Max Keith"}, style="lower")]
P[58] = [words(["Use your", "*imagination.*"], cues=["use their imagination"], size=150),
         words(["*Fantasie.*"], at="In German", cues=["Fantasie"], size=200, style="stamp")]
P[59] = [real("fanta_pt:0", big="Fanta", cues={"big": "Fanta"})]
P[60] = [screen("fanta_local", mark="wartime Germany"),
         real("fanta:1", at="But he kept", big="Coca-Cola got it back", cues={"big": "Coca-Cola got them back"})]
# ------------------------------------------------------------------ chapitre 5
P[61] = [chapter("The real business", "Chapter 5", pick="truck:2")]
P[62] = [clip("city:5", 1, big="Today", cues={"big": "come back to today"})]
P[63] = [real("bangkok:0", label="Bangkok", move="left"),
         real("mexico:0", at="in Mexico City", label="Mexico City", move="push"),
         clip("pour:0", 1, at="there is a", big="Coca-Cola never touched it", cues={"big": "never touched that bottle"})]
P[64] = [hf("model_flow", {"title": "Who does what", "labels": ["Coca-Cola", "200+ bottlers", "950+ factories"],
                           "icons": ["key", "store", "store"], "chips": ["The concentrate", "Water, sugar, bottles", "Trucks, fridges"]},
            cues={"top": "makes the concentrate", "k0": "The secret part", "k1": "two hundred bottling partners",
                  "k2": "nine hundred and fifty factories"},
            sfx=[["pop", "k0", 0.8], ["pop", "k1", 0.9], ["pop", "k2", 1.0]]),
         real("fridge:0", at="They fill the", big="They do the heavy work", cues={"big": "stock the fridges"})]
P[65] = [screen("coke_system", mark="does not own")]
P[66] = [tl(YEARS, 1941, 2010, "2010", cues={"move": "twenty ten"}),
         clip("bottles:4", 1, at="It soon realized", big="Hard work, thin profits", cues={"big": "thin profits"}),
         screen("refranchise", at="By twenty seventeen", mark="Nearly seventy")]
P[67] = [screen("coke_fy25", mark="forty seven point nine billion"),
         hero(31, "thirty one cents", at="And after costs", pick="cans:0", suffix="¢", kicker="Operating profit per $1 of sales",
              sub="2025")]
P[68] = [clip("ship:0", 1, big="Concentrate: cheap to ship", cues={"big": "cheap to ship"}),
         clip("bottles:1", 1, at="Factories are expensive", big="Factories: expensive", cues={"big": "expensive to run"}),
         real("timessq:1", at="And it spends", big="$5 billion+ on ads", cues={"big": "five billion dollars a year"})]
P[69] = [hero(2.2, "two point two billion", pick="cans:0", suffix="B", dec=1, kicker="Servings every day")]
P[70] = [clip("stock:2", 1, big="One last thing", cues={"big": "One last thing"})]
P[71] = [profile("buffett:7", "Warren Buffett", ["Started buying in *1988*", "*400 million* shares", "Paid about $1.3 billion"],
                 kicker="The investor", cues=["nineteen eighty eight", "four hundred million", "one point three billion"])]
P[72] = [screen("buffett_848", mark="never sold"),
         hero(850, "eight hundred and fifty million", at="Today, Coca-Cola", pick="omaha:5", prefix="$", suffix="M",
              kicker="Coca-Cola dividends to Berkshire", sub="every year")]
P[73] = [real("vault:0", label="The Vault of the Secret Formula · Atlanta", move="push"),
         screen("formula_vault", at="In twenty eleven", mark="giant steel vault")]
P[74] = [real("worldofcoke:4", big="The hidden empire", cues={"big": "hidden empire of Coca-Cola"})]
P[75] = [{"cols": [{"big": "$2,300", "sub": "the whole drink"}, {"big": "$1", "sub": "the bottling rights", "highlight": True},
                   {"big": "Forever", "sub": "a fixed price"}],
          "cues": {"c0": "about two thousand dollars", "c1": "gave away the bottles", "c2": "sell syrup, not bottles"}}]
P[76] = [clip("bottles:0", 1, big="The model that conquered the planet", cues={"big": "conquered the planet"})]
P[77] = [words(["A secret.", "A logo.", "*A feeling.*"], cues=["a secret", "a logo", "a feeling"], size=150),
         clip("pour:0", 1, at="And it lets", big="Others do the heavy lifting", cues={"big": "heavy lifting"})]
P[78] = [real("worldofcoke:7", big="Which empire next?", cues={"big": "comments"}),
         clip("city:0", 2, at="And subscribe", big="Subscribe", cues={"big": "subscribe"})]


PALETTE = [[1, RED], [6, [200, 140, 60]], [17, RED], [26, GOLD], [36, [200, 40, 40]], [48, [120, 110, 80]],
           [61, RED], [74, GOLD]]

MUSIC = [{"p": 1, "mood": "calm"}, {"p": 4, "mood": "tense"}, {"p": 6, "mood": "dark"}, {"p": 11, "mood": "build"},
         {"p": 17, "mood": "build"}, {"p": 23, "mood": "tense"}, {"p": 26, "mood": "build"}, {"p": 29, "mood": "peak"},
         {"p": 36, "mood": "dark"}, {"p": 44, "mood": "peak"}, {"p": 48, "mood": "build"}, {"p": 56, "mood": "tense"},
         {"p": 61, "mood": "build"}, {"p": 67, "mood": "peak"}, {"p": 70, "mood": "tense"}, {"p": 74, "mood": "calm"}]

SHORTS = [
    {"key": "pemberton", "title": "A wounded soldier\\Ncreated Coca-Cola", "from": 7, "to": 16, "cover": "real:pemberton_pt:0",
     "hook_line": "A *wounded* soldier",
     "hook": "Coca-Cola was created by a wounded soldier, addicted to morphine. He sold it piece by piece. And died poor."},
    {"key": "dollar", "title": "Sold for $1", "from": 18, "to": 29, "cover": "real:contour:1",
     "hook_line": "Sold for *$1*",
     "hook": "In eighteen ninety nine, the owner of Coca-Cola sold the right to bottle his drink for one dollar. "
             "And the story goes, he never even collected it."},
    {"key": "fanta", "title": "Fanta was born\\Nin wartime Germany", "from": 56, "to": 60, "cover": "real:fanta_pt:0",
     "hook_line": "Born in *wartime*",
     "hook": "Fanta was not invented in America. It was created in wartime Germany, when Coca-Cola could not get "
             "its syrup anymore."},
    {"key": "buffett", "title": "$1.3 billion\\Nthat pays $850M a year", "from": 70, "to": 73, "cover": "real:buffett:7",
     "hook_line": "*$850M* a year",
     "hook": "Warren Buffett paid about one point three billion dollars for his Coca-Cola shares. Now they pay him "
             "around eight hundred and fifty million dollars. Every year."},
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
            "title": "Coca-Cola Sold Its Biggest Business for $1",
            "titles": ["Coca-Cola Sold Its Biggest Business for $1",
                       "The $1 Deal Behind Coca-Cola's Empire",
                       "Coca-Cola Doesn't Bottle Its Own Coke"],
            "description": ("In 1899, the owner of Coca-Cola sold the right to bottle his drink across almost the entire "
                            "United States, for one dollar. That bad contract became the secret of the empire: even today, "
                            "Coca-Cola does not bottle most of its own drink.\n\n"
                            "The hidden story of Coca-Cola: John Pemberton, the wounded soldier who created it and died "
                            "poor, Asa Candler and the $1 bottling deal, the court fight over a 'perpetual' contract, the "
                            "secret formula pawned to a bank, Robert Woodruff's promise to every soldier in World War II, "
                            "the birth of Fanta in wartime Germany, and how Coca-Cola and its bottlers work today.\n\n"
                            "Figures: Coca-Cola 2025 results and 10-K, Coca-Cola history pages, Berkshire Hathaway. "
                            "That Candler never collected the dollar is how the story is usually told."),
            "tags": ["Coca-Cola", "Coke", "John Pemberton", "Asa Candler", "bottling", "secret formula",
                     "Robert Woodruff", "Fanta", "Warren Buffett", "business documentary", "brand history"],
            "thumbnails": [],
            "scenes": scenes}
    script = (HERE.parent.parent / "scripts" / "cocacola.txt").read_text(encoding="utf-8")
    script = "\n".join(l for l in script.splitlines() if not l.startswith("#"))
    errs, n = check(scenes, script)
    print(f"{len(scenes)} paragraphes decoupes sur {n}, {sum(len(s['shots']) for s in scenes)} plans")
    for e in errs:
        print("  repere introuvable :", e)
    (HERE / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
