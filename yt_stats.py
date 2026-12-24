import os, sys, json, csv, io, datetime, urllib.request, urllib.parse, urllib.error
def token():
    d = urllib.parse.urlencode({"client_id":os.environ["CID"].strip(),"client_secret":os.environ["CSEC"].strip(),"refresh_token":os.environ["RT"].strip(),"grant_type":"refresh_token"}).encode()
    t = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", d))["access_token"]
    print("::add-mask::"+t); return t
TOK = token()
def call(u, data=None, raw=False):
    r = urllib.request.Request(u, data=json.dumps(data).encode() if data else None, headers={"Authorization":"Bearer "+TOK, "Content-Type":"application/json"})
    try:
        b = urllib.request.urlopen(r).read()
        return b.decode() if raw else json.loads(b or b"{}")
    except urllib.error.HTTPError as e:
        return {"erreur": e.code, "detail": e.read().decode()[:400]}
RP = "https://youtubereporting.googleapis.com/v1"
def setup():
    types = call(RP+"/reportTypes").get("reportTypes", [])
    print("TYPES REACH:", [t["id"] for t in types if "reach" in t["id"]])
    jobs = call(RP+"/jobs").get("jobs", [])
    have = {j["reportTypeId"] for j in jobs}
    for t in types:
        if "reach" in t["id"] and t["id"] not in have:
            print("JOB CREE:", call(RP+"/jobs", {"reportTypeId": t["id"], "name": "he_"+t["id"]}))
    print("JOBS:", [(j["reportTypeId"], j["id"]) for j in call(RP+"/jobs").get("jobs", [])])
def a(params):
    return call("https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&"+urllib.parse.urlencode(params))
def bilan():
    today = datetime.date.today()
    s7, p7 = today - datetime.timedelta(days=7), today - datetime.timedelta(days=14)
    m = "views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost"
    for lab, st, en in [("7 DERNIERS JOURS", s7, today), ("7 JOURS D'AVANT", p7, s7 - datetime.timedelta(days=1))]:
        r = a({"startDate": st, "endDate": en, "metrics": m})
        print(lab, dict(zip([h["name"] for h in r.get("columnHeaders", [])], (r.get("rows") or [[]])[0])))
    ch = call("https://www.googleapis.com/youtube/v3/channels?part=statistics,contentDetails&mine=true")["items"][0]
    print("CHAINE:", ch["statistics"])
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    vids = call(f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails,snippet&maxResults=50&playlistId={up}").get("items", [])
    ids = [v["contentDetails"]["videoId"] for v in vids]
    info = {}
    for v in call("https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id="+",".join(ids)).get("items", []):
        info[v["id"]] = v
    r = a({"startDate": s7, "endDate": today, "metrics": "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained", "dimensions": "video", "sort": "-views", "maxResults": 50})
    print("\nPAR VIDEO (7 jours): id | titre | durée | vues7j | minutes | durée moy s | % vu | abonnés | vues totales | likes | commentaires")
    for row in r.get("rows", []):
        v = info.get(row[0], {}); sn = v.get("snippet", {}); stt = v.get("statistics", {})
        print(row[0], "|", sn.get("title"), "|", v.get("contentDetails", {}).get("duration"), "|", *row[1:], "|", stt.get("viewCount"), stt.get("likeCount"), stt.get("commentCount"), sep=" ")
    r = a({"startDate": s7, "endDate": today, "metrics": "views", "dimensions": "insightTrafficSourceType", "sort": "-views"})
    print("\nSOURCES:", r.get("rows"))
    r = a({"startDate": s7, "endDate": today, "metrics": "views", "dimensions": "country", "sort": "-views", "maxResults": 8})
    print("PAYS:", r.get("rows"))
    # CTR (rapports reach)
    for j in call(RP+"/jobs").get("jobs", []):
        reps = call(f"{RP}/jobs/{j['id']}/reports").get("reports", [])
        print(f"\nREACH {j['reportTypeId']}: {len(reps)} rapports")
        agg = {}
        for rep in reps[:7]:
            txt = call(rep["downloadUrl"], raw=True)
            if not isinstance(txt, str): continue
            for row in csv.DictReader(io.StringIO(txt)):
                vid = row.get("video_id"); imp = float(row.get("video_thumbnail_impressions") or 0)
                ctr = float(row.get("video_thumbnail_impressions_ctr") or 0)
                g = agg.setdefault(vid, [0, 0]); g[0] += imp; g[1] += imp * ctr
        for vid, (imp, clk) in sorted(agg.items(), key=lambda x: -x[1][0])[:30]:
            print("CTR", vid, info.get(vid, {}).get("snippet", {}).get("title"), "| impressions:", int(imp), "| CTR:", round(100 * clk / imp, 2) if imp else 0, "%")
def recent():
    ch = call("https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true")["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    items = call(f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=15&playlistId={up}").get("items", [])
    ids = ",".join(i["contentDetails"]["videoId"] for i in items)
    for v in call("https://www.googleapis.com/youtube/v3/videos?part=snippet,status,statistics&id="+ids).get("items", []):
        print("VID", v["id"], v.get("statistics",{}).get("viewCount"), v["snippet"]["publishedAt"], v["status"]["privacyStatus"], v["status"].get("publishAt"), v["status"].get("uploadStatus"), "|", v["snippet"]["title"])
def settitle(vid, title):
    v = call("https://www.googleapis.com/youtube/v3/videos?part=snippet&id="+vid)["items"][0]
    sn = v["snippet"]; old = sn["title"]
    body = {"id": vid, "snippet": {k: sn[k] for k in ("title","description","tags","categoryId","defaultLanguage","defaultAudioLanguage") if k in sn}}
    body["snippet"]["title"] = title
    r = urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?part=snippet", json.dumps(body).encode(),
                               {"Authorization":"Bearer "+TOK, "Content-Type":"application/json"}, method="PUT")
    out = json.load(urllib.request.urlopen(r))
    print("TITRE", vid, "|", old, "->", out["snippet"]["title"])
