---
layout: research_editorial
title: "图像生成技术周报 · 2026-12-18"
date: 2026-12-18 08:35:00 +0800
categories: [每日论文精选]
tags: [图像编辑, 少步蒸馏, DiT, 中文文字, 强化学习, VLM Judge]
description: "VAE 表征、区域 credit、专家 OPD 融合与双向少步蒸馏。"
highlights: [{"label":"文字生成 exact","value":"13.9% → 46.5%","detail":"NoLA-VAE；约 0.66B 生成器。"},{"label":"四步 FID","value":"27.61 → 25.39","detail":"MeanFlow 与 JBiFM 的 SD3-Medium 对照。"},{"label":"重建 PSNR","value":"15.08 → 20.10 dB","detail":"四步反演 + 四步重建，非端到端生图。"}]
hero_chart: {"title":"四步蒸馏 · COCO5K FID","max":32,"bars":[{"label":"MeanFlow","value":27.61,"display":"27.61"},{"label":"BiFM","value":26.34,"display":"26.34"},{"label":"JBiFM","value":25.39,"display":"25.39"}],"note":"越低越好；SD3-Medium LoRA，作者报告。","source":"https://arxiv.org/abs/2612.18933"}
---

本文为原期研究精选的公开归档，按原发布日期整理。数字为论文作者报告，未独立复现；不同任务、指标和算力预算不直接混比。


## 01 · NoLA-VAE：重建质量不等于生成表征质量

