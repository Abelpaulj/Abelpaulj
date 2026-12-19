// stills.mjs <style-or-html> <outdir> t1 t2 ... : portrait PNG stills via the kit's own server/browser
import path from "node:path"; import { fileURLToPath } from "node:url";
const KIT = process.env.EXPLAINER_ROOT || path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../third_party/explainer-video");
const { startStaticServer, REPO_ROOT } = await import(KIT + "/core/render/server.mjs");
const { launchHeadlessBrowser, resolveTargetUrl } = await import(KIT + "/core/render/browser.mjs");
const [target, out, ...ts] = process.argv.slice(2);
const r = resolveTargetUrl(target, "", REPO_ROOT);
const srv = await startStaticServer({ rootDir: REPO_ROOT, extraMount: r.extraMount });
const b = await launchHeadlessBrowser();
const p = await (await b.newContext({ viewport: { width: 1080, height: 1920 } })).newPage();
p.on("pageerror", (e) => console.log("pageerror", e.message));
await p.goto(`${srv.baseUrl}${r.urlPath}?aspect=9:16&capture=1${r.extraQuery ? "&" + r.extraQuery : ""}`, { waitUntil: "networkidle" });
await p.waitForFunction(() => window.READY === true && typeof window.seekTo === "function", null, { timeout: 60000 });
for (const t of ts) { await p.evaluate((s) => window.seekTo(s), Number(t)); await p.screenshot({ path: `${out}/s${t}.png` }); }
await b.close(); srv.close?.(); process.exit(0);
