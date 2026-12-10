package com.midad.shell;

import android.app.Activity;
import android.content.Context;
import android.graphics.Color;
import android.os.Bundle;
import android.view.KeyEvent;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;

public class MainActivity extends Activity {
    private static final String APP_ID = "localtest1";
    private static final String APP_NAME = "ساعة إيقاف";
    private static final String BASE = "https://midad-build.mostafamohammedkadry.workers.dev";

    private WebView web;

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setAllowFileAccessFromFileURLs(true);
        s.setAllowUniversalAccessFromFileURLs(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setJavaScriptCanOpenWindowsAutomatically(true);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        web.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageFinished(WebView view, String url) {
                view.evaluateJavascript(readAsset("midad-ui.js"), null);
            }
        });
        web.setWebChromeClient(new WebChromeClient());
        web.setBackgroundColor(Color.parseColor("#0B0F19"));
        web.addJavascriptInterface(new Bridge(), "MidadShell");
        setContentView(web);
        show(readCacheOrBundled());
        checkForUpdate();
    }

    private String readCacheOrBundled() {
        File f = new File(getFilesDir(), "doc.html");
        if (f.exists()) {
            String cached = readFile(f);
            if (cached != null && cached.length() > 40) return cached;
        }
        return readAsset("index.html");
    }

    private void show(final String html) {
        runOnUiThread(() -> web.loadDataWithBaseURL("file:///android_asset/", html, "text/html", "utf-8", null));
    }

    private void checkForUpdate() {
        new Thread(() -> {
            try {
                URL u = new URL(BASE + "/app/" + APP_ID + "/doc");
                HttpURLConnection c = (HttpURLConnection) u.openConnection();
                c.setConnectTimeout(8000);
                c.setReadTimeout(15000);
                c.setRequestProperty("accept", "text/html");
                if (c.getResponseCode() != 200) return;
                String version = c.getHeaderField("x-midad-version");
                String body = readAll(c.getInputStream());
                if (body == null || body.length() < 40) return;
                File vf = new File(getFilesDir(), "doc.version");
                String have = vf.exists() ? readFile(vf) : null;
                if (version != null && version.equals(have)) return;
                writeFile(new File(getFilesDir(), "doc.html"), body);
                if (version != null) writeFile(vf, version);
                runOnUiThread(() -> {
                    if (web != null) web.evaluateJavascript("window.__midadUpdateReady&&window.__midadUpdateReady()", null);
                });
            } catch (Exception ignored) {
            }
        }).start();
    }

    private class Bridge {
        @JavascriptInterface
        public void applyUpdate() {
            final String html = readCacheOrBundled();
            runOnUiThread(() -> {
                if (web != null) web.loadDataWithBaseURL("file:///android_asset/", html, "text/html", "utf-8", null);
            });
        }

        @JavascriptInterface
        public void report(final String text) {
            new Thread(() -> {
                boolean ok = false;
                try {
                    JSONObject o = new JSONObject();
                    o.put("app_id", APP_ID);
                    o.put("app_name", APP_NAME);
                    o.put("text", text);
                    File vf0 = new File(getFilesDir(), "doc.version");
                    o.put("version", vf0.exists() ? String.valueOf(readFile(vf0)) : "");
                    byte[] payload = o.toString().getBytes(StandardCharsets.UTF_8);
                    HttpURLConnection c = (HttpURLConnection) new URL(BASE + "/report").openConnection();
                    c.setRequestMethod("POST");
                    c.setConnectTimeout(8000);
                    c.setReadTimeout(15000);
                    c.setDoOutput(true);
                    c.setRequestProperty("content-type", "application/json; charset=utf-8");
                    c.setRequestProperty("x-midad-key", "07c2d44f40d062a05316f6b88bb3ce9d");
                    try (OutputStream os = c.getOutputStream()) {
                        os.write(payload);
                    }
                    ok = c.getResponseCode() == 200;
                } catch (Exception ignored) {
                }
                final boolean sent = ok;
                runOnUiThread(() -> Toast.makeText(MainActivity.this,
                        sent ? "وصلنا بلاغك، شكرًا" : "مش قادر أبعت البلاغ، جرّب تاني",
                        Toast.LENGTH_SHORT).show());
            }).start();
        }
    }

    private String readAsset(String name) {
        try (InputStream in = getAssets().open(name)) {
            return readAll(in);
        } catch (Exception e) {
            return "<html dir=\"rtl\"><body style=\"background:#0B0F19;color:#E5E7EB;font-family:sans-serif;padding:24px\"><h3>التطبيق مش مظبوط</h3><p>جرّب تقفله وتفتحه تاني.</p></body></html>";
        }
    }

    private static String readAll(InputStream in) {
        try {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            return new String(out.toByteArray(), StandardCharsets.UTF_8);
        } catch (Exception e) {
            return null;
        }
    }

    private static String readFile(File f) {
        try (InputStream in = new java.io.FileInputStream(f)) {
            return readAll(in);
        } catch (Exception e) {
            return null;
        }
    }

    private static void writeFile(File f, String text) {
        try (FileOutputStream out = new FileOutputStream(f)) {
            out.write(text.getBytes(StandardCharsets.UTF_8));
        } catch (Exception ignored) {
        }
    }

    @Override
    public boolean onKeyDown(int code, KeyEvent e) {
        if (code == KeyEvent.KEYCODE_BACK && web != null && web.canGoBack()) {
            web.goBack();
            return true;
        }
        return super.onKeyDown(code, e);
    }
}
