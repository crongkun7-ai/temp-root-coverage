// TempRoot 自动上报接收端（Cloudflare Worker 免费档）
// 软件 POST 机型上报 JSON 到 /report，本 Worker 校验后用仓库专属令牌
// 在 GitHub 仓库创建 device-report Issue；汇总由 GitHub Actions 完成。
// 令牌只存在 Worker Secret（GITHUB_TOKEN），绝不写进 APK 或仓库。

const REPO = "crongkun7-ai/temp-root-coverage";
const MAX_BYTES = 16 * 1024;
const ALLOWED_STATUS = new Set(["exact", "family-beta", "patched", "no-match"]);

function json(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json; charset=utf-8" },
  });
}

function clean(value, max = 200) {
  return typeof value === "string" ? value.slice(0, max) : "";
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "GET" && url.pathname === "/health") {
      return json(200, { ok: true, service: "temp-root-coverage-report" });
    }
    if (request.method !== "POST" || url.pathname !== "/report") {
      return json(404, { ok: false, error: "not found" });
    }
    const text = await request.text();
    if (text.length > MAX_BYTES) return json(413, { ok: false, error: "too large" });

    let report;
    try {
      report = JSON.parse(text);
    } catch {
      return json(400, { ok: false, error: "invalid json" });
    }
    if (report.schema !== "temproot-device-report-v1" || !report.device) {
      return json(400, { ok: false, error: "invalid schema" });
    }
    const d = report.device;
    const device = {
      model: clean(d.model, 80),
      codename: clean(d.codename, 80),
      android: clean(d.android, 40),
      sdk: Number.isInteger(d.sdk) ? d.sdk : 0,
      security_patch: clean(d.security_patch, 20),
      kernel: clean(d.kernel, 160),
      abi: clean(d.abi, 40),
      page_size: clean(d.page_size, 20),
      selinux: clean(d.selinux, 40),
      fingerprint: clean(d.fingerprint, 240),
      match_status: ALLOWED_STATUS.has(d.match_status) ? d.match_status : "no-match",
      report_count: 1,
      last_seen: clean(d.last_seen, 30),
    };
    if (!device.model || !device.kernel || !device.fingerprint) {
      return json(400, { ok: false, error: "missing model/kernel/fingerprint" });
    }
    if (!env.GITHUB_TOKEN) {
      return json(500, { ok: false, error: "server not configured" });
    }

    const safeReport = {
      schema: "temproot-device-report-v1",
      generated_at: clean(report.generated_at, 30),
      privacy: "no IMEI, serial number, phone number, or account identifier",
      device,
      boot_import: clean(report.boot_import, 300),
      profile_import: clean(report.profile_import, 300),
    };
    const issue = {
      title: `[机型上报] ${device.model} · ${device.kernel}`,
      body:
        "由 TempRoot 自动上报。\n\n```json\n" +
        JSON.stringify(safeReport, null, 2) +
        "\n```\n",
      labels: ["device-report"],
    };
    const res = await fetch(`https://api.github.com/repos/${REPO}/issues`, {
      method: "POST",
      headers: {
        authorization: `Bearer ${env.GITHUB_TOKEN}`,
        accept: "application/vnd.github+json",
        "content-type": "application/json",
        "user-agent": "temp-root-coverage-worker",
      },
      body: JSON.stringify(issue),
    });
    if (!res.ok) {
      return json(502, { ok: false, error: `github ${res.status}` });
    }
    const created = await res.json();
    return json(201, { ok: true, issue: created.html_url, number: created.number });
  },
};
