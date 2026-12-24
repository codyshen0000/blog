---
layout: research_editorial
title: "生成模型研究精选 · 2026-12-22"
date: 2026-12-22 08:25:00 +0800
categories: [每日论文精选]
tags: [强化学习, 图像编辑, DiT, VLM Judge]
description: "局部互补偏好、多人编辑串扰及分模态 ART 工程进展。"
highlights: [{"label":"GenEval Position","value":".65 → .78","detail":"RePair，Klein Base 9B，50 步候选。"},{"label":"跨实例泄漏","value":"29.6 → 5.8%","detail":"MIRAGE 盲评，越低越好。"},{"label":"感知画质","value":"7.113 → 6.670","detail":"MIRAGE 同论文自动评估有所下降。"}]
hero_chart: {"title":"MIRAGE · 目标执行率 / %","max":100,"bars":[{"label":"Base","value":60.4,"display":"60.4%"},{"label":"MIRAGE","value":92.1,"display":"92.1%"}],"note":"越高越好；作者抽样人评，50 步 Klein Base 9B。","source":"https://arxiv.org/html/2604.05180v2"}
---

本文为原期研究精选的公开归档，按原发布日期整理。数字为论文作者报告，未独立复现；不同任务、指标和算力预算不直接混比。


## 01 · RePair v2：从两张不完美图中提取互补局部偏好

[论文](https://arxiv.org/html/2612.24868v2) · [项目页](https://github.com/Junc1i/RePair_page)

不是把坏图丢弃，也不是把局部最优图拼接在一起；对构图相近的候选定位可信局部比较，独立计算区域 Flow-DPO 的偏好方向。

<div class="research-flow" aria-label="方法流程"><div><strong>相关噪声</strong><small>对齐构图的候选</small></div><span aria-hidden="true">→</span><div><strong>局部对比</strong><small>定位互补成功与失败</small></div><span aria-hidden="true">→</span><div><strong>一致性过滤</strong><small>排除不可靠配对</small></div><span aria-hidden="true">→</span><div><strong>区域偏好损失</strong><small>全图独立评测</small></div></div>

| Klein Base 9B | Base | Vanilla DPO | RePair |
|---|---:|---:|---:|
| GenEval | .83 | .84 | .87 |
| Position | .65 | .66 | .78 |

<figure class="research-figure"><figcaption><strong>OneIG 子集的局部监督消融（Overall）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>无相关噪声</span><i style="--bar:51.70%"></i><b>0.517</b></div>
<div class="research-bar"><span>无一致性过滤</span><i style="--bar:53.50%"></i><b>0.535</b></div>
<div class="research-bar"><span>单方向</span><i style="--bar:52.80%"></i><b>0.528</b></div>
<div class="research-bar"><span>完整 RePair</span><i style="--bar:54.20%"></i><b>0.542</b></div>
</div><p class="research-note">单方向消融包含 GPT 编辑的数据构造变化，并非纯聚合对照。</p></figure>

候选用 50 步 T2I 生成，训练代码及权重未核验。区域梯度冲突也不能由输出空间的局部方向直接推断为共享参数冲突。

## 02 · MIRAGE v2：多对象编辑中的目标串扰

[论文](https://arxiv.org/html/2604.05180v2) · [MIT 代码](https://github.com/ZiqianLiu666/MIRAGE) · [数据集](https://huggingface.co/datasets/ziqiangoodgood/MIRA-Bench-v1.1)

大规模更新后的 200 张真实拥挤场景，每张五个编辑任务，利用指令拆解、区域去噪、全图融合应对多个相似对象。50 步 **Klein Base 9B** 上：

<figure class="research-figure"><figcaption><strong>人类评估（%）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>目标执行 · Base</span><i style="--bar:60.40%"></i><b>60.4</b></div>
<div class="research-bar"><span>目标执行 · MIRAGE</span><i style="--bar:92.10%"></i><b>92.1</b></div>
<div class="research-bar"><span>跨实例泄漏 · Base</span><i style="--bar:29.60%"></i><b>29.6</b></div>
<div class="research-bar"><span>跨实例泄漏 · MIRAGE</span><i style="--bar:5.80%"></i><b>5.8</b></div>
</div><p class="research-note">目标执行越高越好；泄漏越低越好。为作者抽样盲评，非四步或多参考身份绑定的证据。</p></figure>

| 自动评估 | Base | MIRAGE |
|---|---:|---:|
| 感知画质 ↑ | 7.113 | 6.670 |
| 背景 PSNR ↑ | 19.682 | 26.807 |

**启示：** 对多参考条件分别统计目标位正确、串扰、保护场景及所有目标同时通过。不能用只评背景来检验两个可编辑位置之间的错误转移。区域融合也可能损伤画质。

## 03 · 工程观察：DiffusionART 的分模态实现

[verl-omni PR #1106](https://github.com/verl-project/verl-omni/pull/1106)

12 月 19 日的 622f89e 修正分模态 Reward 读取。音频和视频 token 分别计算 covariance 与 mask，工程测试为 20 步、8 张 H200、8 prompts × 8 samples、两次训练更新；仅验证短链路，尚非收敛结果。公开实现的固定音视频块也不等于图像中变化的区域掩码。

**实验卡：** 在现有缓存数据上固定轨迹，将全局奖励与各组件的协方差方向分别测量；使用固定语义区域和可见证据，并保留所有组为分母。若需要确认真正梯度冲突，则另测共享参数的带符号梯度内积。先验证方向，再改变损失。
