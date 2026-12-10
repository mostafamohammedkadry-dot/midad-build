import json, re, sys, pathlib, unicodedata

root = pathlib.Path(__file__).resolve().parent.parent
job = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))

name = (job.get("name") or "تطبيقي").strip()[:40]
app_id = job.get("app_id") or ""
if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z][a-zA-Z0-9_]*)+", app_id or ""):
    slug = unicodedata.normalize("NFKD", job.get("slug") or "").encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]", "", slug.lower()) or "app"
    app_id = "com.midad.app." + slug[:24]

html = job.get("html") or "<!doctype html><html><body><h1>%s</h1></body></html>" % name

bg = (root / "app/build.gradle").read_text(encoding="utf-8")
bg = re.sub(r"applicationId\s+'[^']*'", "applicationId '%s'" % app_id, bg)
bg = re.sub(r'resValue "string", "app_name", "[^"]*"', lambda m: 'resValue "string", "app_name", %s' % json.dumps(name, ensure_ascii=False), bg)
(root / "app/build.gradle").write_text(bg, encoding="utf-8")

assets = root / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)
(assets / "index.html").write_text(html, encoding="utf-8")
print("app_id=" + app_id)
print("name=" + name)
print("html_bytes=%d" % len(html.encode("utf-8")))
