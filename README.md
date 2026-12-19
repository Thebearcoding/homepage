# 熊昕然 · Xinran Xiong

[个人作品集](https://athebear.com/homepage/) · [GitHub](https://github.com/Thebearcoding) · [研究笔记](https://athebear.com/notes/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/flight-night.svg">
  <img src="assets/flight-day.svg" width="100%" alt="蓝熊驾着小飞机飞过北京，列车从桥上驶过。">
</picture>

这里记录我在多模态推理、编程智能体和 RAG 上的工作。可以拖动分隔线[对比昇腾 A3 的 4K 出图](https://wu-jintao.github.io/MiniMax-H3-Ascend-Optimization/zh/)，也可以看看 [EvidenceWeave](https://github.com/Thebearcoding/amc-evidence-memory) 怎样找回一段回答引用的原图和原文。开源贡献区保留了 AI 视频编辑器 openfilm，每项贡献都有对应的 PR。

## 本地预览

直接用浏览器打开 `index.html`，或在仓库根目录运行 `python3 -m http.server 8000 --bind 127.0.0.1`，访问[本地预览](http://127.0.0.1:8000/)。图片和字体随站点提供，无需安装依赖。

## 更新内容

- `index.html` 存放中文正文、`data-en` 英文译文、PR 链接和项目数据。星数属于上游仓库，贡献区下方标有核对日期。
- `style.css` 负责排版与移动端适配。`home.js` 负责中英文、昼夜切换与 PR 状态筛选。首次访问时，场景跟随系统的深浅色偏好。关闭 JavaScript 仍能浏览中文内容。
- 用 Python 3.9 或更新版本在仓库根目录运行 `python3 draw_scenes.py`，可重新生成两幅北京全景、项目封面、贡献图标、打字机和夜航动画。开启系统的「减少动态效果」时，动画显示为静态画面。
- 终端动画、头像与蓝熊标识沿用个人网站和 GitHub 主页的素材。DM Serif Display 字体的许可见 [OFL.txt](assets/OFL.txt)。

GitHub Pages 从本仓库 `main` 分支的根目录发布。博客在 [Thebearcoding.github.io](https://github.com/Thebearcoding/Thebearcoding.github.io) 独立维护。