def settags(vid, tags):
    v = call("https://www.googleapis.com/youtube/v3/videos?part=snippet&id="+vid)["items"][0]
    sn = v["snippet"]
    body = {"id": vid, "snippet": {k: sn[k] for k in ("title","description","categoryId","defaultLanguage","defaultAudioLanguage") if k in sn}}
    body["snippet"]["tags"] = tags
    r = urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?part=snippet", json.dumps(body).encode(),
                               {"Authorization":"Bearer "+TOK, "Content-Type":"application/json"}, method="PUT")
    out = json.load(urllib.request.urlopen(r)); print("TAGS", vid, out["snippet"].get("tags"))
def comment(vid, text):
    body = {"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": text}}}}
    out = call("https://www.googleapis.com/youtube/v3/commentThreads?part=snippet", body)
    print("COMMENTAIRE", vid, out.get("id") or out)
def replyto(vid, who, text):
    th = call(f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId={vid}&maxResults=50")
    for t in th.get("items", []):
        c = t["snippet"]["topLevelComment"]
        if who.lower() in c["snippet"]["authorDisplayName"].lower():
            out = call("https://www.googleapis.com/youtube/v3/comments?part=snippet", {"snippet": {"parentId": c["id"], "textOriginal": text}})
            print("REPONSE", c["snippet"]["authorDisplayName"], out.get("id") or out); return
    print("REPONSE introuvable", [t["snippet"]["topLevelComment"]["snippet"]["authorDisplayName"] for t in th.get("items", [])], th.get("erreur"))
def comments(hours=24):
    import datetime
    ch = call("https://www.googleapis.com/youtube/v3/channels?part=id&mine=true")["items"][0]["id"]
    lim = datetime.datetime.utcnow() - datetime.timedelta(hours=hours)
    th = call(f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet,replies&allThreadsRelatedToChannelId={ch}&maxResults=100&order=time")
    for t in th.get("items", []):
        c = t["snippet"]["topLevelComment"]["snippet"]
        reps = t.get("replies", {}).get("comments", [])
        me = c.get("authorChannelId", {}).get("value") == ch
        answered = any(r["snippet"].get("authorChannelId", {}).get("value") == ch for r in reps)
        last = max([c["publishedAt"]] + [r["snippet"]["publishedAt"] for r in reps])
        if datetime.datetime.strptime(last[:19], "%Y-%m-%dT%H:%M:%S") < lim: continue
        print("COM", t["snippet"]["videoId"], c["publishedAt"], "CHAINE" if me else ("REPONDU" if answered else "ARepondre"), "|", c["authorDisplayName"], "|", c["textOriginal"].replace("\n", " ")[:300])
        for r in reps: print("   REP", r["snippet"]["publishedAt"], "|", r["snippet"]["authorDisplayName"], "|", r["snippet"]["textOriginal"].replace("\n", " ")[:200])
    print("COM total", len(th.get("items", [])), th.get("erreur", ""))
if sys.argv[1].startswith("comments"):
    comments(int(sys.argv[1].split("|")[1]) if "|" in sys.argv[1] else 24)
elif sys.argv[1].startswith("retention|"):
    import datetime as _d
    for vid in sys.argv[1].split("|")[1].split(","):
        r = a({"startDate": "2026-11-20", "endDate": _d.date.today(), "metrics": "audienceWatchRatio,relativeRetentionPerformance",
               "dimensions": "elapsedVideoTimeRatio", "filters": "video=="+vid})
        rows = r.get("rows") or []
        pts = {round(x[0],2): round(x[1],2) for x in rows}
        pick = [0.01,0.03,0.05,0.1,0.2,0.3,0.5,0.7,0.9,1.0]
        print("RET", vid, len(rows), [(k, pts.get(k)) for k in pick], r.get("erreur",""))
elif sys.argv[1].startswith("replies|"):
    r = call("https://www.googleapis.com/youtube/v3/comments?part=snippet&maxResults=20&parentId="+sys.argv[1].split("|")[1])
    for c in r.get("items", []): print("REP", c["snippet"]["authorDisplayName"], c["snippet"].get("moderationStatus"), c["snippet"]["textOriginal"][:80])
    print("REP total", len(r.get("items", [])), r.get("erreur",""))
elif sys.argv[1].startswith("replyto|"):
    _, vid, who, text = sys.argv[1].split("|", 3); replyto(vid, who, text)
elif sys.argv[1].startswith("settags|"):
    _, vid, tags = sys.argv[1].split("|", 2); settags(vid, [t.strip() for t in tags.split(",") if t.strip()])
elif sys.argv[1].startswith("comment|"):
    _, vid, text = sys.argv[1].split("|", 2); comment(vid, text)
elif sys.argv[1].startswith("delete|"):
    for vid in sys.argv[1].split("|")[1].split(","):
        r = urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?id="+vid, headers={"Authorization":"Bearer "+TOK}, method="DELETE")
        try: urllib.request.urlopen(r); print("SUPPRIME", vid)
        except urllib.error.HTTPError as e: print("ECHEC", vid, e.code, e.read().decode()[:200])
elif sys.argv[1].startswith("settitle|"):
    _, vid, title = sys.argv[1].split("|", 2); settitle(vid, title)
else:
    {"setup": setup, "bilan": bilan, "recent": recent}[sys.argv[1]]()
