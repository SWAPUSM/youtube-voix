"""Envoie les Shorts dans Buffer (TikTok, Instagram, YouTube Shorts).
python buffer_post.py discover          -> affiche organisations, comptes et schema
python buffer_post.py post <video>      -> programme les Shorts de videos/<video>/buffer.json
"""
import json, os, sys, urllib.request

API = "https://api.buffer.com"
KEY = os.environ["BUFFER_API_KEY"].strip()


def gql(query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(API, body, {"Content-Type": "application/json",
                                             "Authorization": "Bearer " + KEY,
                                             "User-Agent": "hidden-empires/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            out = json.load(r)
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:2000]); raise
    if out.get("errors"):
        print("ERREURS:", json.dumps(out["errors"], indent=1)[:3000])
    return out.get("data") or {}


def org_and_channels():
    d = gql("query { account { organizations { id name } } }")
    orgs = d["account"]["organizations"]
    ch = gql("query($o: OrganizationId!) { channels(input:{organizationId:$o}) { id name displayName service } }",
             {"o": orgs[0]["id"]})
    return orgs[0]["id"], ch.get("channels", [])


def show_type(name):
    d = gql("""query($n:String!){ __type(name:$n){ name kind
      inputFields{ name type{ name kind ofType{ name kind ofType{ name kind } } } }
      enumValues{ name } fields{ name } } }""", {"n": name})
    t = d.get("__type")
    print(json.dumps(t, indent=1)[:4000])
    return t


def discover():
    org, ch = org_and_channels()
    print("ORG", org)
    for c in ch:
        print("CHANNEL", c)
    seen = set()
    todo = ["CreatePostInput"]
    while todo:
        n = todo.pop(0)
        if n in seen or len(seen) > 25:
            continue
        seen.add(n)
        t = show_type(n)
        for f in (t or {}).get("inputFields") or []:
            ty = f["type"]
            while ty and not ty.get("name"):
                ty = ty.get("ofType")
            if ty and ty["kind"] in ("INPUT_OBJECT", "ENUM") and any(
                    k in ty["name"] for k in ("Meta", "Youtube", "YouTube", "Instagram", "Tiktok", "TikTok",
                                              "Asset", "Video", "Facebook", "CreatePost", "Scheduling", "Mode")):
                todo.append(ty["name"])


def post(video):
    fname = os.environ.get("BUFFER_FILE", "buffer.json")
    cfg = json.load(open(f"videos/{video}/{fname}"))
    for p in cfg["posts"]:
        if p.get("url") == "__VIDEO_URL__":
            p["url"] = os.environ["VIDEO_URL"]
    org, ch = org_and_channels()
    by = {c["service"].lower(): c for c in ch}
    print("comptes:", {k: v["displayName"] or v["name"] for k, v in by.items()})
    mut = """mutation($i: CreatePostInput!) { createPost(input:$i) {
      ... on PostActionSuccess { post { id dueAt } } ... on MutationError { message } } }"""
    ok = 0
    for p in cfg["posts"]:
        for svc in p.get("services", ["tiktok", "instagram", "youtube"]):
            c = by.get(svc)
            if not c:
                print("pas de compte", svc); continue
            inp = {"text": p["text"], "channelId": c["id"], "schedulingType": "automatic",
                   "mode": "customScheduled", "dueAt": p["due"], "needsApproval": False,
                   "assets": ([{"image": {"url": u}} for u in p["images"]] if p.get("images") else
                              [{"video": {"url": p["url"], "metadata": {"thumbnailOffset": p.get("thumb_ms", 1500)}}}])}
            if p.get("thumbnail") and not p.get("images"):
                inp["assets"][0]["video"]["thumbnailUrl"] = p["thumbnail"]
            meta = p.get("metadata", {}).get(svc) or cfg.get("metadata", {}).get(svc)
            if meta:
                meta = json.loads(json.dumps(meta).replace("{title}", p["title"]))
                inp["metadata"] = {svc: meta}
            r = gql(mut, {"i": inp}).get("createPost") or {}
            print(svc, p["key"], "->", r)
            ok += 1 if "post" in r else 0
    print("OK", ok)
    if ok == 0:
        sys.exit(1)


if __name__ == "__main__":
    if sys.argv[1] == "delete":
        for pid in sys.argv[2].split(","):
            r = gql("""mutation($i: DeletePostInput!) { deletePost(input:$i) {
              __typename ... on MutationError { message } } }""", {"i": {"id": pid.strip()}})
            print("delete", pid, r)
    elif sys.argv[1] == "status":
        show_type("Post")
        for pid in sys.argv[2].split(","):
            print(pid, json.dumps(gql("query($i: PostId!){ post(input:{id:$i}){ id status dueAt sentAt error { message } } }", {"i": pid})))
    elif sys.argv[1] == "types":
        for n in sys.argv[2].split(","):
            show_type(n)
    elif sys.argv[1] == "discover":
        discover()
    else:
        post(sys.argv[2])
