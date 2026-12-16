// Runs INSIDE the inspected page (injected with chrome.scripting) and returns a plain report object.
// Kept free of any extension APIs so it can also be tested on normal pages.
function analyzePage() {
  const text = (el) => (el?.textContent || "").trim();
  const title = document.title.trim();
  const metaDesc = document.querySelector('meta[name="description"]')?.content?.trim() || "";
  const h1s = [...document.querySelectorAll("h1")].map(text);
  const headings = [...document.querySelectorAll("h1,h2,h3,h4,h5,h6")].map((h) => Number(h.tagName[1]));
  const skipped = headings.some((lvl, i) => i > 0 && lvl - headings[i - 1] > 1);
  const images = [...document.images];
  const noAlt = images.filter((img) => !img.hasAttribute("alt"));
  const broken = images.filter((img) => img.complete && img.naturalWidth === 0);
  const links = [...document.querySelectorAll("a")];
  const emptyLinks = links.filter((a) => !text(a) && !a.getAttribute("aria-label") && !a.querySelector("img[alt]"));
  const badHref = links.filter((a) => { const h = a.getAttribute("href"); return !h || h === "#" || h.startsWith("javascript:"); });
  const external = links.filter((a) => a.hostname && a.hostname !== location.hostname);
  const inputs = [...document.querySelectorAll("input:not([type=hidden]):not([type=submit]),select,textarea")];
  const unlabeled = inputs.filter((el) => !(el.id && document.querySelector(`label[for="${el.id}"]`)) &&
    !el.closest("label") && !el.getAttribute("aria-label"));
  const words = (document.body?.innerText || "").split(/\s+/).filter(Boolean).length;

  const issues = [];
  const add = (level, msg) => issues.push({ level, msg });
  if (!title) add("error", "Page has no <title>");
  else if (title.length > 60) add("warn", `Title is long (${title.length} chars, aim for ≤ 60)`);
  if (!metaDesc) add("warn", "Missing meta description");
  if (h1s.length === 0) add("error", "No <h1> heading");
  if (h1s.length > 1) add("warn", `${h1s.length} <h1> headings (use one)`);
  if (skipped) add("warn", "Heading levels are skipped (e.g. h2 → h4)");
  if (noAlt.length) add("error", `${noAlt.length} image(s) without alt text`);
  if (broken.length) add("error", `${broken.length} broken image(s)`);
  if (emptyLinks.length) add("error", `${emptyLinks.length} link(s) with no text`);
  if (badHref.length) add("warn", `${badHref.length} link(s) with empty or "#" href`);
  if (unlabeled.length) add("warn", `${unlabeled.length} form field(s) without a label`);
  if (!document.documentElement.lang) add("warn", "Missing lang attribute on <html>");
  if (!document.querySelector('meta[name="viewport"]')) add("warn", "No viewport meta tag (bad on mobile)");

  const score = Math.max(0, 100 - issues.reduce((s, i) => s + (i.level === "error" ? 15 : 5), 0));
  return {
    url: location.href, title, metaDesc, h1: h1s[0] || "", score, issues,
    stats: { images: images.length, links: links.length, external: external.length, words,
             readingMinutes: Math.max(1, Math.round(words / 220)) },
  };
}
if (typeof module !== "undefined") module.exports = { analyzePage };
