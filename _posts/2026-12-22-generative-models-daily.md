---
layout: research_editorial
title: "生成模型研究精选 · 2026-12-22"
date: 2026-12-22 08:25:00 +0800
categories: [每日论文精选]
tags: [强化学习, 图像编辑, DiT, VLM Judge]
description: "局部互补偏好、多人编辑串扰及分模态 ART 工程进展。"
highlights: [{"label":"GenEval Position","value":".65 → .78","detail":"RePair，Klein Base 9B，50 步候选。"},{"label":"跨实例泄漏","value":"29.6 → 5.8%","detail":"MIRAGE 盲评，越低越好。"},{"label":"感知画质","value":"7.113 → 6.670","detail":"MIRAGE 同论文自动评估有所下降。"}]
hero_chart: {"title":"MIRAGE · 目标执行率 / %","max":100,"bars":[{"label":"Base","value":60.4,"display":"60.4%"},{"label":"MIRAGE","value":92.1,"display":"92.1%"}],"note":"越高越好；作者抽样人评，50 步 Klein Base 9B。","source":"https://arxiv.org/html/2604.05180v2"}
figures_only: true
cover_figure: {"url":"https://arxiv.org/html/2612.24868v2/motivation.png","number":"Fig. 2","label":"RePair v2 · 互补局部偏好","author":"Junchao Yi et al.","paper":"https://arxiv.org/html/2612.24868v2","license":"CC BY 4.0"}
---

## RePair v2 · 互补局部偏好

<div class="paper-source-links"><a href="https://arxiv.org/html/2612.24868v2">论文原文 ↗</a><a href="https://github.com/Junc1i/RePair_page">项目 / 代码 ↗</a></div>

<figure class="paper-figure"><a href="https://arxiv.org/html/2612.24868v2/motivation.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.24868v2/motivation.png" alt="Fig. 2 不同区域的相反偏好" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 不同区域的相反偏好</strong><span>原图：Junchao Yi et al.，<a href="https://arxiv.org/html/2612.24868v2">论文</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · 未修改</span></figcaption></figure>

<figure class="paper-figure"><a href="https://arxiv.org/html/2612.24868v2/Figures/figure/overview.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.24868v2/Figures/figure/overview.png" alt="Fig. 4 区域 Flow-DPO 优化" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · 区域 Flow-DPO 优化</strong><span>原图：Junchao Yi et al.，<a href="https://arxiv.org/html/2612.24868v2">论文</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · 未修改</span></figcaption></figure>

| Klein Base 9B | Base | Vanilla DPO | RePair |
|---|---:|---:|---:|
| GenEval | .83 | .84 | .87 |
| Position | .65 | .66 | .78 |

<p class="paper-caveat">Klein Base 9B，50 步 T2I；未发布训练权重。</p>

## MIRAGE v2 · 多实例串扰

<div class="paper-source-links"><a href="https://arxiv.org/html/2604.05180v2">论文原文 ↗</a><a href="https://github.com/ZiqianLiu666/MIRAGE">项目 / 代码 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2604.05180v2/overview.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2604.05180v2/overview.png" alt="Fig. 3 · 区域并行去噪与融合（含第三方影像）" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 区域并行去噪与融合（含第三方影像）</strong><span>作者原图 · <a href="https://arxiv.org/html/2604.05180v2">论文</a> · 原站直链</span></figcaption></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2604.05180v2/mybench_qualitative.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2604.05180v2/mybench_qualitative.png" alt="Fig. 4 · 拥挤场景定性对照" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · 拥挤场景定性对照</strong><span>作者原图 · <a href="https://arxiv.org/html/2604.05180v2">论文</a> · 原站直链</span></figcaption></figure>

| 自动评估 | Base | MIRAGE |
|---|---:|---:|
| 感知画质 ↑ | 7.113 | 6.670 |
| 背景 PSNR ↑ | 19.682 | 26.807 |

<p class="paper-caveat">50 步 Klein Base 9B；人评分样本，非四步 ID。</p>

<figure class="research-figure"><figcaption><strong>原文数据重绘 · 人类评估（%）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>目标执行 · Base</span><i style="--bar:60.40%"></i><b>60.4</b></div>
<div class="research-bar"><span>目标执行 · MIRAGE</span><i style="--bar:92.10%"></i><b>92.1</b></div>
<div class="research-bar"><span>跨实例泄漏 · Base</span><i style="--bar:29.60%"></i><b>29.6</b></div>
<div class="research-bar"><span>跨实例泄漏 · MIRAGE</span><i style="--bar:5.80%"></i><b>5.8</b></div>
</div><p class="research-note">目标执行越高越好；泄漏越低越好。为作者抽样盲评，非四步或多参考身份绑定的证据。</p></figure>


## DiffusionART · 工程观察

<div class="paper-source-links"><a href="https://github.com/verl-project/verl-omni/pull/1106">论文原文 ↗</a></div>

| 公开记录 | 设置 |
|---|---|
| Commit | 622f89e |
| 训练样本 | 8 prompts × 8 samples |
| 目标 | 分模态 covariance + mask |

<p class="paper-caveat">20 步 / 8×H200 / 两次训练更新；尚未验证收敛。</p>

