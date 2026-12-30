---
layout: research_classic
title: "生成模型日报 12.30 · 让 VAE 读懂文字与人体，给 DiT 反馈深层语义"
date: 2026-12-30 08:00:00 +0800
categories: [每日论文精选]
tags: [DiT, 中文文字, 图像生成, VAE, 结构控制, 推理加速]
paper_keywords: ["LIVA 2612.44530", "InL 2612.44509", "Input Linear Layer"]
research_topics: [DiT, 中文文字]
description: "LIVA：语义监督让 GenExam 26.5→41.6（同扩散训练预算）；InL：Klein Base 4B 32步无CFG FID 23.20→18.16，四步迁移尚待验证。"
research_date: "2026-12-30"
archive_takeaways:
  - paper: "LIVA"
    note: "VLM 监督塑造 VAE 潜空间；同扩散训练预算 GenExam 26.5→41.6，OCR/人体专项监督有定向收益。"
  - paper: "InL"
    note: "冻结 Klein Base 4B，仅训练输入反馈与临时捷径；32步无CFG FID 23.20→18.16，非四步实证。"
cover_figure:
  url: "https://arxiv.org/html/2612.44530v1/liva_architecture.png"
  number: "Fig. 2"
  label: "联合训练 AE 与视觉语言模型"
  author: "Shizhan Liu et al."
  paper: "https://arxiv.org/abs/2612.44530"
  license: remote
---

> **本期判断**：建议优先精读 LIVA。它把“文字和人体结构是否好生成”往潜空间本身追了一层，并通过定向监督的消融提供证据。InL 则展示一种低参数、无需 CFG 教师的深层特征反馈机制，但不能把 32 步的优势直接外推给四步模型。

| 优先级 | 工作 | 最值得看的证据 | 建议 |
|---|---|---|---|
| A+ | LIVA | 同预算 GenExam 26.5→41.6；OCR/body captions 分别提升 LongText/人体评分 | 先测 VAE 信息瓶颈，再考虑联合训练 |
| A | InL | Klein Base 4B 同为32步32 NFE，FID 23.20→18.16 | 复现训练期捷径，先诊断四步特征漂移 |

## 01 / LIVA：可读的 latent，可能也更容易生成

**Easier to Read, Easier to Draw: Selectively Shaping Generative Latent Space with Vision-Language Supervision**

