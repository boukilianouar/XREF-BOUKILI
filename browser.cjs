const { chromium } = require("playwright"),
  assert = require("node:assert");
(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME || "/usr/bin/chromium",
  });
  try {
    let p = await browser.newPage({ viewport: { width: 1440, height: 980 } });
    let errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    await p.goto("http://127.0.0.1:8765");
    await p.waitForSelector("#panel", { timeout: 9000 });
    await p.screenshot({ path: "../VoltPlan.png", fullPage: true });
    await p.selectOption("#panel", "1");
    assert((await p.innerText("#view")).includes("Q04"));
    await p.click("nav [data-view=review]");
    await p.selectOption('[data-index="0"]', "Éclairage");
    await p.click("#download");
    assert(await p.isDisabled("#approved"));
    const d = p.waitForEvent("download");
    await p.click("#save");
    assert((await d).suggestedFilename() === "VoltPlan.xlsx");
    await p.click("nav [data-view=learn]");
    await p.fill("#guess", "2.64");
    await p.click("#quiz button");
    assert((await p.innerText("#answer")).includes("Exact"));
    await p.click("#edit");
    await p.fill("#csv", "faux");
    await p.click("#form .cta");
    await p.getByText(/Colonnes attendues/).waitFor();
    await p.setInputFiles("#file", "data/demo.csv");
    await p.waitForFunction(() =>
      document.querySelector("#csv").value.includes("Q01"),
    );
    await p.click("#form .cta");
    await p.waitForSelector("#panel");
    await p.setViewportSize({ width: 390, height: 844 });
    for (let v of ["overview", "learn", "review", "method"]) {
      await p.click("nav [data-view=" + v + "]");
      assert(await p.evaluate(() => document.body.scrollWidth <= 390), v);
    }
    assert.deepEqual(errors, []);
    console.log("Chromium OK");
  } finally {
    await browser.close();
  }
})();
