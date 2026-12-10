const BUILD_REPO = "mostafamohammedkadry-dot/midad-build";
const JOBS_REPO = "mostafamohammedkadry-dot/midad-jobs";
const GH = "https://api.github.com";

function ghHeaders(env) {
  return {
    authorization: `Bearer ${env.GITHUB_TOKEN}`,
    accept: "application/vnd.github+json",
    "user-agent": "midad-build-worker",
    "content-type": "application/json",
  };
}
function b64(s) {
  const bytes = new TextEncoder().encode(s);
  let bin = "";
  for (let i = 0; i < bytes.length; i += 8192) {
    bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
  }
  return btoa(bin);
}

export default {
  async fetch(request, env) {
    const cors = {
      "access-control-allow-origin": "*",
      "access-control-allow-headers": "content-type,x-midad-key",
      "access-control-allow-methods": "GET,POST,OPTIONS",
    };
    if (request.method === "OPTIONS") return new Response(null, { headers: cors });
    const url = new URL(request.url);
    const json = (o, s = 200) =>
      new Response(JSON.stringify(o), {
        status: s,
        headers: { "content-type": "application/json; charset=utf-8", ...cors },
      });

    if (url.pathname === "/" ) return json({ ok: true, service: "midad-build" });

    if (url.pathname === "/build" && request.method === "POST") {
      if (request.headers.get("x-midad-key") !== env.MIDAD_KEY) return json({ error: "unauthorized" }, 401);
      let body;
      try {
        body = await request.json();
      } catch (e) {
        return json({ error: "bad_json" }, 400);
      }
      const name = String(body.name || "تطبيقي").slice(0, 40);
      const html = String(body.html || "");
      if (html.length < 40) return json({ error: "html_too_short" }, 400);
      if (html.length > 400000) return json({ error: "html_too_large" }, 413);
      const id = "b" + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
      const slug =
        String(body.slug || name)
          .toLowerCase()
          .replace(/[^a-z0-9]/g, "")
          .slice(0, 24) || "app" + id.slice(1, 7);
      const payload = { name, slug, html, app_id: "com.midad.app." + slug };

      const put = await fetch(`${GH}/repos/${JOBS_REPO}/contents/jobs/${id}.json`, {
        method: "PUT",
        headers: ghHeaders(env),
        body: JSON.stringify({ message: `job ${id}`, content: b64(JSON.stringify(payload)) }),
      });
      if (!put.ok) {
        return json({ error: "commit_failed", status: put.status, detail: (await put.text()).slice(0, 300) }, 502);
      }
      const disp = await fetch(`${GH}/repos/${BUILD_REPO}/actions/workflows/build-apk.yml/dispatches`, {
        method: "POST",
        headers: ghHeaders(env),
        body: JSON.stringify({ ref: "main", inputs: { job: id } }),
      });
      if (!disp.ok) {
        return json({ error: "dispatch_failed", status: disp.status, detail: (await disp.text()).slice(0, 300) }, 502);
      }
      return json({ job_id: id, status: "building", poll_after_seconds: 20 });
    }

    const m = url.pathname.match(/^\/status\/([a-z0-9]+)$/);
    if (m) {
      const id = m[1];
      const rel = await fetch(`${GH}/repos/${BUILD_REPO}/releases/tags/${id}`, { headers: ghHeaders(env) });
      if (rel.ok) {
        const data = await rel.json();
        const asset = (data.assets || []).find((a) => a.name.endsWith(".apk"));
        if (asset) {
          return json({
            job_id: id,
            status: "ready",
            apk_url: asset.browser_download_url,
            size: asset.size,
            app_name: data.name,
          });
        }
      }
      const runs = await fetch(`${GH}/repos/${BUILD_REPO}/actions/runs?per_page=1`, { headers: ghHeaders(env) });
      if (runs.ok) {
        const d = await runs.json();
        const run = (d.workflow_runs || [])[0];
        if (
          run &&
          run.status === "completed" &&
          run.conclusion &&
          run.conclusion !== "success" &&
          Date.now() - Date.parse(run.created_at) < 20 * 60 * 1000
        ) {
          return json({ job_id: id, status: "failed", conclusion: run.conclusion, run_url: run.html_url });
        }
      }
      return json({ job_id: id, status: "building", poll_after_seconds: 20 });
    }

    return json({ error: "not_found" }, 404);
  },
};
