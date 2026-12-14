#!/usr/bin/env python3
"""Instagram API (connexion Instagram, graph.instagram.com) para la skill octomood-reel.

El token NO está en este archivo ni en el repo: el proxy de la sesión lo añade solo
(cabecera Authorization: Bearer) a las peticiones a graph.instagram.com.
Si hiciera falta probar fuera del proxy, se puede usar la variable IG_TOKEN.

Uso:
  ig_api.py whoami                      cuenta conectada (usuario, tipo, seguidores)
  ig_api.py last [N]                    últimos N posts con sus estadísticas (por defecto 3)
  ig_api.py audience                    países de la audiencia (solo con 100+ seguidores)
  ig_api.py publish VIDEO_URL CAPTION_FILE [--cover URL] [--thumb-ms 0] [--dry-run]
                                        publica un reel; VIDEO_URL debe ser público (https)
  ig_api.py check-token                 avisa si el token caduca pronto
"""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error

HOST = "https://graph.instagram.com"
VER = os.environ.get("IG_API_VERSION", "v23.0")


def call(method, path, params=None):
    params = dict(params or {})
    if os.environ.get("IG_TOKEN"):
        params["access_token"] = os.environ["IG_TOKEN"]
    url = f"{HOST}/{VER}/{path.lstrip('/')}"
    data = None
    if method == "GET":
        if params:
            url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer PROXY_INJECTS_TOKEN")  # el proxy lo sustituye
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        sys.exit(f"ERROR {e.code} en {method} {path}: {body}")


def whoami():
    me = call("GET", "me", {"fields": "user_id,username,account_type,name,profile_picture_url,followers_count,media_count"})
    print(json.dumps(me, indent=2, ensure_ascii=False))


REEL_METRICS = "views,reach,saved,shares,likes,comments,total_interactions,ig_reels_avg_watch_time,ig_reels_video_view_total_time"
POST_METRICS = "views,reach,saved,shares,likes,comments,total_interactions"


def last(n=3):
    media = call("GET", "me/media", {"fields": "id,caption,media_type,media_product_type,timestamp,permalink", "limit": n})
    out = []
    for m in media.get("data", []):
        metrics = REEL_METRICS if m.get("media_product_type") == "REELS" else POST_METRICS
        ins = call("GET", f"{m['id']}/insights", {"metric": metrics})
        m["insights"] = {i["name"]: i["values"][0]["value"] if i.get("values") else i.get("total_value", {}).get("value")
                         for i in ins.get("data", [])}
        m["caption"] = (m.get("caption") or "")[:80]
        out.append(m)
    print(json.dumps(out, indent=2, ensure_ascii=False))


def audience():
    res = {}
    for metric in ("engaged_audience_demographics", "follower_demographics"):
        params = {"metric": metric, "period": "lifetime", "metric_type": "total_value", "breakdown": "country"}
        if metric == "engaged_audience_demographics":
            params["timeframe"] = "this_week"
        try:
            res[metric] = call("GET", "me/insights", params)
        except SystemExit as e:  # con menos de 100 seguidores Instagram no da estos datos
            res[metric] = str(e)
    print(json.dumps(res, indent=2, ensure_ascii=False))


def publish(video_url, caption_file, cover=None, thumb_ms=None, dry=False):
    caption = open(caption_file, encoding="utf-8").read().strip()
    if len(caption) > 2200 or caption.count("#") > 30:
        sys.exit("ERROR: descripción demasiado larga o con demasiados hashtags")
    params = {"media_type": "REELS", "video_url": video_url, "caption": caption, "share_to_feed": "true"}
    if cover:
        params["cover_url"] = cover
    if thumb_ms is not None:
        params["thumb_offset"] = str(thumb_ms)
    if dry:
        print(json.dumps({"dry_run": params}, indent=2, ensure_ascii=False)); return
    c = call("POST", "me/media", params)
    cid = c["id"]
    print("contenedor:", cid)
    for _ in range(60):  # hasta 10 min de procesado
        st = call("GET", cid, {"fields": "status_code,status"})
        print("estado:", st.get("status_code"))
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"ERROR al procesar el vídeo: {st}")
        time.sleep(10)
    else:
        sys.exit("ERROR: Instagram no terminó de procesar el vídeo en 10 min")
    pub = call("POST", "me/media_publish", {"creation_id": cid})
    info = call("GET", pub["id"], {"fields": "permalink,timestamp"})
    print(json.dumps({"publicado": pub["id"], **info}, indent=2, ensure_ascii=False))


def check_token():
    # graph.instagram.com no expone la caducidad sin el token en claro; probamos que funciona
    me = call("GET", "me", {"fields": "username"})
    print("token OK para @" + me.get("username", "?"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == "whoami": whoami()
    elif cmd == "last": last(int(a[1]) if len(a) > 1 else 3)
    elif cmd == "audience": audience()
    elif cmd == "check-token": check_token()
    elif cmd == "publish":
        def opt(n):
            return a[a.index(n) + 1] if n in a else None
        publish(a[1], a[2], cover=opt("--cover"), thumb_ms=opt("--thumb-ms"), dry="--dry-run" in a)
    else:
        sys.exit(__doc__)
