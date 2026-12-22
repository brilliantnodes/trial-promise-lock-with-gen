// Drives the page like a visitor. usage: node e2e_page.cjs <url> <folder for screenshots> (needs puppeteer-core and Chrome)
const puppeteer = require(process.env.PUPPETEER || "puppeteer-core");
(async () => {
  const [url, dir] = process.argv.slice(2);
  const b = await puppeteer.launch({ executablePath: "/usr/bin/google-chrome", args: ["--no-sandbox", ...(process.env.https_proxy ? [`--proxy-server=${process.env.https_proxy}`, "--proxy-bypass-list=localhost;127.0.0.1"] : [])] });
  const p = await b.newPage(); await p.setViewport({ width: 1200, height: 900 });
  p.on("console", (m) => { if (m.type() === "error") console.log("console error:", m.text().slice(0, 200)); });
  p.on("pageerror", (e) => console.log("page error:", String(e).slice(0, 300)));
  const text = (s) => p.$eval(s, (e) => e.innerText);
  const run = async (button) => {
    await p.click(button);
    await p.waitForFunction(() => { const n = document.querySelector("#life-note").textContent; return !document.querySelector("#form-error").hidden || /refused|did not|Nothing|not confirm|Not finished/.test(n) || (n === "Recorded." && document.querySelector("#result").textContent); }, { timeout: 180000 });
    console.log(`\n[${button}] ${await text("#life-note")} ${await text("#life-votes")} ${await text("#form-error")}\n${(await text("#result")).slice(0, 700)}`);
  };
  // A visitor who looks up a trial while the page is still loading must keep that list.
  await p.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
  await p.type("#lookup", "NCT02879578"); await p.click("#btn-lookup"); await new Promise((r) => setTimeout(r, 15000));
  const early = await text("#record-list");
  console.log("early look-up kept:", early.includes("NCT02879578") && !/NCT(?!02879578)\d{8}/.test(early));
  await p.goto(url, { waitUntil: "networkidle2", timeout: 60000 });
  await p.waitForFunction(() => /Comparison|not read/.test(document.querySelector("#rehearsal").textContent), { timeout: 60000 });
  console.log((await text("#rehearsal")).slice(0, 1500));
  await run("#btn-clock");
  await p.type("#r-trial", "NCT04280705"); await run("#btn-clock");
  await p.click("#btn-acct"); await p.waitForFunction(() => /ready/.test(document.querySelector("#btn-acct").textContent) || !document.querySelector("#acct-error").hidden, { timeout: 60000 });
  console.log(await text("#addr"), await text("#acct-error"));
  await run("#btn-clock");
  await p.click("#freeze-examples button"); await run("#btn-freeze"); await run("#btn-compare");
  await p.type("#lookup", "NCT07762443"); await p.click("#btn-lookup");
  await p.waitForFunction(() => /Copy \d/.test(document.querySelector("#record-list").textContent), { timeout: 60000 });
  await p.screenshot({ path: `${dir}/wide.png`, fullPage: true });
  await p.setViewport({ width: 390, height: 844 }); await new Promise((r) => setTimeout(r, 500));
  console.log("sideways overflow on a phone:", await p.evaluate(() => document.documentElement.scrollWidth - innerWidth));
  await p.screenshot({ path: `${dir}/phone.png`, fullPage: true });
  await b.close();
})().catch((e) => { console.log("E2E error", e.message); process.exit(1); });
