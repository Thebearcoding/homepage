(() => {
  const toggle = document.querySelector(".language");
  const theme = document.querySelector(".theme");
  const panorama = document.querySelector(".panorama");
  const night = window.matchMedia("(prefers-color-scheme: dark)");
  const filters = document.querySelector(".filters");
  const choices = [...filters.querySelectorAll("button")];
  const rows = [...document.querySelectorAll("[data-state]")];
  const strings = [...document.querySelectorAll("[data-en]")];
  const count = document.querySelector("#count");

  // Preferences are optional. The site also works in storage-restricted tabs.
  function read(key) {
    try { return localStorage.getItem("athebear.homepage." + key); } catch { return null; }
  }
  function save(key, value) {
    try { localStorage.setItem("athebear.homepage." + key, value); } catch { /* Keep this tab's setting. */ }
  }
  let english = read("language") === "en";
  let scene = read("scene");
  for (const node of strings) node.dataset.zh = node.textContent;

  function setScene() {
    const dark = scene ? scene === "night" : night.matches;
    document.documentElement.dataset.scene = dark ? "night" : "day";
    panorama.querySelector("source").media = dark ? "all" : "not all";
    const label = english
      ? (dark ? "Switch to daytime" : "Switch to night")
      : (dark ? "切换到白天" : "切换到夜景");
    theme.setAttribute("aria-label", label);
    theme.title = label;
    document.querySelector('meta[name="theme-color"]').content = dark ? "#0f1b2e" : "#ffffff";
  }

  function setLanguage() {
    document.documentElement.lang = english ? "en" : "zh-CN";
    for (const node of strings) node.textContent = english ? node.dataset.en : node.dataset.zh;
    toggle.textContent = english ? "中文" : "EN";
    toggle.lang = english ? "zh-CN" : "en";
    toggle.setAttribute("aria-label", english ? "切换到中文" : "Switch to English");
    filters.setAttribute("aria-label", english ? "Filter by PR status" : "按合并状态筛选");
    panorama.querySelector("img").alt = english
      ? "A blue bear flies over Beijing as a train crosses the river."
      : "蓝熊驾着小飞机飞过北京，列车正穿过河面上的桥。";
    document.querySelector(".terminal img:last-child").alt = english
      ? "Agent terminal animation. Open the coding agent roadmap."
      : "Agent 终端动画，打开编程智能体学习路线";
    document.querySelector(".flight img").alt = english
      ? "The blue bear flies past a planet and catches three stars."
      : "蓝熊驾驶飞船飞过行星，接住三颗星星。";
    count.textContent = "";
    setScene();
  }

  function filterRows(filter, announce = true) {
    for (const button of choices) button.setAttribute("aria-pressed", String(button.dataset.filter === filter));
    for (const row of rows) {
      row.hidden = filter !== "all" && row.dataset.state !== filter;
      row.classList.remove("wide");
    }
    const visible = rows.filter(row => !row.hidden);
    const n = visible.length;
    if (n % 2) visible[n - 1].classList.add("wide");
    if (announce) count.textContent = english ? n + (n === 1 ? " repository" : " repositories") : "显示 " + n + " 个仓库";
  }

  toggle.addEventListener("click", () => {
    english = !english;
    setLanguage();
    save("language", english ? "en" : "zh");
  });
  theme.addEventListener("click", () => {
    scene = document.documentElement.dataset.scene === "night" ? "day" : "night";
    setScene();
    save("scene", scene);
  });
  night.addEventListener?.("change", () => { if (!scene) setScene(); });
  for (const choice of choices) choice.addEventListener("click", () => filterRows(choice.dataset.filter));
  setLanguage();
  filterRows("all", false);
  theme.hidden = toggle.hidden = filters.hidden = false;
})();
