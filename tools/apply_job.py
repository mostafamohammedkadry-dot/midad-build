import json, re, sys, pathlib, unicodedata

root = pathlib.Path(__file__).resolve().parent.parent
job_path = pathlib.Path(sys.argv[1])
job = json.loads(job_path.read_text(encoding="utf-8"))

name = (job.get("name") or "تطبيقي").strip()[:40]
job_id = job.get("job_id") or job_path.stem
app_id = job.get("app_id") or ""
if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z][a-zA-Z0-9_]*)+", app_id or ""):
    slug = unicodedata.normalize("NFKD", job.get("slug") or "").encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]", "", slug.lower()) or "app" + re.sub(r"[^a-z0-9]", "", job_id.lower())[:6]
    app_id = "com.midad.app." + slug[:24]

html = job.get("html") or "<!doctype html><html><body><h1>%s</h1></body></html>" % name
proxy_base = job.get("proxy_base") or "https://midad-build.mostafamohammedkadry.workers.dev"
app_key = job.get("app_key") or ""

bg = (root / "app/build.gradle").read_text(encoding="utf-8")
bg = re.sub(r"applicationId\s+'[^']*'", lambda m: "applicationId '%s'" % app_id, bg)
bg = re.sub(r'resValue "string", "app_name", "[^"]*"',
            lambda m: 'resValue "string", "app_name", %s' % json.dumps(name, ensure_ascii=False), bg)
(root / "app/build.gradle").write_text(bg, encoding="utf-8")

assets = root / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)
(assets / "index.html").write_text(html, encoding="utf-8")

tpl = (root / "app/src/main/java/com/midad/shell/MainActivity.java.tpl").read_text(encoding="utf-8")
java = (tpl.replace("__APP_ID__", job_id)
           .replace('"__APP_NAME_JSON__"', json.dumps(name, ensure_ascii=False))
           .replace("__PROXY_BASE__", proxy_base)
           .replace("__APP_KEY__", app_key))
(root / "app/src/main/java/com/midad/shell/MainActivity.java").write_text(java, encoding="utf-8")

print("app_id=" + app_id)
print("name=" + name)
print("job_id=" + job_id)
print("html_bytes=%d" % len(html.encode("utf-8")))
