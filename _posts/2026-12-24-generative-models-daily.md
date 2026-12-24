---
layout: research_editorial
title: "生成模型研究精选 · 2026-12-24"
date: 2026-12-24 15:40:00 +0800
categories: [每日论文精选]
tags: [DiT, 图像编辑, 少步蒸馏, 视频生成, 强化学习]
description: "显式空间对应、参考强度、少步蒸馏、视频主体重现及 ART 工程观察。"
highlights: [{"label":"点对应 PCK@1%","value":"52.16 → 23.74%","detail":"PointEdit：只打乱配对编号，坐标保持不变。"},{"label":"DiT 延迟","value":"1.971 → 1.609 s","detail":"CacheFlow：同框架，无缓存 vs 加缓存。"},{"label":"多人 Multi-ID","value":"27.9 → 34.3","detail":"FaceRoute，无序匹配，不证明槽位正确。"}]
hero_chart: {"title":"CacheFlow · DiT 延迟 / 秒","max":2,"bars":[{"label":"无缓存","value":1.971,"display":"1.971 s"},{"label":"CacheFlow-Fast","value":1.609,"display":"1.609 s"}],"note":"相同 Qwen-Image-Edit 框架，越低越好；不是端到端时延。","source":"https://arxiv.org/abs/2612.38695"}
figures_only: true
cover_figure: {"url":"https://arxiv.org/html/2612.37707v1/figure2.png","number":"Fig. 2","label":"ReentryMem · 主体重现","author":"ReentryMem 作者","paper":"https://arxiv.org/abs/2612.37707","license":"remote"}
---

## PointEdit · 显式点对应

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.35856">论文原文 ↗</a><a href="https://wyhlovecpp.github.io/PointEdit-Project-Page/">项目 / 代码 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.35856v1/model_overview.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.35856v1/model_overview.png" alt="Fig. 2 · 配对 Point RoPE" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 配对 Point RoPE</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.35856">论文</a> · 原站直链</span></figcaption></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.35856v1/compare_real.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.35856v1/compare_real.png" alt="Fig. 4 · 真实图像编辑对照" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · 真实图像编辑对照</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.35856">论文</a> · 原站直链</span></figcaption></figure>

| 控制试验 | PCK@1% |
|---|---:|
| 正确配对 | 52.16% |
| 只打乱编号 | 23.74% |
| 28步真实编辑 | 61.0% |
| 四步真实编辑 | 63.7% |

<p class="paper-caveat">Klein 4B 同 checkpoint；原始代码权重尚未发布。</p>

<figure class="research-figure"><figcaption><strong>原文数据重绘 · 仅交换目标点编号的 PCK@1%（%，越高越好）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>正确配对</span><i style="--bar:52.16%"></i><b>52.16</b></div>
<div class="research-bar"><span>打乱编号</span><i style="--bar:23.74%"></i><b>23.74</b></div>
</div><p class="research-note">同一批 709 个带目标点的案例，只改变配对编号。</p></figure>


## CacheFlow · 频域蒸馏与缓存

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.38695">论文原文 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.38695v1/method.drawio.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.38695v1/method.drawio.png" alt="Fig. 2 · 频域蒸馏＋学习式缓存" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 频域蒸馏＋学习式缓存</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.38695">论文</a> · 原站直链</span></figcaption></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.38695v1/edit.drawio.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.38695v1/edit.drawio.png" alt="Fig. 5 · 图像编辑结果" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 5 · 图像编辑结果</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.38695">论文</a> · 原站直链</span></figcaption></figure>

| 配置 | DiT 延迟 | GEdit-CN Overall |
|---|---:|---:|
| CacheFlow，不使用缓存 | 1.971 s | 6.73 |
| CacheFlow-Fast | 1.609 s | 6.72 |

<p class="paper-caveat">Qwen-Image-Edit；DiT 计时、有效 NFE；代码未发布。</p>

