---
layout: research_editorial
title: "图像生成技术周报 · 2026-12-11"
date: 2026-12-11 08:00:00 +0800
categories: [每日论文精选]
tags: [图像编辑, 少步蒸馏, DiT, 中文文字, 强化学习]
description: "局部 latent 编辑、中文字监督、真实分布蒸馏和轻量化模型的证据对照。"
highlights: [{"label":"局部编辑 · DiT 延迟","value":"2.244 → 0.792 s","detail":"Revelio；计时不包括整条链路。"},{"label":"中文覆盖率","value":"98.5 → 99.1%","detail":"TextFulfill；生成文字需独立核对。"},{"label":"八步 FID","value":"27.65 → 24.19","detail":"DaRo：Z-Image-Turbo 同报告对照。"}]
hero_chart: {"title":"Revelio · DiT 延迟 / 秒","max":2.5,"bars":[{"label":"Klein 9B","value":2.244,"display":"2.244 s"},{"label":"Revelio","value":0.792,"display":"0.792 s"}],"note":"越低越好；相同任务，作者测得的 DiT 路径。","source":"https://arxiv.org/abs/2612.11698"}
---

本文为原期研究精选的公开归档，按原发布日期整理。数字为论文作者报告，未独立复现；不同任务、指标和算力预算不直接混比。


## 01 · Revelio：编辑区域计算与保护区域质量

[论文](https://arxiv.org/abs/2612.11698) · [代码](https://github.com/chih-hao-lin/revelio) · [模型入口](https://huggingface.co/collections/chih-hao-lin/revelio)

利用编辑区域的 latent token 稀疏计算，避免在确定不编辑的区域反复消耗 DiT 计算。其主要价值在于局部编辑的效率与非编辑区域保留，而非对所有图像输出都承诺相同加速。

<figure class="research-figure"><figcaption><strong>DiT 延迟：Klein 9B vs Revelio（秒，越低越好）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>Klein 9B</span><i style="--bar:100.00%"></i><b>2.244</b></div>
<div class="research-bar"><span>Revelio</span><i style="--bar:35.29%"></i><b>0.792</b></div>
</div><p class="research-note">作者同任务对照；DiT 路径 2.83 倍加速，非端到端。</p></figure>

| 指标 | Klein 9B | Revelio |
|---|---:|---:|
| GPT-4o 质量评分 | 4.585 | 4.578 |
| 保护区域 PSNR (dB) | 30.06 | 31.15 |

**启示：** 先固定同一 mask、seed 和编辑条件，独立评估目标区域成功率、非编辑区域变化和耗时。Latent 的保护不等于所有 RGB 像素严格不变。

## 02 · TextFulfill：整图文字奖励

[论文](https://arxiv.org/abs/2612.05535)

用整图文字正确性减少仅在局部字符层面优化所带来的错误监督。SenseNova-U1.5 的 DGPO 实验（PP-OCRv6 用于文字评估）报告：

| 指标 | 对照 | TextFulfill |
|---|---:|---:|
| LongText 中文覆盖率 | 98.5% | 99.1% |
| TIIF Long 1-GNED | .790 | .845 |
| TextAtlas CER ↓ | .202 | .185 |

**启示：** 文字区域的 literal、完整性、读序和位置应分别评估；OCR 读对并不证明字形正确。结果不是 Klein 9B 的中文严格字形测试，复现还需要核对实际数据与代码。

## 03 · DaRo：在 Student 路径对齐目标分布

[论文](https://arxiv.org/abs/2612.05783)

Student 访问的状态由真实目标特征分布监督，而非仅拟合 Teacher 的速度。Z-Image-Turbo 八步对照：

<figure class="research-figure"><figcaption><strong>八步生成 FID（越低越好）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>Turbo</span><i style="--bar:92.17%"></i><b>27.65</b></div>
<div class="research-bar"><span>OPSD</span><i style="--bar:82.63%"></i><b>24.79</b></div>
<div class="research-bar"><span>Turbo–DaRo</span><i style="--bar:80.63%"></i><b>24.19</b></div>
</div><p class="research-note">作者报告的 FID；HPSv3 是不同量纲，另列于下。</p></figure>

| 方法 | FID ↓ | HPSv3 ↑ |
|---|---:|---:|
| Turbo | 27.65 | 11.33 |
| OPSD | 24.79 | 10.53 |
| Turbo–DaRo | 24.19 | 12.27 |

**启示：** 原文另有 Qwen-Image-2.1 八步比较，但不能把上述指标误归给该模型。在短路径上直接比较同噪声、同训练预算的真实分布约束和 teacher velocity，不把八步结果当作四步或参考人像一致性的证据。

## 04 · DreamLite2：先 OPD 再 DMD2

[论文](https://arxiv.org/abs/2612.12225) · [项目页](https://echrao.github.io/DreamLite2/)

<div class="research-flow" aria-label="方法流程"><div><strong>多 Teacher</strong><small>不同能力监督</small></div><span aria-hidden="true">→</span><div><strong>OPD</strong><small>Student 状态上对齐</small></div><span aria-hidden="true">→</span><div><strong>DMD2</strong><small>分布匹配蒸馏</small></div><span aria-hidden="true">→</span><div><strong>评测</strong><small>逐项检查能力保留</small></div></div>

0.39B 模型的关键比较：

| 方案 | GenEval | DPG | GEdit | ImgEdit |
|---|---:|---:|---:|---:|
| 20-step Base | .75 | 85.1 | 7.40 | 4.05 |
| Direct DMD2 | .71 | 84.9 | 6.93 | 3.71 |
| OPD | .69 | 83.7 | 7.45 | 4.06 |
| OPD + DMD2 | .72 | 86.4 | 7.26 | 3.83 |

联合流程有取舍，并非所有指标都改善。优先比较相同训练与推理预算下不同能力的退化；使用前检查项目页权重和代码实际可用状态。

## 05 · 其他值得留档的原精选

- **WaDi**：[论文](https://arxiv.org/abs/2612.12549) · [代码](https://github.com/gudaochangsheng/WaDi)。权重方向调整与参数效率研究；SD1.5/COCO2017 的 VSD 实验，作者对照 LoRA 120.9M/FID 25.27、LoRaD 83.8M/20.86、全量微调 860M/23.30。必须匹配训练预算，不外推到任意基模。
- **TIPS**：[论文](https://arxiv.org/abs/2612.12379)。合成多视角身份训练数据，IRRA 的 CUHK few-shot 文搜人评测中，SPG→SPG+IDPG 的 ID Sim .886→.919、Rank-1 54.29→55.73；不等价于人脸或体型直接保持。
- **Ideogram 4.6 Dev**：[官方](https://ideogram.ai/models/4.6-dev/) · [模型入口](https://huggingface.co/ideogram-ai/Ideogram-4.6-dev)。开放权重 DiT 编辑模型，官方列出 BF16 38GB、FP8 21GB、NF4 14GB；大小是发布说明，不能直接换算为运行显存和端到端性能。

本期优先阅读 Revelio、TextFulfill、DaRo 和 DreamLite2 的对照设计。仅在对应任务通过基础评测后再开展新训练。
