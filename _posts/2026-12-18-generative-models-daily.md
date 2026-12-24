---
layout: research_editorial
title: "图像生成技术周报 · 2026-12-18"
date: 2026-12-18 08:35:00 +0800
categories: [每日论文精选]
tags: [图像编辑, 少步蒸馏, DiT, 中文文字, 强化学习, VLM Judge]
description: "VAE 表征、区域 credit、专家 OPD 融合与双向少步蒸馏。"
highlights: [{"label":"文字生成 exact","value":"13.9% → 46.5%","detail":"NoLA-VAE；约 0.66B 生成器。"},{"label":"四步 FID","value":"27.61 → 25.39","detail":"MeanFlow 与 JBiFM 的 SD3-Medium 对照。"},{"label":"重建 PSNR","value":"15.08 → 20.10 dB","detail":"四步反演 + 四步重建，非端到端生图。"}]
hero_chart: {"title":"四步蒸馏 · COCO5K FID","max":32,"bars":[{"label":"MeanFlow","value":27.61,"display":"27.61"},{"label":"BiFM","value":26.34,"display":"26.34"},{"label":"JBiFM","value":25.39,"display":"25.39"}],"note":"越低越好；SD3-Medium LoRA，作者报告。","source":"https://arxiv.org/abs/2612.18933"}
figures_only: true
cover_figure: {"url":"https://arxiv.org/html/2612.18134v1/C2C-method.png","number":"Fig. 1","label":"Critique-to-Credit · 局部信用分配","author":"Jicai Pan et al.","paper":"https://arxiv.org/abs/2612.18134","license":"CC BY 4.0"}
---

## NoLA-VAE · 表征与文字生成

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.27231">论文原文 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.27231v1/webfig/f02.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.27231v1/webfig/f02.png" alt="Fig. 2 · Noisy latent / 冻结 encoder" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · Noisy latent / 冻结 encoder</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.27231">论文</a> · 原站直链</span></figcaption></figure>

| 指标 | FLUX.2 VAE | NoLA |
|---|---:|---:|
| 重建 PSNR | 32.61 | 32.83 |
| LPIPS | .032 | .032 |
| MARIO word (%) | 33.2 | 65.8 |
| MARIO exact (%) | 13.9 | 46.5 |
| TextEdit (%) | 44.3 | 58.3 |

<p class="paper-caveat">约 0.66B 生成器；非即插即用 VAE。</p>

<figure class="research-figure"><figcaption><strong>原文数据重绘 · 文字生成指标（%，越高越好）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>MARIO word · 原</span><i style="--bar:33.20%"></i><b>33.2</b></div>
<div class="research-bar"><span>MARIO word · NoLA</span><i style="--bar:65.80%"></i><b>65.8</b></div>
<div class="research-bar"><span>MARIO exact · 原</span><i style="--bar:13.90%"></i><b>13.9</b></div>
<div class="research-bar"><span>MARIO exact · NoLA</span><i style="--bar:46.50%"></i><b>46.5</b></div>
<div class="research-bar"><span>TextEdit · 原</span><i style="--bar:44.30%"></i><b>44.3</b></div>
<div class="research-bar"><span>TextEdit · NoLA</span><i style="--bar:58.30%"></i><b>58.3</b></div>
</div><p class="research-note">同一指标的两行可比较，跨任务数字不可合并为平均收益。</p></figure>


## Critique-to-Credit · 局部信用分配

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.18134">论文原文 ↗</a></div>

<figure class="paper-figure"><a href="https://arxiv.org/html/2612.18134v1/C2C-method.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.18134v1/C2C-method.png" alt="Fig. 1 采样、critique 定位与局部优化" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 1 · 采样、critique 定位与局部优化</strong><span>原图：Jicai Pan et al.，<a href="https://arxiv.org/abs/2612.18134">论文</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · 未修改</span></figcaption></figure>

| 方法 | ImgEdit | GEdit-EN | GEdit-CN |
|---|---:|---:|---:|
| Base | 3.98 | 7.719 | 7.775 |
| Flow-GRPO | 4.01 | 7.858 | 7.922 |
| C2C | 4.05 | 7.864 | 7.895 |

<p class="paper-caveat">Klein Base 9B，12 步 rollout / 3 步 SDE。</p>

## Qwen-Image-2.1 · 专家 RL/OPD

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.18943">论文原文 ↗</a><a href="https://github.com/QwenLM/Qwen-Image-2.1">项目 / 代码 ↗</a></div>

<figure class="paper-figure"><a href="https://arxiv.org/html/2612.18943v1/architecture_v3_1107.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.18943v1/architecture_v3_1107.png" alt="Fig. 4 架构与 Hybrid Causal Mask" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · 架构与 Hybrid Causal Mask</strong><span>原图：Shengming Yin et al. / Qwen-Image Team，<a href="https://arxiv.org/abs/2612.18943">论文</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · 未修改</span></figcaption></figure>

| 配置 | 延迟 (s) |
|---|---:|
| Full attention | 107.99 |
| Hybrid 无缓存 | 94.14 |
| Hybrid + KV | 56.12 |

<p class="paper-caveat">作者编辑配置，部署耗时需单独测量。</p>

## JBiFM · 双向少步一致性

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.18933">论文原文 ↗</a><a href="https://github.com/krishnasrikard/Higher-Order-Bidirectional-Consistency">项目 / 代码 ↗</a></div>

<figure class="paper-figure"><a href="https://arxiv.org/html/2612.18933v1/figures/method/method_diagram.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.18933v1/figures/method/method_diagram.png" alt="Fig. 3 双向区间速度与高阶一致性" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 双向区间速度与高阶一致性</strong><span>原图：Krishna Srikar Durbha, Shashank Gupta, Alan C. Bovik，<a href="https://arxiv.org/abs/2612.18933">论文</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · 未修改</span></figcaption></figure>

<figure class="paper-figure"><a href="https://arxiv.org/html/2612.18933v1/figures/imagenet/reconstruction.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.18933v1/figures/imagenet/reconstruction.png" alt="Fig. 4b ImageNet 反演重建：规模与步数" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4b · ImageNet 反演重建：规模与步数</strong><span>原图：Krishna Srikar Durbha, Shashank Gupta, Alan C. Bovik，<a href="https://arxiv.org/abs/2612.18933">论文</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · 未修改</span></figcaption></figure>

| 方法 | 1 NFE | 2 | 4 | 8 |
|---|---:|---:|---:|---:|
| MeanFlow | 62.34 | 32.80 | 27.61 | 26.86 |
| BiFM | 57.02 | 33.00 | 26.34 | 27.01 |
| JBiFM | 49.50 | 28.32 | 25.39 | 26.68 |

<p class="paper-caveat">SD3-Medium LoRA；非四步 Euler 全路径反传。</p>

## Velocity-Profile Rescheduling

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.24199">论文原文 ↗</a></div>

<div class="paper-figure-link"><a href="https://arxiv.org/html/2612.24199v1#S3" target="_blank" rel="noopener"><span>原论文图 · Table 1–2</span><strong>4 NFE 网格及评测 ↗</strong></a></div>

<p class="paper-caveat">同 checkpoint、同 seed 比较原网格与新网格。</p>