<figure class="research-figure"><figcaption><strong>原文数据重绘 · Qwen-Image-Edit · DiT 延迟（s）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>无缓存</span><i style="--bar:98.55%"></i><b>1.971</b></div>
<div class="research-bar"><span>CacheFlow-Fast</span><i style="--bar:80.45%"></i><b>1.609</b></div>
</div><p class="research-note">作者同框架对照，越低越好；不包含完整端到端延迟。</p></figure>


## ReentryMem · 视频主体重现

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.37707">论文原文 ↗</a><a href="https://github.com/LynnReal-AI/ReentryMem">项目 / 代码 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.37707v1/figure2.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.37707v1/figure2.png" alt="Fig. 2 · Cross-attention、加权监督、局部 re-noise" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · Cross-attention、加权监督、局部 re-noise</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.37707">论文</a> · 原站直链</span></figcaption></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.37707v1/figure3a.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.37707v1/figure3a.png" alt="Fig. 4 · 主体重现对比" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · 主体重现对比</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.37707">论文</a> · 原站直链</span></figcaption></figure>

| 指标 | Euler | Localized |
|---|---:|---:|
| TCM ↑ | .9231 | .9318 |
| 主体一致性 ↑ | .8380 | .8378 |
| 重现率 ↑ | 99.2% | 97.2% |

<p class="paper-caveat">Wan2.2 同 checkpoint、50 步，主体重现率与动态有取舍。</p>

## FaceRoute · 参考强度

<div class="paper-source-links"><a href="https://arxiv.org/abs/2612.30379">论文原文 ↗</a></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.30379v1/fig2_faceroute_color.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.30379v1/fig2_faceroute_color.png" alt="Fig. 2 · Face-key attention bias" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · Face-key attention bias</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.30379">论文</a> · 原站直链</span></figcaption></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.30379v1/fig_xversebench_first5_comparison.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.30379v1/fig_xversebench_first5_comparison.png" alt="Fig. 6 · Klein 9B 40步结果" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 6 · Klein 9B 40步结果</strong><span>作者原图 · <a href="https://arxiv.org/abs/2612.30379">论文</a> · 原站直链</span></figcaption></figure>

| 配置 | 未见照片 ID ↑ | 参考图 ID ↑ | 参考偏好指标 ↓ |
|---|---:|---:|---:|
| Base | .3465 | .4388 | .1044 |
| 整图 α=1.5 | .3766 | .4866 | .1236 |
| 整图 α=2.5 | .3979 | .5376 | .1658 |
| 人脸 α=1.5 | .3684 | .4789 | .1204 |
| 人脸 α=2.5 | .3907 | .5271 | .1608 |

<p class="paper-caveat">40 步 Klein Base 9B，无序匹配不能证明 ID 槽位，代码未公开。</p>

<figure class="research-figure"><figcaption><strong>原文数据重绘 · 三至五人 · 无序 Multi-ID（作者评分）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>Base</span><i style="--bar:69.75%"></i><b>27.9</b></div>
<div class="research-bar"><span>增强整图参考</span><i style="--bar:85.75%"></i><b>34.3</b></div>
</div><p class="research-note">1,125 个案例，人数准确率 85.0% / 84.9%；无序匹配不证明正确槽位。</p></figure>


## DiffusionART · 公开训练记录

<div class="paper-source-links"><a href="https://github.com/verl-project/verl-omni/pull/1106">论文原文 ↗</a></div>