2026-12-28 · Shizhan Liu et al. · Z.ai / Tsinghua University / Central Conservatory of Music · [论文](https://arxiv.org/abs/2612.44530) · [作者声明的代码仓库](https://github.com/zai-org/LIVA)（本次访问返回 404，暂未核实公开代码/权重）

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.44530v1/liva_architecture.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.44530v1/liva_architecture.png" alt="将 AE 作为 VLM 的视觉编码器，联合优化语义与重建" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 将 AE 作为 VLM 的视觉编码器，联合优化语义与重建</strong><span>Liu et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.44530">论文</a> · 原站直链</span></figcaption></figure>

### 方法：不是给 DiT 添加一个 OCR reward

<div class="rr-flow"><div class="rr-flow-row"><div>图像 / VQA<br>OCR / caption</div><span class="rr-flow-arrow">→</span><div>AE Encoder<br>共享连续 latent</div><span class="rr-flow-arrow">→</span><div>Decoder 重建<br>LG-SyncBN → LLM</div><span class="rr-flow-arrow">→</span><div>冻结已训 AE<br>训练新 diffusion backbone</div></div><p class="rr-note">根据原文 Fig. 2 重绘。VLM 和 projector 只在 AE 训练阶段使用，不增加后续去噪推理模块。</p></div>

从已有 FLUX.2 VAE（f8c32）初始化；AE、MLP projector、LLM 联合训练。重建监督保留细节，语言 CE 约束语义。LG-SyncBN 前向使用全局统计量，反向保留本卡统计量梯度，抑制统一平移和尺度方向上的梯度，不是简单冻结均值方差。

<div class="rr-math">
\[
\mathcal L_{\mathrm{AE}}=\mathcal L_{1}+\lambda_1\mathcal L_{\mathrm{LPIPS}}+\lambda_2\mathcal L_{\mathrm{CE}},
\qquad
\lambda_1=1,\ \lambda_2=0.1\ \text{(FLUX2-LIVA)}.
\]
</div>

要区分「重建好」和「容易生成」。同一字符或结构变化在两个视觉背景下的潜变量方向是否一致？作者使用以下诊断，要求编辑方向在不同背景、颜色等条件下保持相似。

<div class="rr-math">
\[
\Delta z_b^{s\to s'}=\bar z(x_{s',b})-\bar z(x_{s,b}),\qquad
\mathcal S=\mathbb E\left[\cos(\Delta z_b^{s\to s'},\Delta z_{b'}^{s\to s'})\right].
\]
</div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.44530v1/flux_s_comparison.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.44530v1/flux_s_comparison.png" alt="控制背景后的语义变化方向比较" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · 控制背景后的语义变化方向比较</strong><span>Liu et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.44530">论文</a> · 原站直链</span></figcaption></figure>

这个指标不是文字正确率，也不保证 latent 差异足够大；可结合变化范数及局部重建误差，避免只测方向。

### 实验一：PSNR 变好，不一定生成变好

| AE（均 f8c32） | ImageNet PSNR ↑ | OmniDoc PSNR ↑ | DetailBench PSNR ↑ | GenExam ↑ | 生成平均分 ↑ |
|---|---:|---:|---:|---:|---:|
| FLUX.2 | 34.47 | 27.72 | 34.20 | 26.5 | 65.3 |
| 仅继续重建训练 | 36.69 | 31.43 | 39.06 | 20.8 | 60.1 |
| FLUX2-LIVA | 36.83 | 30.21 | 38.39 | 41.6 | 69.3 |

原文 Table 2，生成侧同为 Qwen3-1.7B Transfusion、256²、70B image tokens；不是原版 FLUX.2 DiT 直接替换 VAE。平均分为五个不同 benchmark 分数的作者平均，+4.0 点（相对约 +6.1%），不能当做生成通过率。

<figure class="rr-chart"><figcaption>GenExam：相同的扩散训练预算（分数 ↑）</figcaption><div class="rr-simplebars"><div><span>FLUX.2</span><i style="--w:26.500%"></i><b>26.5</b></div><div><span>仅重建继续训练</span><i style="--w:20.800%"></i><b>20.8</b></div><div><span>FLUX2-LIVA</span><i style="--w:41.600%"></i><b>41.6</b></div></div><p class="rr-note">原文 Table 2；同 70B image tokens，基于 256² 新训练生成模型。</p></figure>

<figure class="rr-chart"><figcaption>DetailBench：100 张细节密集的重建测试图</figcaption><div class="rr-simplebars"><div><span>密集文字</span><i style="--w:25.000%"></i><b>25</b></div><div><span>小人脸</span><i style="--w:45.000%"></i><b>45</b></div><div><span>学术图表</span><i style="--w:30.000%"></i><b>30</b></div></div><p class="rr-note">原文 §4.1 / Appendix F.1。图片分辨率 0.25–9.4 MP；文字子集 60% 含 CJK，但不是汉字逐字生成评测。</p></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.44530v1/recons_comparison.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.44530v1/recons_comparison.png" alt="重建对比：局部文字、人脸和精细形状" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 8 · 重建对比：局部文字、人脸和精细形状</strong><span>Liu et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.44530">论文</a> · 原站直链</span></figcaption></figure>

另一个同预算（35B image tokens）对照更值得注意：FLUX.2 的 GenEval 74.7，纯重建 66.1，重建加 VFLoss 73.5，LIVA 80.2（Table 3）。这说明语言监督比单纯提高 reconstruction 更有价值，但不能归因于单一因素。

### 实验二：训练数据类型决定提升方向

四个 AE-VLM 训练变体：纯摄影，或 80% 摄影加 20% 专项数据。此后各自训练的 diffusion 模型使用相同数据和设置（256²/70B + 512²/45B）。

| AE-VLM 数据 | GenEval | LongText | OneIG-Portrait | StructT2I |
|---|---:|---:|---:|---:|
| 纯摄影 | 81.8 | 83.7 | 69.3 | 38.0 |
| + OCR | 82.1 | **85.5** | 68.8 | 39.7 |
| + 人体/肢体 caption | **82.9** | 82.7 | **71.5** | 38.3 |
| + Image2SVG | 81.2 | 84.3 | 70.0 | **40.7** |

原文 Table 4。三个对应域最高分分别为 +1.8、+2.2、+2.7 点；人体评分基于 Gemini-4-Argon，不能解读为多手发生率下降 2.2 个百分点。OCR 训练包括中英文文档，而 LongText 未在此表单列中文 CER。域外下降也真实存在；不要假定混合三类监督一定叠加收益。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.44530v1/generation_comparison.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.44530v1/generation_comparison.png" alt="512² 生成示例：视觉质量与文字呈现" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 9 · 512² 生成示例：视觉质量与文字呈现</strong><span>Liu et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.44530">论文</a> · 原站直链</span></figcaption></figure>

**成本与边界**：FLUX2-LIVA AE-VLM 训练消耗 14B image tokens；DCAE 的两阶段 AE 训练在 Table A2 中为 890 H100 GPU 小时，对照长重建+VFLoss 480 小时。不是等总训练成本的即插即用升级。作者已给出仓库链接，但当前公开访问未核实；内部训练集未公开验证。替换已训 DiT 的潜空间会改变特征坐标与归一化，即使张量形状一致，也需验证兼容性，不能直接移植结果。

### 最小实验卡：先定位文字与人体结构的信息瓶颈

| 阶段 | 测试设计（建议，未实测） | 验收 |
|---|---|---|
| CPU/AE 前置 | 48 对固定渲染（96 张）：24 个汉字易混对 × 2 背景；另保留正文长文本、遮挡肢体和小人脸的独立测试图 | 原图→编码→解码，分辨率与缩放固定；逐字错误、笔画/肢体归属、局部 PSNR；模糊不可判单列 |
| AE 消融 | 原始 AE、同数据同预算纯重建、重建+OCR CE、重建+人体 CE；固定初始化与数据分割 | 分别统计重建、语义方向一致性及 latent 范数；报告域外损失 |
| 下游验证 | 训练同结构的小 DiT 对应各自 AE，固定数据/t grid/预算；四步及高步数分开测 | 精确中文 CER、额外手/错属、身份一致性、人像质量；不以 PSNR 单指标决定上线 |

训练前先跑 AE 编解码；若 GT 字形已在编码后丢失，单纯增加生成 reward 不会自动恢复丢失信息。若 AE 重建完好而生成失败，则要区分扩散条件与监督问题。

## 02 / InL：把深层语义反馈给下一步，而不是双跑 CFG

**Eliminating Classifier-Free Guidance in Diffusion Transformers with One Linear Layer**

2026-12-28 · Bocheng Li, Linli Xu · USTC · [论文](https://arxiv.org/abs/2612.44509) · [官方 PyTorch 实现（MIT，原上游各自许可）](https://github.com/bc-li/InL) · [项目页](https://bc-li.github.io/InL/)

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.44509v1/fig2_method.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.44509v1/fig2_method.png" alt="训练期临时捷径与推理期深层反馈" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 训练期临时捷径与推理期深层反馈</strong><span>Li & Xu · 作者原图 · <a href="https://arxiv.org/abs/2612.44509">论文</a> · CC BY 4.0</span></figcaption></figure>

### 方法：训练时保留抵消，推理时去掉抵消

冻结原 DiT；输入层 W(t) 将深层归一化特征投影回 image tokens。直接用 MSE 训练会把输出限制在条件均值附近，因此训练引入两个中后层临时线性分支 D1/D2，使其学习抵消输入层产生的部分更新。推理时移除这两个分支，仅保留输入反馈。不是 CFG teacher distillation，也不是完全无训练。

<div class="rr-math">
\[
h_{k,0}=e(x_{t_k})+\alpha W(t_k)\bar h_{k-1},\qquad
\bar h_{k-1}=\operatorname{LN}(h_{k-1,\ell}),\quad \bar h_0=0 .
\]
</div>

第一步没有历史特征，因此等于原骨干；固定时刻表上的调制参数可以预折叠为矩阵。之后每个去噪步只调用一次 DiT。训练阶段提取当前步特征有额外计算，不能把推理 NFE 当作训练成本。

<figure class="rr-chart"><figcaption>SiT-XL/2 临时捷径消融：FID ↓</figcaption><div class="rr-simplebars"><div><span>训练没有捷径</span><i style="--w:89.667%"></i><b>5.38</b></div><div><span>推理保留捷径</span><i style="--w:81.667%"></i><b>4.90</b></div><div><span>推理半强度</span><i style="--w:37.500%"></i><b>2.25</b></div><div><span>推理移除</span><i style="--w:31.667%"></i><b>1.90</b></div></div><p class="rr-note">原文 Table 4(a)：ImageNet 256²、250-step SDE，不能当成 FLUX 四步实测。</p></figure>

### 结果：无 CFG 相较原无 CFG 改善，仍存在对齐差距

| Klein Base 4B / COCO 512² | 步数 / NFE | 延迟比 | FID ↓ | HPSv2.1 ↑ | GenEval ↑ |
|---|---:|---:|---:|---:|---:|
| CFG 等 NFE | 16 / 32 | 1.00× | 27.65 | 28.00 | — |
| CFG 等步数 | 32 / 64 | 1.97× | 27.09 | 28.26 | 0.748 |
| Unguided | 32 / 32 | 1.00× | 23.20 | 21.20 | 0.390 |
| LoRA r32 | 32 / 32 | 1.34× | 21.56 | 21.47 | 0.351 |
| InL 无捷径训练 α=0.50 | 32 / 32 | 1.02× | 20.16 | 22.48 | 0.397 |
| InL α=0.35 | 32 / 32 | 1.01× | **18.16** | 24.61 | — |
| InL α=0.50 | 16 / 16 | 0.52× | 19.51 | 24.57 | — |
| InL α=0.65 | 32 / 32 | 1.01× | 20.35 | 25.83 | 0.537 |
| 另一个四步蒸馏 checkpoint | 4 / 4 | 0.15× | 30.95 | 29.38 | — |

原文 Table 3。延迟相对 32 步无 CFG；FID 和 GenEval 最优对应不同 α，不应拼成一个模型。InL 比无 CFG 基线改善 GenEval 0.390→0.537，但仍低于 32-step CFG 的 0.748，HPS 也低于四步蒸馏版。该试验不是人像多参考编辑。

<figure class="rr-chart"><figcaption>32 steps / 32 NFE：COCO FID ↓</figcaption><div class="rr-simplebars"><div><span>无 CFG</span><i style="--w:66.286%"></i><b>23.20</b></div><div><span>无捷径 InL α=.50</span><i style="--w:57.600%"></i><b>20.16</b></div><div><span>InL α=.35</span><i style="--w:51.886%"></i><b>18.16</b></div><div><span>InL α=.65</span><i style="--w:58.143%"></i><b>20.35</b></div></div><p class="rr-note">原文 Table 3；相同的去噪步数和 NFE。α=.35 的 FID 最优不等于最佳 prompt 对齐。</p></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.44509v1/fig4_t2i_qual.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.44509v1/fig4_t2i_qual.png" alt="同 seed 无 CFG / InL / CFG 视觉对比与配对偏好" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 同 seed 无 CFG / InL / CFG 视觉对比与配对偏好</strong><span>Li & Xu · 作者原图 · <a href="https://arxiv.org/abs/2612.44509">论文</a> · CC BY 4.0</span></figcaption></figure>

### 开源与可复现性

官方仓库已包含 [FLUX2/sample.py](https://github.com/bc-li/InL/blob/main/FLUX2/sample.py) 与 [FLUX2/models.py](https://github.com/bc-li/InL/blob/main/FLUX2/models.py)。实际源码中采样初始化历史特征为空，Euler 更新后缓存 image-token 特征，默认 32 步、512²，且 InL 要求 cfg_scale=1；脚本参数可调步数，但这并不能证明四步质量。74,321 张 CC12M 照片，训练 6K steps、batch64，作者公布 4 H100 ×2.1 小时；未核实训练后的 InL 权重可直接下载。

### 最小实验卡：四步迁移之前，先测跨步误差

| 对照 | 固定变量 | 指标与通过条件 |
|---|---|---|
| α=0 / 原模型 | 同 checkpoint、起始 latent、真实 t/sigma grid、prompt/参考槽位 | 检查本实现同原流程一致，计实际 NFE |
| 当前步特征 vs 上一步缓存 | 同一批 24 个固定 prompts（文字、单人、多人、普通构图各6）；4步、32步分开诊断 | 各时刻 cosine、相对范数误差、速度预测差；当前步特征分支只用于诊断，计额外部分 forward |
| 无 shortcut / 训练有 shortcut、推理移除 | 初始化、输入投影尺寸、数据和预算相同 | 文字逐字准确率、结构/身份约束、质量盲评、端到端延迟；固定种子，报告退化个例 |

作者测得相邻 250 步 SiT 特征平均 cosine 0.9998（Table 5）；四步时间间隔明显不同，应先实测，不用这一个数替代四步的证据。四步蒸馏模型若本来就只跑一个 CFG-free forward，InL 也没有额外消除 CFG 的空间。

---

**后续观察**：CacheAdapter（[2612.43732](https://arxiv.org/abs/2612.43732)）对缓存误差做轻量特征蒸馏，但主要为 50 步；《A Few Advantage Signs Can Make or Break On-Policy Distillation》（[2612.44503](https://arxiv.org/abs/2612.44503)）讨论语言模型 OPD 的关键符号冲突，值得进一步核查其梯度对照，暂不把 LLM 实验等同于图像 ART。

[返回每日论文精选](/blog/research/)
