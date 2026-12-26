---
layout: research_classic
title: "生成模型日报 12.26 · 连续 Prompt 扩写、长视频换人与 ART 30 步验证"
date: 2026-12-26 08:00:00 +0800
categories: [每日论文精选]
tags: [DiT, FlowMatching, DMD2, ART, PromptExpansion, VideoGeneration, Identity]
description: "两篇新论文与一项持续跟踪：DRAFT 的在线描述条件训练、DaCapo 的角色锚点与四步流水线、ART 的固定验证集结果。"
research_date: "2026-12-26"
cover_figure:
  url: "https://arxiv.org/html/2612.40975v1/figure_structure.png"
  number: "Fig. 2"
  label: "连续描述与图像共享骨干"
  author: "Bingyin Mei et al."
  paper: "https://arxiv.org/abs/2612.40975"
  license: remote
---

> **本期判断**：优先精读 DRAFT 的条件分布错位实验和 DaCapo 的历史条件蒸馏。两者都说明：训练时接收到的条件质量、时序与实际推理要匹配，独立子模块各自变好并不等于组合系统变好。另跟进此前已记录的 ART 公共 PR，不将后续 30 步结果当作新论文。

| 优先级 | 工作 | 可信证据 | 适合借鉴 |
|---|---|---|---|
| A | DRAFT / DRAFT-R | 8 文本步同预算 GenEval 59.01→69.02 | 原 prompt 与扩写分开保留，训练接触部署条件 |
| A | DaCapo | 768p 四步 DMD2，8×H100 稳态 27.3 FPS | 角色锚点、源内容、历史的角色分离 |
| 跟进 | verl-omni ART PR #1106 | LTX-2.3 30 步，16 验证 prompts，9.26→12.90 | 固定评测、分量轨迹，避免以训练 reward 代替质量 |

## 01 / DRAFT：模型自己采样可读的连续描述

**DRAFT: Detail Representations as Flow-generated continuous Text-latents for Image Generation**