<figure class="research-figure"><figcaption><strong>PR #1106 · 公开前九次训练 Mean Reward</strong></figcaption><svg viewBox="0 0 600 300" role="img" aria-label="前九步训练Reward 2.50 3.97 3.14 2.61 4.57 4.99 5.54 6.56 5.10" xmlns="http://www.w3.org/2000/svg"><title>公开训练奖励记录</title><desc>不同 prompt，每个点为一次训练记录，不是固定验证集。</desc><line x1="52" x2="556" y1="250" y2="250" stroke="currentColor" opacity=".2"/><text x="42" y="254" text-anchor="end" fill="currentColor" font-size="12">0</text><line x1="52" x2="556" y1="198" y2="198" stroke="currentColor" opacity=".2"/><text x="42" y="202" text-anchor="end" fill="currentColor" font-size="12">2</text><line x1="52" x2="556" y1="146" y2="146" stroke="currentColor" opacity=".2"/><text x="42" y="150" text-anchor="end" fill="currentColor" font-size="12">4</text><line x1="52" x2="556" y1="94" y2="94" stroke="currentColor" opacity=".2"/><text x="42" y="98" text-anchor="end" fill="currentColor" font-size="12">6</text><line x1="52" x2="556" y1="42" y2="42" stroke="currentColor" opacity=".2"/><text x="42" y="46" text-anchor="end" fill="currentColor" font-size="12">8</text><polyline fill="none" stroke="#0071e3" stroke-width="3" points="52,185 115,146.78 178,168.36 241,182.14 304,131.18 367,120.25999999999999 430,105.96000000000001 493,79.44 556,117.4"/><circle cx="52" cy="185" r="4" fill="#0071e3"/><text x="52" y="167" font-size="12" fill="currentColor" text-anchor="middle">2.5</text><text x="52" y="273" font-size="12" fill="currentColor" text-anchor="middle">1</text><circle cx="115" cy="146.78" r="4" fill="#0071e3"/><text x="115" y="128.78" font-size="12" fill="currentColor" text-anchor="middle">3.97</text><text x="115" y="273" font-size="12" fill="currentColor" text-anchor="middle">2</text><circle cx="178" cy="168.36" r="4" fill="#0071e3"/><text x="178" y="150.36" font-size="12" fill="currentColor" text-anchor="middle">3.14</text><text x="178" y="273" font-size="12" fill="currentColor" text-anchor="middle">3</text><circle cx="241" cy="182.14" r="4" fill="#0071e3"/><text x="241" y="164.14" font-size="12" fill="currentColor" text-anchor="middle">2.61</text><text x="241" y="273" font-size="12" fill="currentColor" text-anchor="middle">4</text><circle cx="304" cy="131.18" r="4" fill="#0071e3"/><text x="304" y="113.17999999999999" font-size="12" fill="currentColor" text-anchor="middle">4.57</text><text x="304" y="273" font-size="12" fill="currentColor" text-anchor="middle">5</text><circle cx="367" cy="120.25999999999999" r="4" fill="#0071e3"/><text x="367" y="102.25999999999999" font-size="12" fill="currentColor" text-anchor="middle">4.99</text><text x="367" y="273" font-size="12" fill="currentColor" text-anchor="middle">6</text><circle cx="430" cy="105.96000000000001" r="4" fill="#0071e3"/><text x="430" y="87.96000000000001" font-size="12" fill="currentColor" text-anchor="middle">5.54</text><text x="430" y="273" font-size="12" fill="currentColor" text-anchor="middle">7</text><circle cx="493" cy="79.44" r="4" fill="#0071e3"/><text x="493" y="61.44" font-size="12" fill="currentColor" text-anchor="middle">6.56</text><text x="493" y="273" font-size="12" fill="currentColor" text-anchor="middle">8</text><circle cx="556" cy="117.4" r="4" fill="#0071e3"/><text x="556" y="99.4" font-size="12" fill="currentColor" text-anchor="middle">5.1</text><text x="556" y="273" font-size="12" fill="currentColor" text-anchor="middle">9</text></svg><p class="research-note">作者 12 月 23 日在公开 PR 中记录的不同 prompt 训练奖励；节点第9步被回收，不能据此声称稳定收敛或验证集提升。</p></figure>

<p class="paper-caveat">不同 prompt 的前 9 次训练；不是验证集收敛。</p>

