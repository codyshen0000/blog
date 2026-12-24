---
layout: research_editorial
title: "图像生成技术周报 · 2026-12-11"
date: 2026-12-11 08:00:00 +0800
categories: [每日论文精选]
tags: [图像编辑, 少步蒸馏, DiT, 中文文字, 强化学习]
description: "局部 latent 编辑、中文字监督、真实分布蒸馏和轻量化模型的证据对照。"
highlights: [{"label":"局部编辑 · DiT 延迟","value":"2.244 → 0.792 s","detail":"Revelio；计时不包括整条链路。"},{"label":"中文覆盖率","value":"98.5 → 99.1%","detail":"TextFulfill；生成文字需独立核对。"},{"label":"八步 FID","value":"27.65 → 24.19","detail":"DaRo：Z-Image-Turbo 同报告对照。"}]
hero_chart: {"title":"Revelio · DiT 延迟 / 秒","max":2.5,"bars":[{"label":"Klein 9B","value":2.244,"display":"2.244 s"},{"label":"Revelio","value":0.792,"display":"0.792 s"}],"note":"越低越好；相同任务，作者测得的 DiT 路径。","source":"https://arxiv.org/abs/2612.11698"}
figures_only: true
cover_figure: {"url":"https://arxiv.org/html/2612.11698v1/method.png","number":"Fig. 3","label":"Revelio · 局部 Latent 编辑","author":"Chih-Hao Lin et al.","paper":"https://arxiv.org/abs/2612.11698","license":"CC BY 4.0"}
---

## Revelio · 局部 Latent 编辑

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.11698">论文原文 ↗</a><a href="https://github.com/chih-hao-lin/revelio">项目 / 代码 ↗</a></div>

<figure class="paper-figure"><a href="https://arxiv.org/html/2612.11698v1/method.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.11698v1/method.png" alt="Fig. 3 预测编辑区域 → 稀疏更新 → 保护区复制" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 预测编辑区域 → 稀疏更新 → 保护区复制</strong><span>原图：Chih-Hao Lin et al.，<a href="https://arxiv.org/abs/2612.11698">论文</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · 未修改</span></figcaption></figure>

| 指标 | Klein 9B | Revelio |
|---|---:|---:|
| GPT-4o 质量评分 | 4.585 | 4.578 |
| 保护区域 PSNR (dB) | 30.06 | 31.15 |

<p class="paper-caveat">DiT 时延（非端到端）；保护区不等于 RGB 像素锁定。</p>

## TextFulfill · 整图文字奖励

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.05535">论文原文 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.05535v1/progressive_text_reward.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.05535v1/progressive_text_reward.png" alt="Fig. 2 · OCR、唯一匹配、整图 reward" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · OCR、唯一匹配、整图 reward</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.05535">论文</a> · 原站直链</span></figcaption></figure>

| 指标 | 对照 | TextFulfill |
|---|---:|---:|
| LongText 中文覆盖率 | 98.5% | 99.1% |
| TIIF Long 1-GNED | .790 | .845 |
| TextAtlas CER ↓ | .202 | .185 |

<p class="paper-caveat">SenseNova-U1.5 DGPO；不是 Klein 字形测试。</p>

## DaRo · Student 路径的分布监督

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.05783">论文原文 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.05783v1/fig_rw.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.05783v1/fig_rw.png" alt="Fig. 2 · DMD / OPD / DaRo 监督对照" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · DMD / OPD / DaRo 监督对照</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.05783">论文</a> · 原站直链</span></figcaption></figure>

| 方法 | FID ↓ | HPSv3 ↑ |
|---|---:|---:|
| Turbo | 27.65 | 11.33 |
| OPSD | 24.79 | 10.53 |
| Turbo–DaRo | 24.19 | 12.27 |

<p class="paper-caveat">八步 Z-Image-Turbo，非 Qwen/四步结果。</p>

<figure class="research-figure"><figcaption><strong>原文数据重绘 · 八步生成 FID（越低越好）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>Turbo</span><i style="--bar:92.17%"></i><b>27.65</b></div>
<div class="research-bar"><span>OPSD</span><i style="--bar:82.63%"></i><b>24.79</b></div>
<div class="research-bar"><span>Turbo–DaRo</span><i style="--bar:80.63%"></i><b>24.19</b></div>
</div><p class="research-note">作者报告的 FID；HPSv3 是不同量纲，另列于下。</p></figure>


## DreamLite2 · OPD + DMD2

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.12225">论文原文 ↗</a><a href="https://echrao.github.io/DreamLite2/">项目 / 代码 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.12225v1/arch.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.12225v1/arch.png" alt="Fig. 2 · Source-aware RoPE 与下采样分支" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · Source-aware RoPE 与下采样分支</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.12225">论文</a> · 原站直链</span></figcaption></figure>

| 方案 | GenEval | DPG | GEdit | ImgEdit |
|---|---:|---:|---:|---:|
| 20-step Base | .75 | 85.1 | 7.40 | 4.05 |
| Direct DMD2 | .71 | 84.9 | 6.93 | 3.71 |
| OPD | .69 | 83.7 | 7.45 | 4.06 |
| OPD + DMD2 | .72 | 86.4 | 7.26 | 3.83 |

<p class="paper-caveat">0.39B；不同任务存在取舍。</p>

## WaDi · 权重方向蒸馏

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.12549">论文原文 ↗</a><a href="https://github.com/gudaochangsheng/WaDi">项目 / 代码 ↗</a></div>

<figure class="paper-figure"><a href="https://arxiv.org/html/2612.12549v1/DKD-cropped1.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.12549v1/DKD-cropped1.png" alt="Fig. 5 LoRaD 及方向蒸馏" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 5 · LoRaD 及方向蒸馏</strong><span>原图：Lei Wang et al.，<a href="https://arxiv.org/abs/2612.12549">论文</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · 未修改</span></figcaption></figure>

| 方法 | 参数 (M) | FID ↓ |
|---|---:|---:|
| LoRA | 120.9 | 25.27 |
| LoRaD | 83.8 | 20.86 |
| Full FT | 860 | 23.30 |

<p class="paper-caveat">SD1.5 / COCO2017，VSD loss。</p>

## TIPS · 同身份多视角数据

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.12379">论文原文 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.12379v1/Fig1_new.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.12379v1/Fig1_new.png" alt="Fig. 1 · 数据生成与身份提示" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 1 · 数据生成与身份提示</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.12379">论文</a> · 原站直链</span></figcaption></figure>

| 评测 | SPG | +IDPG |
|---|---:|---:|
| ID Sim ↑ | .886 | .919 |
| R@1 ↑ | 54.29 | 55.73 |
| FID ↓ | 66.82 | 68.07 |

<p class="paper-caveat">CUHK 文搜人，不是生图身份一致性。</p>

## Ideogram 4.6 Dev · 权重发布

<div class="paper-source-links"><a href="https://ideogram.ai/models/4.6-dev/">论文原文 ↗</a><a href="https://huggingface.co/ideogram-ai/Ideogram-4.6-dev">项目 / 代码 ↗</a></div>

| 版本 | 官方权重大小 |
|---|---:|
| BF16 | 38 GB |
| FP8 | 21 GB |
| NF4 | 14 GB |

<p class="paper-caveat">权重大小非显存实测。</p>

