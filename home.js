(() => {
  const toggle = document.querySelector(".language");
  const filters = document.querySelector(".filters");
  const choices = [...filters.querySelectorAll("button")];
  const rows = [...document.querySelectorAll("[data-state]")];
  const strings = [...document.querySelectorAll("[data-en]")];
  const count = document.querySelector("#count");
  const key = "athebear.homepage.language";
  let english = false;
  for (const node of strings) node.dataset.zh = node.textContent;

  function setLanguage(lang) {
    english = lang === "en";
    document.documentElement.lang = english ? "en" : "zh-CN";
    for (const node of strings) node.textContent = english ? node.dataset.en : node.dataset.zh;
    toggle.textContent = english ? "中文" : "EN";
    toggle.lang = english ? "zh-CN" : "en";
    toggle.setAttribute("aria-label", english ? "切换到中文" : "Switch to English");
    filters.setAttribute("aria-label", english ? "Filter by PR status" : "按合并状态筛选");
    count.textContent = "";
  }

  try {
    if (localStorage.getItem(key) === "en") setLanguage("en");
  } catch { /* The site also works when storage is disabled. */ }
  toggle.addEventListener("click", () => {
    const next = english ? "zh" : "en";
    setLanguage(next);
    try { localStorage.setItem(key, next); } catch { /* Keep this tab's setting. */ }
  });
  for (const choice of choices) {
    choice.addEventListener("click", () => {
      const filter = choice.dataset.filter;
      for (const button of choices) button.setAttribute("aria-pressed", String(button === choice));
      for (const row of rows) row.hidden = filter !== "all" && row.dataset.state !== filter;
      const n = rows.filter(row => !row.hidden).length;
      count.textContent = english ? n + (n === 1 ? " repository" : " repositories") : "显示 " + n + " 个仓库";
    });
  }
  toggle.hidden = false;
  filters.hidden = false;
})();
