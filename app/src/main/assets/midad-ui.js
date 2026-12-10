(function () {
  if (document.getElementById('midad-ui-root')) return;
  var style = document.createElement('style');
  style.textContent = '#midad-update-bar{position:fixed;top:0;left:0;right:0;z-index:2147483646;background:#22D3A6;color:#062018;font-family:system-ui,sans-serif;font-size:13px;padding:9px 12px;text-align:center;direction:rtl;box-shadow:0 2px 6px rgba(0,0,0,.3)}#midad-report-wrap{position:fixed;left:10px;bottom:10px;z-index:2147483647;font-family:system-ui,sans-serif}#midad-report-btn{border:0;border-radius:999px;padding:7px 12px;font-size:12px;background:rgba(15,23,42,.82);color:#E5E7EB;box-shadow:0 2px 8px rgba(0,0,0,.35)}#midad-report-box{display:none;margin-top:8px;background:#0F172A;border:1px solid #334155;border-radius:12px;padding:10px;width:min(78vw,300px);direction:rtl}';
  document.head.appendChild(style);
  var root = document.createElement('div');
  root.id = 'midad-ui-root';
  root.innerHTML = '<div id="midad-update-bar" style="display:none"><span>في تحديث جديد</span><button id="midad-update-apply" type="button" style="margin-inline-start:8px;border:0;border-radius:999px;padding:5px 14px;background:#062018;color:#22D3A6;font-weight:700;font-size:13px">حدّث</button><button id="midad-update-close" type="button" style="margin-inline-start:4px;border:0;background:transparent;color:#062018;font-size:15px">&times;</button></div><div id="midad-report-wrap"><button id="midad-report-btn" type="button">&#9888; بلّغ عن مشكلة</button><div id="midad-report-box"><div style="color:#E5E7EB;font-size:13px;margin-bottom:6px">إيه المشكلة؟</div><textarea id="midad-report-text" rows="3" style="width:100%;box-sizing:border-box;border-radius:8px;border:1px solid #334155;background:#111827;color:#E5E7EB;font-size:14px;padding:8px"></textarea><div style="display:flex;gap:8px;margin-top:8px"><button id="midad-report-send" type="button" style="flex:1;border:0;border-radius:8px;padding:8px;background:#22D3A6;color:#062018;font-weight:700;font-size:13px">إرسال</button><button id="midad-report-cancel" type="button" style="border:0;border-radius:8px;padding:8px 10px;background:#334155;color:#E5E7EB;font-size:13px">إلغاء</button></div><div id="midad-report-ok" style="display:none;color:#22D3A6;font-size:12px;margin-top:6px">تم الإرسال، شكرًا</div></div></div>';
  document.body.appendChild(root);
  var bar = document.getElementById('midad-update-bar');
  var box = document.getElementById('midad-report-box');
  var ta = document.getElementById('midad-report-text');
  var ok = document.getElementById('midad-report-ok');
  window.__midadUpdateReady = function () { bar.style.display = 'block'; };
  document.getElementById('midad-update-apply').onclick = function () { if (window.MidadShell && window.MidadShell.applyUpdate) window.MidadShell.applyUpdate(); };
  document.getElementById('midad-update-close').onclick = function () { bar.style.display = 'none'; };
  document.getElementById('midad-report-btn').onclick = function () { box.style.display = box.style.display === 'block' ? 'none' : 'block'; };
  document.getElementById('midad-report-cancel').onclick = function () { box.style.display = 'none'; };
  document.getElementById('midad-report-send').onclick = function () {
    var t = (ta.value || '').trim();
    if (t.length < 3) { ta.focus(); return; }
    if (window.MidadShell && window.MidadShell.report) window.MidadShell.report(t);
    ta.value = ''; ok.style.display = 'block';
    setTimeout(function () { box.style.display = 'none'; ok.style.display = 'none'; }, 1500);
  };
})();
