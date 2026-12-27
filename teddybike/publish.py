"""Programme dans Buffer les 3 posts d'une semaine Teddy Bike (Instagram, Facebook et TikTok).

python teddybike/publish.py 2026-12-07
Les fichiers doivent deja etre sur la branche teddybike-media (le robot GitHub s'en charge).
"""
import datetime as dt, json, os, sys, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
API = "https://api.buffer.com"
REPO = os.environ.get("GITHUB_REPOSITORY", "SWAPUSM/youtube-voix")
HOUR_UTC = 10  # 17:00 a Koh Samui


def gql(key, query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(API, body, {"Content-Type": "application/json", "Authorization": "Bearer " + key,
                                             "User-Agent": "teddy-bike-samui/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            out = json.load(r)
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:1500]); raise
    if out.get("errors"):
        print("ERREURS:", json.dumps(out["errors"])[:1500])
    return out.get("data") or {}


def due(monday, offset_days):
    d = dt.datetime.fromisoformat(monday).replace(tzinfo=dt.timezone.utc) + dt.timedelta(days=offset_days, hours=HOUR_UTC)
    now = dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=20)
    return max(d, now).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def main(week):
    key = (os.environ.get("BUFFER_API_KEY_BIKE") or "").strip()
    if key and not key.isascii():
        print("La cle BUFFER_API_KEY_BIKE contient des caracteres bizarres (accents, espaces speciaux, texte traduit ?) : il faut la recopier.")
        sys.exit(1)
    if not key:
        print("Pas encore de cle BUFFER_API_KEY_BIKE : posts fabriques mais pas programmes.")
        return
    P = json.load(open(HERE / "work" / week / "posts.json"))
    base = f"https://raw.githubusercontent.com/{REPO}/teddybike-media/{week}/"
    orgs = gql(key, "query { account { organizations { id name } } }")["account"]["organizations"]
    # Une meme cle peut ouvrir plusieurs organisations Buffer (Teddy Bike, Hidden Empires...) : on prend celle de Teddy Bike.
    chans = []
    for o in orgs:
        cs = gql(key, "query($o: OrganizationId!) { channels(input:{organizationId:$o}) { id name displayName service } }",
                 {"o": o["id"]}).get("channels", [])
        print("organisation Buffer:", o.get("name"), [c.get("displayName") or c.get("name") for c in cs])
        if "teddy" in (" ".join(f'{c.get("name")} {c.get("displayName")}' for c in cs) + " " + str(o.get("name"))).lower():
            chans = cs; break
        chans = chans or cs
    by = {c["service"].lower(): c for c in chans}
    print("comptes Buffer:", {k: v.get("displayName") or v.get("name") for k, v in by.items()})
    # Securite : la cle doit etre celle du Buffer de Teddy Bike (jamais celui des videos YouTube).
    names = " ".join(f'{c.get("name")} {c.get("displayName")}' for c in chans).lower()
    if "teddy" not in names:
        print("MAUVAIS COMPTE BUFFER : aucun compte Teddy Bike avec cette cle. Rien n'est programme.")
        out = HERE / "published" / f"{week}.json"
        if os.environ.get("RESET") == "oui" and out.exists():  # on retire les posts mis par erreur sur ce compte
            for k, pid in json.load(open(out)).get("buffer_ids", {}).items():
                r = gql(key, """mutation($i: DeletePostInput!) { deletePost(input:$i) { __typename ... on MutationError { message } } }""", {"i": {"id": pid}})
                print("supprime (mauvais compte)", k, pid, r)
            out.unlink()
            return  # pour que le robot enregistre la suppression
        sys.exit(1)
    mut = """mutation($i: CreatePostInput!) { createPost(input:$i) {
      ... on PostActionSuccess { post { id dueAt } } ... on MutationError { message } } }"""
    posts = [
        ("reel", due(P["monday"], 0), P["reel"]["caption"],
         [{"video": {"url": base + P["reel"]["file"], "metadata": {"thumbnailOffset": 2600}}}],
         {"instagram": {"type": "reel", "shouldShareToFeed": True}, "facebook": {"type": "reel"}, "tiktok": {"title": "Teddy Bike Samui"}}),
        ("carousel", due(P["monday"], 2), P["carousel"]["caption"],
         [{"image": {"url": base + f}} for f in P["carousel"]["files"]],
         {"instagram": {"type": "post", "shouldShareToFeed": True}, "facebook": {"type": "post"}, "tiktok": {"title": "Teddy Bike Samui"}}),
        ("friday", due(P["monday"], 4), P["friday"]["caption"],
         [{"video": {"url": base + P["friday"]["file"], "metadata": {"thumbnailOffset": 2600}}}] if P["friday"]["file"].endswith(".mp4")
         else [{"image": {"url": base + P["friday"]["file"]}}],
         {"instagram": {"type": "reel", "shouldShareToFeed": True}, "facebook": {"type": "reel"}, "tiktok": {"title": "Teddy Bike Samui"}} if P["friday"]["file"].endswith(".mp4")
         else {"instagram": {"type": "post", "shouldShareToFeed": True}, "facebook": {"type": "post"}, "tiktok": {"title": "Teddy Bike Samui"}}),
    ]
    only = [x for x in os.environ.get("ONLY", "").replace(",", " ").split() if x]
    # Securite : un post dont l'heure est deja passee (deja publie) n'est jamais supprime ni refait.
    now = dt.datetime.now(dt.timezone.utc)
    start = dt.datetime.fromisoformat(P["monday"]).replace(tzinfo=dt.timezone.utc) + dt.timedelta(hours=HOUR_UTC)
    past = {n for n, off in (("reel", 0), ("carousel", 2), ("friday", 4)) if start + dt.timedelta(days=off) <= now}
    past -= set(only)  # un post passe n'est refait que si on le demande expres avec "only" (il part alors tout de suite)
    if past:
        print("deja publies, on n'y touche pas :", sorted(past))
    out = HERE / "published" / f"{week}.json"
    done = json.load(open(out)).get("buffer_ids", {}) if out.exists() else {}
    if os.environ.get("RESET") == "oui" and done:  # on enleve d'abord les posts deja programmes
        for k, pid in list(done.items()):
            if (only and k.split("-")[0] not in only) or k.split("-")[0] in past:  # on ne touche pas aux posts qu'on ne refait pas
                continue
            r = gql(key, """mutation($i: DeletePostInput!) { deletePost(input:$i) { __typename ... on MutationError { message } } }""", {"i": {"id": pid}})
            print("supprime", k, pid, r)
            done.pop(k)
    ok = 0
    for name, when, text, assets, meta in posts:
        if (only and name not in only) or name in past:
            continue
        for svc in ("instagram", "facebook", "tiktok"):
            c = by.get(svc)
            if not c:
                print("pas de compte", svc); continue
            inp = {"text": text, "channelId": c["id"], "schedulingType": "automatic", "mode": "customScheduled",
                   "dueAt": when, "needsApproval": False, "assets": assets, "metadata": {svc: meta[svc]}}
            r = gql(key, mut, {"i": inp}).get("createPost") or {}
            if "post" not in r and len(meta[svc]) > 1:  # deuxieme essai : seulement le type
                print(svc, name, "1er essai:", r)
                inp["metadata"] = {svc: {k: v for k, v in meta[svc].items() if k == "type"} or meta[svc]}
                r = gql(key, mut, {"i": inp}).get("createPost") or {}
            print(svc, name, when, "->", r)
            if "post" in r:
                ok += 1; done[f"{name}-{svc}"] = r["post"]["id"]
    out.parent.mkdir(exist_ok=True)
    json.dump({"week": week, "buffer_ids": done, "media": base}, open(out, "w"), indent=1)
    print("Programmes:", ok)
    if ok == 0 and not past:
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1])
