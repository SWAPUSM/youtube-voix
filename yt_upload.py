"""Publie des Shorts directement sur YouTube (API officielle), sans Buffer.
python yt_upload.py videos/<dossier>/yt_posts.json
Chaque post : key, url, title, text, publishAt (ISO, optionnel : sinon public tout de suite)."""
import os, sys, json, re, urllib.request, urllib.parse, urllib.error
d = urllib.parse.urlencode({"client_id": os.environ["CID"].strip(), "client_secret": os.environ["CSEC"].strip(),
                            "refresh_token": os.environ["RT"].strip(), "grant_type": "refresh_token"}).encode()
TOK = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", d))["access_token"]
print("::add-mask::" + TOK)
path = sys.argv[1]
data = json.load(open(path))
ids_file = os.path.join(os.path.dirname(path), "yt_ids.txt")
done = open(ids_file).read() if os.path.exists(ids_file) else ""
for p in data["posts"]:
    if p["key"] in {l.split()[0] for l in done.splitlines() if l.strip()}:
        print("deja fait", p["key"]); continue
    try:
        vid = urllib.request.urlopen(p["url"]).read()
    except Exception as e:
        print("video introuvable", p["key"], e); continue
    tags = re.findall(r"#(\w+)", p["text"])
    status = {"privacyStatus": "public", "selfDeclaredMadeForKids": False}
    if p.get("publishAt"):
        status = {"privacyStatus": "private", "publishAt": p["publishAt"], "selfDeclaredMadeForKids": False}
    meta = {"snippet": {"title": p["title"], "description": p["text"], "tags": tags, "categoryId": "27"}, "status": status}
    req = urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status&notifySubscribers=true",
                                 json.dumps(meta).encode(), {"Authorization": "Bearer " + TOK, "Content-Type": "application/json; charset=UTF-8",
                                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(vid))})
    try:
        loc = urllib.request.urlopen(req).headers["Location"]
        r = urllib.request.Request(loc, vid, {"Authorization": "Bearer " + TOK, "Content-Type": "video/mp4"}, method="PUT")
        out = json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e:
        print("ERREUR", p["key"], e.code, e.read().decode()[:500]); continue
    print("OK", p["key"], out["id"], out["status"].get("privacyStatus"), out["status"].get("publishAt"))
    with open(ids_file, "a") as f:
        f.write(f"{p['key']} {out['id']} {p.get('publishAt') or 'maintenant'}\n")
