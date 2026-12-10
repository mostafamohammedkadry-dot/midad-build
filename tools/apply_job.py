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
app_version = job.get("version") or ""

REPORT_SNIPPET = """
<div id="midad-report-wrap" style="position:fixed;left:10px;bottom:10px;z-index:2147483647;font-family:system-ui,sans-serif">
  <button id="midad-report-btn" type="button" style="border:0;border-radius:999px;padding:7px 12px;font-size:12px;background:rgba(15,23,42,.82);color:#E5E7EB;box-shadow:0 2px 8px rgba(0,0,0,.35)">&#9888; بلّغ عن مشكلة</button>
  <div id="midad-report-box" style="display:none;margin-top:8px;background:#0F172A;border:1px solid #334155;border-radius:12px;padding:10px;width:min(78vw,300px);direction:rtl">
    <div style="color:#E5E7EB;font-size:13px;margin-bottom:6px">إيه المشكلة؟</div>
    <textarea id="midad-report-text" rows="3" style="width:100%;box-sizing:border-box;border-radius:8px;border:1px solid #334155;background:#111827;color:#E5E7EB;font-size:14px;padding:8px"></textarea>
    <div style="display:flex;gap:8px;margin-top:8px">
      <button id="midad-report-send" type="button" style="flex:1;border:0;border-radius:8px;padding:8px;background:#22D3A6;color:#062018;font-weight:700;font-size:13px">إرسال</button>
      <button id="midad-report-cancel" type="button" style="border:0;border-radius:8px;padding:8px 10px;background:#334155;color:#E5E7EB;font-size:13px">إلغاء</button>
    </div>
    <div id="midad-report-ok" style="display:none;color:#22D3A6;font-size:12px;margin-top:6px">تم الإرسال، شكرًا</div>
  </div>
</div>
<div id="midad-update-bar" style="display:none;position:fixed;top:0;left:0;right:0;z-index:2147483646;background:#22D3A6;color:#062018;font-family:system-ui,sans-serif;font-size:13px;padding:9px 12px;text-align:center;box-shadow:0 2px 6px rgba(0,0,0,.3);direction:rtl">
  <span>في تحديث جديد</span>
  <button id="midad-update-apply" type="button" style="margin-inline-start:8px;border:0;border-radius:999px;padding:5px 14px;background:#062018;color:#22D3A6;font-weight:700;font-size:13px">حدّث</button>
  <button id="midad-update-close" type="button" style="margin-inline-start:4px;border:0;background:transparent;color:#062018;font-size:15px">&times;</button>
</div>
<script>
window.__midadUpdateReady=function(){
  var bar=document.getElementById('midad-update-bar');
  if(!bar)return;
  bar.style.display='block';
  document.getElementById('midad-update-apply').onclick=function(){
    if(window.MidadShell&&window.MidadShell.applyUpdate){window.MidadShell.applyUpdate();}
  };
  document.getElementById('midad-update-close').onclick=function(){bar.style.display='none';};
};
(function(){
  var btn=document.getElementById('midad-report-btn'),box=document.getElementById('midad-report-box'),
      ta=document.getElementById('midad-report-text'),ok=document.getElementById('midad-report-ok');
  if(!btn)return;
  btn.addEventListener('click',function(){box.style.display=box.style.display==='none'?'block':'none';});
  document.getElementById('midad-report-cancel').addEventListener('click',function(){box.style.display='none';});
  document.getElementById('midad-report-send').addEventListener('click',function(){
    var t=(ta.value||'').trim();
    if(t.length<3){ta.focus();return;}
    if(window.MidadShell&&window.MidadShell.report){window.MidadShell.report(t);}
    ta.value='';ok.style.display='block';
    setTimeout(function(){box.style.display='none';ok.style.display='none';},1500);
  });
})();
</script>
"""

if "midad-report-wrap" not in html:
    if re.search(r"</body\s*>", html, re.I):
        html = re.sub(r"</body\s*>", REPORT_SNIPPET + "</body>", html, count=1, flags=re.I)
    else:
        html = html + REPORT_SNIPPET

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