2026-12-24 · Bingyin Mei et al. · 清华、北大、中国科大等 · [原文](https://arxiv.org/abs/2612.40975) · [代码](https://github.com/wolfvoid/DRAFT) · [标注数据](https://huggingface.co/datasets/wolfvoid/DRAFT-PDI)

### 核心结构

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.40975v1/figure_structure.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.40975v1/figure_structure.png" alt="共享骨干、预测模式和路由" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 共享骨干、预测模式和路由</strong><span>Mei et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.40975">论文</a> · 原站直链</span></figcaption></figure>

传统 prompt expansion 是文本生成再编码。DRAFT 用同一个 956M 可训练参数骨干，在冻结 FLAN-T5-Large 的空间先生成连续细节描述，再绘制 RGB 图像；需要检查、人工编辑时才并行读出离散文本。原始 prompt P 保留为独立条件，而不是用扩写完全覆盖它。

<div class="rr-math">
\[
P=E(p)\in\mathbb R^{128\times1024},\quad
D\sim p_\theta(D\mid P),\quad
I\sim p_\theta(I\mid P,D).
\]
</div>

<div class="rr-flow"><div class="rr-flow-row"><div>原始 P<br>不可丢失要求</div><span class="rr-flow-arrow">→</span><div>TEXT_FLOW<br>采样连续 D</div><span class="rr-flow-arrow">→</span><div>IMAGE_FLOW<br>P + D → 图像</div></div><p class="rr-note">可选支路：D → 并行 read-out → 审查/编辑 → E(d′) → IMAGE_FLOW；并非必经步骤。</p></div>

3 个预测模式，共 5 条训练路由。常规训练使用真实图配对的参考描述；DRAFT-R 在共享 350k checkpoint 后继续 50k 步，其中 35% 更新先无梯度采样 8 步 D，再以配对真图训练 image flow。该路由只反传图像 loss，并不是通过整条文本采样链做端到端梯度。

<div class="rr-math">
\[
D_{\rm roll}=\operatorname{sg}(\operatorname{Euler}_8(P,\epsilon_D)),\qquad
\mathcal L_{\rm img}=\mathbb E\|\hat v_\theta(I_t,t,P,D_{\rm roll})-(I_0-\epsilon_I)\|^2/(3\cdot512^2).
\]
</div>

式子为 Route 5 的机制简写（原方法为 clean RGB prediction 外部转换速度）。训练之目的在于让 image flow 看见实际可能出现的不完整的描述，而非只看人工精修条件。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.40975v1/figure_dataset.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.40975v1/figure_dataset.png" alt="两级描述构建与检查" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 两级描述构建与检查</strong><span>Mei et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.40975">论文</a> · 原站直链</span></figcaption></figure>

### 数据与证据

DRAFT-PDI 共 23,614,114 条源记录；HF 实际可浏览八个数据配置，发布的是 ID、来源和新标注，不是 2361 万可直接下载训练的图像。图像及继承文本仍需从原来源按协议取得。

<figure class="rr-chart"><figcaption>DRAFT-PDI 数据来源构成（记录数）</figcaption><div class="rr-simplebars"><div><span>CC12M</span><i style="--w:46.45%"></i><b>10.969M</b></div><div><span>FLUX-Reason</span><i style="--w:23.19%"></i><b>5.475M</b></div><div><span>JourneyDB</span><i style="--w:17.58%"></i><b>4.151M</b></div><div><span>fine-t2i</span><i style="--w:7.21%"></i><b>1.702M</b></div><div><span>Synthetic</span><i style="--w:5.06%"></i><b>1.195M</b></div><div><span>BLIP3o</span><i style="--w:0.25%"></i><b>0.059M</b></div><div><span>ShareGPT-4o</span><i style="--w:0.19%"></i><b>0.046M</b></div><div><span>DALL·E3 Discord</span><i style="--w:0.07%"></i><b>0.017M</b></div></div><p class="rr-note">总计 23,614,114 条；柱长为总记录比例，来源 Table 9 与 HF dataset card。</p></figure>

| 训练设置 | DRAFT | DRAFT-R |
|---|---:|---:|
| Trainable | 956M | 956M |
| 默认 text steps | 100 | 8 |
| Image steps | 100 | 100 |
| GenEval（默认） | 64.46 | 69.02 |
| DPG-Bench | 81.87 | 84.57 |
| 连续路径端到端 / 单 A800 | 18.87 s | 12.82 s |
| Image flow | 12.27 s | 12.27 s |

来源：Table 2、5、29；512×512 像素生成，A800 BF16 batch1。延迟从文本部分降低，而不是图像模型从 100 步变成 8 步。

<figure class="paper-figure remote-paper-figure"><a href="https://raw.githubusercontent.com/wolfvoid/DRAFT/main/assets/text_steps.png" target="_blank" rel="noopener"><img src="https://raw.githubusercontent.com/wolfvoid/DRAFT/main/assets/text_steps.png" alt="文本步数与 GenEval/词保留的关系" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>作者项目图 · 文本步数与 GenEval/词保留的关系</strong><span>Mei et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.40975">论文</a> · 原站直链</span></figcaption></figure>

<figure class="rr-chart"><figcaption>固定 text steps = 8：GenEval / 100</figcaption><div class="rr-simplebars"><div><span>DRAFT</span><i style="--w:59.01%"></i><b>59.01</b></div><div><span>DRAFT-R</span><i style="--w:69.02%"></i><b>69.02</b></div></div><p class="rr-note">Table 5：作者以未舍入分数报告 +10.00 pp；图像均为 100 步。</p></figure>

更有意义的是固定 DRAFT-R 的 image weights，仅替换 D 的来源：

| 条件来源（同模型、配对图像 seeds） | GenEval | Position | 文本耗时 |
|---|---:|---:|---:|
| D 为空 | 65.77 | 28.50 | 0 |
| 内置 8-step flow | 70.34 | 32.75 | 0.56 s |
| Qwen3.5-0.8B 1-pass | 70.31 | 40.00 | 5.02 s |
| Qwen3-1.7B 1-pass | 73.58 | 38.00 | 2.47 s |
| Qwen3.8-27B 教师（最多 4 轮检查） | 79.06 | 67.25 | 未报告 |

<figure class="rr-chart"><figcaption>固定 image weights：Position 分数 / 100</figcaption><div class="rr-simplebars"><div><span>Empty D</span><i style="--w:28.50%"></i><b>28.5</b></div><div><span>8-step flow</span><i style="--w:32.75%"></i><b>32.75</b></div><div><span>Qwen3.5-0.8B</span><i style="--w:40.00%"></i><b>40</b></div><div><span>Qwen3-1.7B</span><i style="--w:38.00%"></i><b>38</b></div><div><span>27B 教师</span><i style="--w:67.25%"></i><b>67.25</b></div></div><p class="rr-note">Table 6 的配对运行；不要与 Table 2 的默认 seed 结果混用。</p></figure>

**关键反例**：1.7B 与 27B 教师在检查词保留上均达到 100%，但位置正确率相差 29.25 pp。因此词都保留下来不是空间绑定正确的充分条件。另一方向也需警惕：在四到 100 文本步范围内，DRAFT-R 完整词保留率从 57.8% 提到 78.1%，但 GenEval 的最高值是 70.22，100 步只有 65.42。原始 prompt 即使没被删除，也可能被冲突描述覆盖。

### 可迁移实验：先排查扩写的角色冲突，再谈在线训练

| 对照 | 只改变什么 | 测试与通过条件（建议，未实测） |
|---|---|---|
| A | 原始 prompt，不扩写 | 固定图像 checkpoint/noise/输出网格 |
| B | 普通扩写替代原 prompt | 12 个短指令：2 主体绑定、空间、显式中文字符串各 4 |
| C | 保留原要求的约束清单 + 扩写；仅在同一模型支持条件格式时追加 | 每个固定 seed 核对主体、位置、文字精确率、未要求区域；同时记录延迟 |
| D | 仅在 C 确认条件质量是瓶颈后，比较参考描述 vs 模型自采样描述训练 | 同来源训练集、同 image-update 数量与条件路由，另报计算成本；独立来源留出集 |

先做 A/B/C 的 36 张对照（假如每题每臂一个固定 seed）。不可将 DRAFT 的结果直接外推至少步 FLUX 或人像编辑。扩写机制与图像文字渲染不同，不能把英文 prompt 保留率当中文 OCR 准确率。

**局限与开源**：实际仓库包含训练/推理/数据与评测代码，作者注明模型权重尚未公开、未完成端到端复现、代码许可证尚未指定。HF 标注卡还有一个重要披露：512 条描述验证记录来自训练候选清单，502 条的两文本字段都完全匹配，不能视为独立 holdout；并不证明这些记录实际用于训练。DRAFT-R 还改变 P+D 更新比例 21.7%→45%，训练总成本多 5.5%，只有一条训练轨迹，无法单独归因给在线 rollout。与独立生成基线 MiniT2I-L/16 的 GenEval 86.10 相比仍有差距；长提示 TIIF 61.20→61.21，几乎不变。

## 02 / DaCapo：角色锚点 + 四步时序蒸馏

**DaCapo: Unified Real-Time Character Replacement for Minute-Scale Videos**

2026-12-24 · Shengrong Gu, Peiyan Guan, Yequan Bie, Duo Li, Quande Liu, Xi Chen, Zili Yi · 南京大学、腾讯、香港科技大学 · [原文](https://arxiv.org/abs/2612.41409) · [推理源码](https://github.com/Mahfaerac/DaCapo) · [权重](https://huggingface.co/mahfaerac/DaCapo)

### 同一个 DiT，两种角色分工

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41409v1/training_pipeline.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41409v1/training_pipeline.png" alt="共享 IC-LoRA 联合训练与蒸馏" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 共享 IC-LoRA 联合训练与蒸馏</strong><span>Gu et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.41409">论文</a> · CC BY 4.0</span></figcaption></figure>

以 22B LTX-2.5 为底座，rank 256 IC-LoRA 联合训练关键帧与视频段任务（约 1:3）。先在关键帧把参考身份映射到目标视角/灯光，生成 latent anchor；后续每 2 秒一段，使用 anchor 维护身份、源视频维护动作/背景、最近 1 秒生成历史保持接缝连贯。源与目标使用有区分的 3D RoPE 坐标，参考图除独立位置还有可学习 slot embedding。推理不依赖人体 mask 或骨架，但训练数据构建与评估使用分割/检测等工具。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41409v1/data_construction.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41409v1/data_construction.png" alt="逆配对数据与可见性提示" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · 逆配对数据与可见性提示</strong><span>Gu et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.41409">论文</a> · CC BY 4.0</span></figcaption></figure>

数据逆配对：先合成替换后的视频作条件，再用原真实视频作为目标，尽量避免把合成背景瑕疵当监督。作者报告 30k 短视频对（约 40 小时）和 10k 多参考图组。历史 latent 在训练中注入颜色变化/噪声；推理时按场景变化及目标可见性刷新 anchor。此处可见性由 VLM 协助判定，并不保证相似人物不串位。

### 四步 DMD2 为什么能流水化

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41409v1/inference_pipeline.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41409v1/inference_pipeline.png" alt="异步关键帧锚点、四阶段流水与解码" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 5 · 异步关键帧锚点、四阶段流水与解码</strong><span>Gu et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.41409">论文</a> · CC BY 4.0</span></figcaption></figure>

普通离散采样一个 chunk 必须串行走完 4 步。DaCapo 训练时令当前 chunk 的第 s 阶段看到前一 chunk 已完成该阶段、噪声更小的历史尾部；anchor 与 source 保持干净。

<div class="rr-math">
\[
z^{\rm hist,(k)}_s=\operatorname{Tail}_{f_h}\!\left(z_{\sigma_{s+1}}^{(k-1)}\right),
\quad \sigma=\{1,\ 0.9375,\ 0.8333,\ 0.625,\ 0\}.
\]
</div>

训练时从真实史段构造有相应噪声的历史；推理时直接传中间 latent。四个 DiT GPU 按阶段分配不同 chunk，流水填满后每轮出一段，而不是每段只走一个去噪步骤。

| Forward round | Stage 0 | Stage 1 | Stage 2 | Stage 3 |
|---:|---|---|---|---|
| 0 | Chunk 0 | — | — | — |
| 1 | Chunk 1 | Chunk 0 | — | — |
| 2 | Chunk 2 | Chunk 1 | Chunk 0 | — |
| 3 | Chunk 3 | Chunk 2 | Chunk 1 | Chunk 0 |
| 4 | Chunk 4 | Chunk 3 | Chunk 2 | Chunk 1 |

示意调度（非实测时长）。四步 Wavefront 另做 10k 蒸馏更新；学生/假 score/判别器的训练成本不等于普通 4-step 采样。完整 8 GPU 服务还需 VLM、anchor、text encoder、VAE 各一卡。

### 真正有价值的实验：把 ID、场景、时序拆开

20 个配对的 60 秒 BEDLAM2.0 合成视频，有匹配动作、相机和光照的目标渲染。主表是作者设置下与多步基线的比较，不等同吞吐表中的所有四步模型。

| 方法 | 前20 s PSNR | 后20 s PSNR | 前20 s Subject DINO | 后20 s Subject DINO |
|---|---:|---:|---:|---:|
| Wan-Animate | 19.28 | 17.43 | .8455 | .7458 |
| SCAIL-2 | 19.38 | 17.89 | .8430 | .7643 |
| MoCha | 21.24 | 20.83 | .8989 | .8857 |
| DaCapo | 21.89 | 21.72 | .8988 | .8949 |
| Wan 3.0 Prime | 19.42 | 19.94 | .8894 | .9150 |

来源 Table 3。如最后一列所示，DaCapo 不是所有身份指标最高；Subject DINO 是定位裁剪的特征相似度，并不直接判定每个位置的独立 ID、体型或非目标人是否被正确保留。

三条 10 分钟无切镜真实视频的消融揭示几个不同失败机制：

| 变体 | Bg PSNR ↑ | Subject DINO ↑ | Seam error ↓ |
|---|---:|---:|---:|
| Full | 34.26 | .6046 | 1.796 |
| 不刷新 anchor | 28.66 | .6079 | 1.643 |
| 不做 history corruption | 24.62 | .5076 | 2.205 |
| 不传 history | 34.38 | .6021 | 6.987 |

<figure class="rr-chart"><figcaption>10 分钟消融：背景 PSNR / dB（越高越好）</figcaption><div class="rr-simplebars"><div><span>Full</span><i style="--w:85.65%"></i><b>34.26</b></div><div><span>无 refresh</span><i style="--w:71.65%"></i><b>28.66</b></div><div><span>无 corruption</span><i style="--w:61.55%"></i><b>24.62</b></div><div><span>无 history</span><i style="--w:85.95%"></i><b>34.38</b></div></div><p class="rr-note">Table 5，三条无切镜视频的有效分钟均值；背景为 GT 膨胀人物 mask 外。</p></figure>

<figure class="rr-chart"><figcaption>接缝误差（越低越好）</figcaption><div class="rr-simplebars"><div><span>Full</span><i style="--w:25.66%"></i><b>1.796</b></div><div><span>无 refresh</span><i style="--w:23.47%"></i><b>1.643</b></div><div><span>无 corruption</span><i style="--w:31.50%"></i><b>2.205</b></div><div><span>无 history</span><i style="--w:99.81%"></i><b>6.987</b></div></div><p class="rr-note">Table 5，切镜外接缝的中位幅值比偏差；与 PSNR 不同量纲。</p></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41409v1/supp_10m_seams.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41409v1/supp_10m_seams.png" alt="切镜外 chunk 接缝：全模型与移除 history" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. S4 · 切镜外 chunk 接缝：全模型与移除 history</strong><span>Gu et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.41409">论文</a> · CC BY 4.0</span></figcaption></figure>

不刷新 anchor 时 DINO 略高，背景却损伤 5.60 dB；不传历史时背景 PSNR 略优，接缝误差却约 3.89 倍。这不是一个综合 reward 能充分表示的细节。Seam error 描述生成与源视频的接缝变化幅度之比的偏离，不等同主观流畅度，静帧/切镜需另处理。

| 768p，8 GPU，4-step | FPS |
|---|---:|
| Wan-Animate | 3.10 |
| SCAIL-2 | 4.21 |
| MoCha | 1.83 |
| MiniMax-H3 | 4.35 |
| DaCapo wavefront | 27.3 |

27.3 FPS 是流水线填满后的稳态吞吐量（原生输出 24 FPS）；4.4 s/5s 片段由该吞吐换算，不是首段端到端启动延迟或单 GPU latency。基线使用预编码条件，架构与并行方式不同。单 GPU 公开实现未测到论文的多 GPU 吞吐，不能声称加速可直接复现。

### 可复现实验卡

| 条件 | 最小验证（建议，未运行） |
|---|---|
| 数据 | 公开许可的 3–5 段短素材，覆盖双人相似外观、目标离开再进入、切镜；记录参考 ID、目标槽与旁人 |
| 固定 | 同 checkpoint、源帧、尺寸、噪声、2 s chunk、4 个 sigma |
| 对照 | 先检验固定 anchor vs 刷新 anchor；然后单独移除 history，避免同时改多个条件 |
| 指标 | 必需槽存在和 ID 独立判定、非目标人和场景保留、切镜外接缝、首段 latency 和稳态 FPS 分开 |
| 决策 | 先证明源/目标角色不混淆，再比较长视频；仅有裁剪 DINO 升高不足以通过 |

**开放状态**：GitHub 实际有 single-GPU inference 与实验性 ComfyUI nodes；8 GPU streaming 和训练数据/代码尚未发布。HF 文件页核实 dacapo_turbo.safetensors（8.6 GB）存在；README 示例的 int8 文件名与当前列出的权重不同，应先核对兼容性，未下载或运行。仓库标记 Apache-2.0，但 README 另写非商业使用；权重还有 LTX-2.x 条款，商业使用不能据 badge 假定。文章 CC BY 4.0，本文原图使用原址显示。高压缩 VAE 的细节模糊与相似多人角色绑定仍是论文明确局限。

## 03 / ART 追踪：30-step LTX-2.3 的固定验证集

这是对 [12/24 历史精读](/blog/research/2026-12-24/) 中公共 PR 的追加观察，不修改旧报告。作者于 12/24 补充 [PR #1106 的运行结果](https://github.com/verl-project/verl-omni/pull/1106#issuecomment-8018811052)：8×H200，执行代码 49f9d9e，16 个验证 prompts，非精确断点续训。

<figure class="rr-chart"><figcaption>PR #1106：固定验证 prompts 的 Combined reward（原分数）</figcaption><div class="rr-simplebars"><div><span>Step 0</span><i style="--w:66.14%"></i><b>9.26</b></div><div><span>Step 5</span><i style="--w:74.64%"></i><b>10.45</b></div><div><span>Step 10</span><i style="--w:80.50%"></i><b>11.27</b></div><div><span>Step 18</span><i style="--w:86.36%"></i><b>12.09</b></div><div><span>Step 20</span><i style="--w:87.00%"></i><b>12.18</b></div><div><span>Step 30</span><i style="--w:92.14%"></i><b>12.9</b></div></div><p class="rr-note">16 个验证 prompts；离散 checkpoint 实测，非等间隔时间序列；单次运行，无误差棒。</p></figure>

| Step | Combined | HPSv3 | VideoAlign | AudioBox | CLAP | Desync score |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 9.26 | 5.80 | 1.68 | .28 | .71 | .80 |
| 5 | 10.45 | 6.84 | 1.79 | .29 | .70 | .83 |
| 10 | 11.27 | 7.66 | 1.81 | .30 | .69 | .82 |
| 18 | 12.09 | 8.41 | 1.86 | .30 | .70 | .83 |
| 20 | 12.18 | 8.43 | 1.91 | .30 | .69 | .84 |
| 30 | 12.90 | 9.01 | 2.00 | .33 | .69 | .86 |

主要是视频 reward 分量的提升，不能宣称同步或主观视觉质量都改善。训练每步用不同 prompts，不能与上表混画。没有重复、误差棒或同 recipe 的 OmniNFT 对照。[作者规模回复](https://github.com/verl-project/verl-omni/pull/1106#issuecomment-8026790854) 列出 19,487 训练 prompts、batch 32、约 609 steps/epoch；30 步不足以讨论收敛。12/26 核查 PR 仍 open（head 118657d），本运行并非该 head，更不是四步图像编辑实验。

**值得借鉴**：对已有固定配对评测，独立画不同 reward 分量，同时盲审任务必需约束和保留项；遇到 reward 上升而真实通过率下降的样本，不把它们与候选生成不足混为一谈。比较算法时固定 rollout 与评测定义，记录未采样桶与实际分母。先做记录完整性检查，再扩大训练。

## 本期行动顺序

| 顺序 | 低成本优先验证 | 不应做的事 |
|---|---|---|
| 1 | DRAFT：扩写前后明确槽位、精确文字、构图约束，同图像 seed 复核 | 看到多几个关键词就宣称提示遵循提高 |
| 2 | DaCapo：把锚点刷新、源条件、历史传播、启动/稳态时间分别检查 | 把 27.3 FPS 当单卡速度，或 DINO 当换人通过率 |
| 3 | ART：固定评测数据和 reward 分量，真实计数与缺失独立记录 | 把 16 prompts 的单次曲线视为方法排名或上线证据 |

**范围**：12/25 新列表及近期更新（图像、视频、蒸馏、强化学习、Judge）中精选以上两篇及一项跟进。其他候选暂不凑入。本文图表中的数字来自已注明的原论文表、数据卡和公开 PR；实验卡为建议而非复现结果。
