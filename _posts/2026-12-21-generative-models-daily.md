---
layout: research_editorial
title: "生成模型研究精选 · 2026-12-21"
date: 2026-12-21 08:00:00 +0800
categories: [每日论文精选]
tags: [强化学习, 视频生成, DiffusionART, DiffusionNFT, Flow-GRPO, DMD]
description: "从梯度响应理解扩散强化学习，以及时空密集奖励的实际实验。"
highlights: [{"label":"跨 prefix 状态波动","value":"0.365 → 0.518","detail":"第 1→8 步，GenEval 重采样。"},{"label":"动作相关波动","value":"0.454 → 0.171","detail":"相同实验，高噪声阶段动作影响更大。"},{"label":"DMD 人评胜率","value":"59.4%","detail":"DenseReward 时空变体 vs 原方法。"}]
hero_chart: {"title":"DenseReward · 总体人评胜率 / %","max":100,"bars":[{"label":"DPO","value":66.3,"display":"66.3%"},{"label":"DiffusionNFT","value":56.9,"display":"56.9%"},{"label":"DMD","value":59.4,"display":"59.4%"}],"note":"相对各自原方法；不同方法的胜率不能当作绝对质量排名。","source":"https://arxiv.org/abs/2612.26930"}
figures_only: true
cover_figure: {"url":"https://arxiv.org/html/2612.26930v1/teaser.png","number":"Fig. 1","label":"DenseReward · 时空密集奖励","author":"DenseReward 作者","paper":"https://arxiv.org/abs/2612.26930","license":"remote"}
---

## Supercharging Visual Generation · RL 梯度

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.26994">论文原文 ↗</a><a href="https://github.com/vanzll/DiffusionART">项目 / 代码 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://vanzll.github.io/assets/blog/diffusion-rl/prefix_spread_compact.png" target="_blank" rel="noopener"><img src="https://vanzll.github.io/assets/blog/diffusion-rl/prefix_spread_compact.png" alt="作者解读 · Fig. 3 · 固定 prefix 分支" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>作者解读 · Fig. 3 · 固定 prefix 分支</strong><span><a href="https://arxiv.org/html/2612.26994v1#S4.SS1">原论文 Fig. 2</a> · 作者博客原图直链</span></figcaption></figure>

| 方法（Table 2） | 单状态参数响应 P/F | 跨状态聚合保留率 |
|---|---:|---:|
| Flow-GRPO | 3.8 | 29.7% |
| DiffusionNFT | 41.4 | 24.7% |
| DiffusionART | 128.6 | 27.1% |

<p class="paper-caveat">作者探针；不是推荐系数、非四步实测。</p>

<figure class="research-figure">
<figcaption><strong>原文数据重绘 · GenEval 受控重采样：奖励标准差</strong>（Figure 2，作者报告）</figcaption>
<div class="research-bars" aria-label="第1步与第8步组内及跨组标准差">
  <div class="research-bar"><span>第1步 · 动作</span><i style="--bar:87.6%"></i><b>0.454</b></div>
  <div class="research-bar"><span>第8步 · 动作</span><i style="--bar:33%"></i><b>0.171</b></div>
  <div class="research-bar"><span>第1步 · 状态</span><i style="--bar:70.5%"></i><b>0.365</b></div>
  <div class="research-bar"><span>第8步 · 状态</span><i style="--bar:100%"></i><b>0.518</b></div>
</div>
<p class="research-note">同一坐标轴，最大值 0.518。动作指固定 prefix 时的奖励波动；状态指跨 prefix 平均奖励的波动。不是任意调度或四步模型的实测。</p>
</figure>


## DenseReward · 时空密集奖励

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.26930">论文原文 ↗</a><a href="https://github.com/xiahongchi/DenseReward">项目 / 代码 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.26930v1/teaser.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.26930v1/teaser.png" alt="Fig. 1 · 密集时空奖励及对照结果" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 1 · 密集时空奖励及对照结果</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.26930">论文</a> · 原站直链</span></figcaption></figure>

| 方法 | vs 原方法 | vs 仅时间 |
|---|---:|---:|
| DPO | 66.3% | 65.0% |
| DiffusionNFT | 56.9% | 55.8% |
| DMD | 59.4% | 56.0% |

<p class="paper-caveat">90 对样本、32 人盲评；时空变体总体胜率。</p>


<figure class="research-figure">
<figcaption><strong>原文数据重绘 · 时空方案的总体质量人评胜率</strong>（作者 Table 1，%，50% 为平局基准）</figcaption>
<div class="research-bars">
 <div class="research-bar"><span>DPO vs 原方法</span><i style="--bar:66.3%"></i><b>66.3%</b></div>
 <div class="research-bar"><span>DPO vs 仅时间</span><i style="--bar:65%"></i><b>65.0%</b></div>
 <div class="research-bar"><span>NFT vs 原方法</span><i style="--bar:56.9%"></i><b>56.9%</b></div>
 <div class="research-bar"><span>NFT vs 仅时间</span><i style="--bar:55.8%"></i><b>55.8%</b></div>
 <div class="research-bar"><span>DMD vs 原方法</span><i style="--bar:59.4%"></i><b>59.4%</b></div>
 <div class="research-bar"><span>DMD vs 仅时间</span><i style="--bar:56%"></i><b>56.0%</b></div>
</div>
<p class="research-note">90 对视频划分到六种比较，32 名参与者盲评；百分比为选择时空变体的比例。结果不意味着图片任务中相同收益。</p>
</figure>

