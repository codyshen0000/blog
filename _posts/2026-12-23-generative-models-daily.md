---
layout: research_editorial
title: "生成模型研究精选 · 2026-12-23"
date: 2026-12-23 08:53:00 +0800
categories: [每日论文精选]
tags: [少步蒸馏, DiT, 强化学习, 图像编辑]
description: "条件感知蒸馏、少步多样性与 ART 轨迹重放一致性。"
highlights: [{"label":"四步 HPS","value":".3006 → .3200","detail":"ASCSD：CA+DM vs CA+Traj。"},{"label":"多样性 LPIPS","value":".641 → .711","detail":"Imprint vs DMD，同 prompt 不同样本。"},{"label":"Imprint 训练成本","value":"95.9 GPUh","detail":"与其他方法训练预算并不相同。"}]
hero_chart: {"title":"Imprint · 多样性 LPIPS","max":1,"bars":[{"label":"DMD","value":0.641,"display":".641"},{"label":"DMD2","value":0.665,"display":".665"},{"label":"π-Flow","value":0.655,"display":".655"},{"label":"Imprint","value":0.711,"display":".711"}],"note":"同 prompt 的不同生成样本，越高越多样，不代表重建更精确。","source":"https://arxiv.org/abs/2612.35006"}
figures_only: true
cover_figure: {"url":"https://arxiv.org/html/2612.35009v1/main_diagram.png","number":"Fig. 1","label":"ASCSD · 条件感知蒸馏","author":"Liangyu Yuan, Dongyang Liu, Zheng Xiong","paper":"https://arxiv.org/html/2612.35009","license":"CC BY 4.0"}
---

## ASCSD · 条件感知蒸馏

<div class="paper-source-links"><a href="https://arxiv.org/html/2612.35009">论文原文 ↗</a><a href="https://github.com/851695e35/ASCSD">项目 / 代码 ↗</a></div>

<figure class="paper-figure"><a href="https://arxiv.org/html/2612.35009v1/main_diagram.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.35009v1/main_diagram.png" alt="Fig. 1 条件细粒度与速度/轨迹 anchor" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 1 · 条件细粒度与速度/轨迹 anchor</strong><span>原图：Liangyu Yuan, Dongyang Liu, Zheng Xiong，<a href="https://arxiv.org/html/2612.35009">论文</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · 未修改</span></figcaption></figure>

<figure class="paper-figure"><a href="https://arxiv.org/html/2612.35009v1/qualitative_main.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.35009v1/qualitative_main.png" alt="Fig. 6 4B 定性对比" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 6 · 4B 定性对比</strong><span>原图：Liangyu Yuan, Dongyang Liu, Zheng Xiong，<a href="https://arxiv.org/html/2612.35009">论文</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · 未修改</span></figcaption></figure>

| 变体 | HPS ↑ | Pick ↑ | FID-T ↓ |
|---|---:|---:|---:|
| CA + DM | .3006 | 22.11 | 23.37 |
| CA + Traj | .3200 | 22.89 | 21.12 |
| CA + Vel | .3185 | 22.79 | 24.49 |
| CA + DM + Vel | .2944 | 22.39 | 13.15 |

<p class="paper-caveat">四步 Klein Base 9B；FID-T 是 teacher 距离。</p>

## Imprint Learning · 少步多样性

<div class="paper-source-links"><a href="https://arxiv.org/html/2612.35006">论文原文 ↗</a><a href="https://github.com/rayryz/imprint-learning">项目 / 代码 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.35006v1/method_overview.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.35006v1/method_overview.png" alt="Fig. 3 · 吸引、排斥及选择器" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 吸引、排斥及选择器</strong><span>作者原图 · <a href="https://arxiv.org/html/2612.35006">论文</a> · 原站直链</span></figcaption></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.35006v1/qualitative_comparison.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.35006v1/qualitative_comparison.png" alt="Fig. 5 · 同种子多样性" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 5 · 同种子多样性</strong><span>作者原图 · <a href="https://arxiv.org/html/2612.35006">论文</a> · 原站直链</span></figcaption></figure>

| 方法 | Diversity LPIPS ↑ | GenEval ↑ | GPU-hours |
|---|---:|---:|---:|
| DMD | .641 | .679 | 80.5 |
| DMD2 | .665 | .693 | 149 |
| π-Flow | .655 | .701 | 68.9 |
| Imprint | .711 | .685 | 95.9 |

<p class="paper-caveat">四步 SD3.5-M；LPIPS 指同 prompt 样本多样性。</p>

<figure class="research-figure"><figcaption><strong>原文数据重绘 · 同 prompt 多样性 LPIPS（越高越多样）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>DMD</span><i style="--bar:64.10%"></i><b>0.641</b></div>
<div class="research-bar"><span>DMD2</span><i style="--bar:66.50%"></i><b>0.665</b></div>
<div class="research-bar"><span>π-Flow</span><i style="--bar:65.50%"></i><b>0.655</b></div>
<div class="research-bar"><span>Imprint</span><i style="--bar:71.10%"></i><b>0.711</b></div>
</div><p class="research-note">此处 LPIPS 是不同生成样本之间的多样性，不是重建误差；不同方法训练预算不相等。</p></figure>


## ART Replay · CFG 一致性

<div class="paper-source-links"><a href="https://github.com/verl-project/verl-omni/pull/1106/files/49f9d9e3d1d263b702bb5fde69917d7df590612e">论文原文 ↗</a></div>

<p class="paper-caveat">仅 LTX-2.3 修复；相邻缓存状态不能精确反演原始 velocity。</p>

