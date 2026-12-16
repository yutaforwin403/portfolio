const $ = (id) => document.getElementById(id);

// Build list items with textContent (never innerHTML) so page content can't inject HTML into the popup.
function showIssues(items) {
  const list = $("issues");
  list.replaceChildren(...items.map(({ level, msg }) => {
    const li = document.createElement("li");
    li.className = level;
    const dot = document.createElement("span");
    dot.className = "dot";
    li.append(dot, document.createTextNode(msg));
    return li;
  }));
}

function render(r) {
  $("score").textContent = r.score;
  const color = r.score >= 85 ? "var(--ok)" : r.score >= 60 ? "var(--warn)" : "var(--bad)";
  $("ring").style.background = `conic-gradient(${color} ${r.score * 3.6}deg, var(--card2) 0)`;
  $("status").textContent = r.issues.length ? `${r.issues.length} issue${r.issues.length > 1 ? "s" : ""}` : "All good";
  $("status").className = "pill " + (r.issues.some((i) => i.level === "error") ? "bad" : r.issues.length ? "warn" : "");
  $("title").textContent = r.title || "(no title)";
  $("url").textContent = r.url;
  $("s-words").textContent = r.stats.words.toLocaleString();
  $("s-read").textContent = r.stats.readingMinutes;
  $("s-links").textContent = r.stats.links;
  $("s-images").textContent = r.stats.images;
  showIssues(r.issues.length ? r.issues : [{ level: "ok", msg: "No issues found 🎉" }]);
  $("copy").onclick = async () => {
    const lines = [`Page Inspector report – ${r.url}`, `Score: ${r.score}/100`, "",
      ...r.issues.map((i) => `[${i.level.toUpperCase()}] ${i.msg}`)];
    await navigator.clipboard.writeText(lines.join("\n"));
    $("copy").textContent = "Copied ✓";
  };
}

async function run() {
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const [{ result }] = await chrome.scripting.executeScript({
      target: { tabId: tab.id }, files: ["analyze.js"],
    }).then(() => chrome.scripting.executeScript({ target: { tabId: tab.id }, func: () => analyzePage() }));
    render(result);
  } catch (err) {
    $("status").textContent = "Can't inspect";
    $("status").className = "pill bad";
    showIssues([{ level: "error", msg: "This page can't be inspected (browser pages and the Web Store are protected)." }]);
  }
}
run();