Meta / HKU · [论文](https://arxiv.org/abs/2612.27231)

潜空间结构影响 DiT 的生成学习。作者约 0.66B 生成器实验中，FLUX.2 VAE 和 NoLA 的 ImageNet PSNR 为 32.61 / 32.83 dB，LPIPS 均 .032；生成文字结果却发生明显变化：

<figure class="research-figure"><figcaption><strong>文字生成指标（%，越高越好）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>MARIO word · 原</span><i style="--bar:33.20%"></i><b>33.2</b></div>
<div class="research-bar"><span>MARIO word · NoLA</span><i style="--bar:65.80%"></i><b>65.8</b></div>
<div class="research-bar"><span>MARIO exact · 原</span><i style="--bar:13.90%"></i><b>13.9</b></div>
<div class="research-bar"><span>MARIO exact · NoLA</span><i style="--bar:46.50%"></i><b>46.5</b></div>
<div class="research-bar"><span>TextEdit · 原</span><i style="--bar:44.30%"></i><b>44.3</b></div>
<div class="research-bar"><span>TextEdit · NoLA</span><i style="--bar:58.30%"></i><b>58.3</b></div>
</div><p class="research-note">同一指标的两行可比较，跨任务数字不可合并为平均收益。</p></figure>

**启示：** 分别评估 VAE 重建、latent 表征和端到端生成；换 VAE 不是不训练 DiT 就获得同样增益的方案。代码权重尚未独立核验。

## 02 · Critique-to-Credit：从局部错误分配信用

[论文](https://arxiv.org/abs/2612.18134)

VLM critique 先定位错误，再施加空间 credit。实验使用 Klein Base 9B 与 12 步 rollout（3 步 SDE）：

| 方法 | ImgEdit | GEdit-EN | GEdit-CN |
|---|---:|---:|---:|
| Base | 3.98 | 7.719 | 7.775 |
| Flow-GRPO | 4.01 | 7.858 | 7.922 |
| C2C | 4.05 | 7.864 | 7.895 |

<div class="research-flow" aria-label="方法流程"><div><strong>生成候选</strong><small>固定条件</small></div><span aria-hidden="true">→</span><div><strong>Critique</strong><small>定位可见错误</small></div><span aria-hidden="true">→</span><div><strong>局部 credit</strong><small>与全局信号分开</small></div><span aria-hidden="true">→</span><div><strong>独立验证</strong><small>覆盖率和正确性</small></div></div>

局部评价不必然代表真实结构，且 GEdit-CN 相对 Flow-GRPO 略有退步。先检查局部标签是否能区分错误、遮挡与不可判定区域，再比较训练。

## 03 · Qwen-Image-2.1：专家强化与 OPD 融合

[技术报告](https://arxiv.org/abs/2612.18943) · [代码](https://github.com/QwenLM/Qwen-Image-2.1) · [模型](https://huggingface.co/Qwen/Qwen-Image-2.1)

<figure class="research-figure"><figcaption><strong>作者编辑配置延迟（秒，越低越好）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>Full attention</span><i style="--bar:98.17%"></i><b>107.99</b></div>
<div class="research-bar"><span>Hybrid 无缓存</span><i style="--bar:85.58%"></i><b>94.14</b></div>
<div class="research-bar"><span>Hybrid + KV cache</span><i style="--bar:51.02%"></i><b>56.12</b></div>
</div><p class="research-note">同报告配置；实际服务延迟需在目标模型和硬件测量。</p></figure>

RGB Base Image-Bench / GEdit 为 57.69 / 7.835，完整模型为 60.28 / 8.366。去掉 RGBA anchor 后相应指标 60.57 / 8.359，但透明图 GenEval .76，而完整模型 .89。专家能力之间存在取舍。

**启示：** 单独固定评估各专项能力，不能只看融合后的总平均。

## 04 · JBiFM：双向区间及高阶一致性

[论文](https://arxiv.org/abs/2612.18933) · [代码与权重入口](https://github.com/krishnasrikard/Higher-Order-Bidirectional-Consistency)

<figure class="research-figure"><figcaption><strong>SD3-Medium LoRA · COCO5K FID（越低越好）</strong></figcaption><svg viewBox="0 0 600 315" role="img" aria-label="SD3-Medium LoRA · COCO5K FID（越低越好）" xmlns="http://www.w3.org/2000/svg"><title>SD3-Medium LoRA · COCO5K FID（越低越好）</title><desc>MeanFlow: 62.34, 32.8, 27.61, 26.86; BiFM: 57.02, 33, 26.34, 27.01; JBiFM: 49.5, 28.32, 25.39, 26.68</desc><line x1="52" x2="570" y1="260" y2="260" stroke="currentColor" opacity=".15"/><text x="42" y="264" text-anchor="end" fill="currentColor" font-size="12">0</text><line x1="52" x2="570" y1="204" y2="204" stroke="currentColor" opacity=".15"/><text x="42" y="208" text-anchor="end" fill="currentColor" font-size="12">16</text><line x1="52" x2="570" y1="148" y2="148" stroke="currentColor" opacity=".15"/><text x="42" y="152" text-anchor="end" fill="currentColor" font-size="12">32</text><line x1="52" x2="570" y1="92" y2="92" stroke="currentColor" opacity=".15"/><text x="42" y="96" text-anchor="end" fill="currentColor" font-size="12">48</text><line x1="52" x2="570" y1="36" y2="36" stroke="currentColor" opacity=".15"/><text x="42" y="40" text-anchor="end" fill="currentColor" font-size="12">64</text><line x1="52" y1="260" x2="570" y2="260" stroke="currentColor" opacity=".5"/><text x="52" y="282" text-anchor="middle" fill="currentColor" font-size="13">1 NFE</text><text x="224.66666666666666" y="282" text-anchor="middle" fill="currentColor" font-size="13">2 NFE</text><text x="397.3333333333333" y="282" text-anchor="middle" fill="currentColor" font-size="13">4 NFE</text><text x="570" y="282" text-anchor="middle" fill="currentColor" font-size="13">8 NFE</text><polyline fill="none" stroke="#0071e3" stroke-width="3" points="52,41.81 224.66666666666666,145.20000000000002 397.3333333333333,163.365 570,165.99"/><circle cx="52" cy="41.81" r="4" fill="#0071e3" stroke="currentColor" stroke-width=".25"/><circle cx="224.66666666666666" cy="145.20000000000002" r="4" fill="#0071e3" stroke="currentColor" stroke-width=".25"/><circle cx="397.3333333333333" cy="163.365" r="4" fill="#0071e3" stroke="currentColor" stroke-width=".25"/><circle cx="570" cy="165.99" r="4" fill="#0071e3" stroke="currentColor" stroke-width=".25"/><polyline fill="none" stroke="#e07828" stroke-width="3" points="52,60.42999999999998 224.66666666666666,144.5 397.3333333333333,167.81 570,165.46499999999997"/><circle cx="52" cy="60.42999999999998" r="4" fill="#e07828" stroke="currentColor" stroke-width=".25"/><circle cx="224.66666666666666" cy="144.5" r="4" fill="#e07828" stroke="currentColor" stroke-width=".25"/><circle cx="397.3333333333333" cy="167.81" r="4" fill="#e07828" stroke="currentColor" stroke-width=".25"/><circle cx="570" cy="165.46499999999997" r="4" fill="#e07828" stroke="currentColor" stroke-width=".25"/><polyline fill="none" stroke="#14966c" stroke-width="3" points="52,86.75 224.66666666666666,160.88 397.3333333333333,171.135 570,166.62"/><circle cx="52" cy="86.75" r="4" fill="#14966c" stroke="currentColor" stroke-width=".25"/><circle cx="224.66666666666666" cy="160.88" r="4" fill="#14966c" stroke="currentColor" stroke-width=".25"/><circle cx="397.3333333333333" cy="171.135" r="4" fill="#14966c" stroke="currentColor" stroke-width=".25"/><circle cx="570" cy="166.62" r="4" fill="#14966c" stroke="currentColor" stroke-width=".25"/></svg><div class="research-legend"><span><i style="background:#0071e3"></i>MeanFlow</span><span><i style="background:#e07828"></i>BiFM</span><span><i style="background:#14966c"></i>JBiFM</span></div><p class="research-note">横轴为离散推理预算（按倍增排列），纵轴 FID 从零开始。</p></figure>

| 方法 | 1 NFE | 2 | 4 | 8 |
|---|---:|---:|---:|---:|
| MeanFlow | 62.34 | 32.80 | 27.61 | 26.86 |
| BiFM | 57.02 | 33.00 | 26.34 | 27.01 |
| JBiFM | 49.50 | 28.32 | 25.39 | 26.68 |

ImageNet 中四步反演再四步重建，PSNR MeanFlow 15.08 / BiFM 14.84 / JBiFM 20.10 dB。MeanFlow 类方法预测区间平均 velocity，不等价于四步 Euler 轨迹的精确端点反传。建议在等训练预算下复现再迁移。

**额外低成本对照：** [Velocity-Profile Rescheduling](https://arxiv.org/abs/2612.24199) 重新设计少步时间网格而不更新权重。先复现原调度器；固定 checkpoint、seed、分辨率，避免重复应用 shift，再扫少步网格。

