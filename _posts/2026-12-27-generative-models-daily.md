---
layout: research_classic
title: "生成模型日报 12.27 · 四步无 VAE 渲染、视频文字 NFT 与种子早筛"
date: 2026-12-27 08:00:00 +0800
categories: [每日论文精选]
tags: [DiT, 视频生成, 图像编辑, 少步蒸馏, 强化学习, DiffusionNFT, 中文文字, VLM Judge]
description: "三项精选：PixRenderer 分离形状条件与外观，VidScribe v4 新增在线 DiffusionNFT，四步 FLUX 的种子预筛与共形校准。"
research_date: "2026-12-27"
cover_figure:
  url: "https://arxiv.org/html/2612.41443v1/method.png"
  number: "Fig. 1"
  label: "结构条件缓存与隐藏状态像素解码"
  author: "Guian Fang et al."
  paper: "https://arxiv.org/abs/2612.41443"
  license: remote
---

> **本期判断**：优先 PixRenderer 的条件分离和 decoder 设计。四步扩散后，编解码的相对开销与条件的角色冲突都会被放大。VidScribe 的新版本则证明细粒度文字指标可以作为训练信号，但不能用一个总分掩盖空间控制退化。第三篇更适合做低成本离线评估，而非立即改变 RL 采样分布。

| 优先级 | 工作 | 关键证据 | 借鉴方向 |
|---|---|---|---|
| A | PixRenderer | 同骨干 4.30→2.06 s/chunk；WorldDraft Overall 同为 60.38 | 条件角色、结构缓存、末层特征解码 |
| A | VidScribe v4 | 5B NFT 文字内容 +23.3 pp，外观稳定 +30.0 pp；位置 −6.7 pp | 独立字形/文本/空间奖励与诊断 |
| B+ | Conformal Seed Selection | 四步 Schnell，10 seed 中 top-3 命中 96.7%，平均完成 2.31 个 | 判断何时值得继续采样 |

## 01 / PixRenderer：把结构、外观与像素重建解耦

**PixRenderer: VAE-Free Streaming Generative Reference Rendering**

2026-12-24 · Guian Fang et al. · NUS / LIGHTSPEED / CUHK(SZ) / SLAI / HKUST(GZ) · [原文](https://arxiv.org/abs/2612.41443) · [代码](https://github.com/Enderfga/PixRenderer) · [模型](https://huggingface.co/Enderfga/PixRenderer) · [项目](https://enderfga.cn/PixRenderer)

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41443v1/method.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41443v1/method.png" alt="结构编码、四步因果 DiT、末层特征读出" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 1 · 结构编码、四步因果 DiT、末层特征读出</strong><span>Fang et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.41443">论文</a> · 原站直链</span></figcaption></figure>

### 核心方法

基于 Wan2.2-TI2V-5B，将运动/布局的结构视频与外观图分成两种条件，而不是用一个 VAE 同时编码两者。5.47M 小型因果结构 encoder 在彩色参考上使用随机换色训练，削弱对参考颜色的复制；灰度深度与线稿不做同样换色。结构强度不需要为每个数值重新训练模型。

<div class="rr-math">
\[
\tilde z_S=\alpha z_S+(1-\alpha)\epsilon_S,\quad
t_S=1000(1-\alpha),\quad \alpha\in[0.25,1].
\]
</div>

这不是普通的推理时 CFG 调整：学生接受带噪结构与显式 timestep，teacher 始终读干净结构，按 <span class="rr-math-inline" markdown="0">&#92;(&#92;alpha&#92;)</span> 缩放结构 CFG 再训练学生。角色 embedding 区分外观参考（自由生成）与真正的首帧（续写）。结构/外观 token 不读取正在变化的目标 token，因此可一次编码、每个 chunk 缓存 K/V 并在四步中复用。

<div class="rr-flow"><div class="rr-flow-row"><div>结构序列<br>换色训练 / α</div><span class="rr-flow-arrow">→</span><div>结构与外观<br>角色 + EchoRoPE</div><span class="rr-flow-arrow">→</span><div>4-step DiT<br>一次条件 K/V</div><span class="rr-flow-arrow">→</span><div>末层 hidden<br>26.7M 像素 decoder</div></div><p class="rr-note">机制概括；实际训练仍需原 3D VAE，推理才省去 VAE。</p></div>

最后一步取冻结 DiT 输出投影前的高维 hidden state，而非仅取 48 channel 压缩 latent。二维卷积跨 patch 融合，加上一帧缓存、估计光流和门控，直接生成 RGB。监督对象是相同轨迹的旧 VAE 解码结果，不是未经对齐的 GT；否则纹理随机性可能造成均值模糊。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41443v1/qual_decoding.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41443v1/qual_decoding.png" alt="同一轨迹上的 720p 解码视觉对照" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · 同一轨迹上的 720p 解码视觉对照</strong><span>Fang et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.41443">论文</a> · 原站直链</span></figcaption></figure>

### 对照：质量和成本必须一起看

<figure class="rr-chart"><figcaption>单 GPU 每个 12 帧 chunk 延迟（秒，低为好）</figcaption><div class="rr-simplebars"><div><span>3D-VAE 对照</span><i style="--w:86.00%"></i><b>4.30 s</b></div><div><span>PixRenderer</span><i style="--w:41.20%"></i><b>2.06 s</b></div></div><p class="rr-note">论文 §5.2，1280×704、BF16、四步；同 backbone / 数据 / 蒸馏阶段，但输入与输出模块均不同。</p></figure>

| 5B 四步因果模型 | 3D VAE 对照 | PixRenderer |
|---|---:|---:|
| Chunk 延迟（s） | 4.30 | 2.06 |
| 响应延迟（s） | 3.94 | 1.71 |
| 峰值内存（GiB） | 39 | 21 |
| WorldDraft Overall ↑ | 60.38 | 60.38 |
| World preservation ↑ | 61.32 | 60.22 |
| 渲染保真 ↑ | 64.08 | 63.84 |
| 颜色泄漏 ↓ | 44.50 | 38.96 |

WorldDraft 432 例，数据来自 Table 1、Fig. 2、§5.2；总体相同不意味着每个维度相同。作者的 25.65 FPS 是两张工作站 GPU 的流水线，README 明确该双 GPU 8-bit engine 尚未发布。26.7M decoder 的 25.7× 仅是 52 条相同轨迹上的 decoder 对照，不是端到端。

### 身材/几何：对比冲突条件，而不是只看漂亮样例

<figure class="rr-chart"><figcaption>256 条身材冲突视频的 Head-Body Error（低为好）</figcaption><div class="rr-simplebars"><div><span>EdenLive 5B</span><i style="--w:93.05%"></i><b>.1861</b></div><div><span>3D-VAE 对照</span><i style="--w:38.20%"></i><b>.0764</b></div><div><span>PixRenderer</span><i style="--w:36.65%"></i><b>.0733</b></div></div><p class="rr-note">Table 3；三者均为 streaming 因果四步。头身比误差不是腰围、体重或全身形态的完整度量。</p></figure>

| 同一冲突 suite | Head-body error ↓ | Identity sim ↑ | Person det ↑ | Limb corr ↑ |
|---|---:|---:|---:|---:|
| EdenLive 5B | .1861 | .8171 | .8915 | .5370 |
| 3D-VAE 对照 | .0764 | .8845 | .9539 | .7348 |
| PixRenderer | .0733 | .8809 | .9558 | .7248 |

与外部 EdenLive 对比很强，但与同骨干对照，头身比只微降 .0031，身份和肢体相关指标反而略低。不能把全部改进归因于无 VAE 或保证每种身材。

**开放情况**：代码仓库含训练脚本/配置、评估和推理；模型卡列出了 streaming/offline 权重及中间训练 checkpoint，Apache-2.0；仅约半训练片段在 SolarRenderer 数据集公开，部分源训练数据有非商业/不可再分发条款。单卡推理 README 标称 24 GB，未独立实测。

### 最小复验

| 阶段 | 固定 | 改动 | 判据 |
|---|---|---|---|
| 结构角色 | 相同人/物体外观、seed、checkpoint、输出 4 步 | 两种几何冲突参考 × α=0.25/0.5/1 | 结构轨迹跟从、外观泄漏、头身比、可见轮廓分开评估 |
| 颜色 | 相同几何与 prompt | 只交换结构图颜色 | 角色外观颜色不得跟随无语义的结构颜色 |
| Decoder | 同一批冻结末层特征与 latent | VAE vs 隐藏状态读出 | PSNR/LPIPS、细字、小边缘、相邻帧 warp error、端到端峰值内存 |

先用合成形状、衣服轮廓及固定视角测试，不把看不见的身体比例当成可测真值。无 VAE 读出需要训练，不能当作任意已有 DiT 的即插即用优化。

## 02 / VidScribe v4：在线 NFT 将文字诊断变成训练信号

**Beyond Legibility: Benchmarking Visual Text Rendering and In-Place Editing in Unified Video Generation**

2026-12-24 v4（初版 09-29） · Ziying Zhang et al. · Alibaba Cloud / Fudan · [v4 原文](https://arxiv.org/abs/2609.36598v4) · [数据](https://huggingface.co/datasets/Vicky0720/VidScribe)

不是把旧 Benchmark 当成新论文：v4 值得重新读的是新增在线 DiffusionNFT 的两种 Wan 模型实验。四种任务分开测：从文本生成、从图参考转移文字、首帧文字随运动保留、局部视频文字编辑。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2609.36598v4/eval_fw.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2609.36598v4/eval_fw.png" alt="OCR / tracking 后按证据类型路由评估" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · OCR / tracking 后按证据类型路由评估</strong><span>Zhang et al. · 作者原图 · <a href="https://arxiv.org/abs/2609.36598v4">论文</a> · 原站直链</span></figcaption></figure>

### 评价拆分比单一 OCR 更有价值

| 指标组 | 具体信号 | 容易遗漏的失败 |
|---|---|---|
| A 内容与字形 | A1 内容；A2 笔画结构检查 | OCR 识别成功但字形错误 |
| B 时序 | B1 字符稳定（受 A1 约束）；B2 流对齐后的外观 | 稳定地产生错字 |
| C 指令属性 | C1 颜色、C2 字重、C3 字体、C4 载体、C5 3×3 位置、C6 层级 | 字对、位置错 |
| D 非文字 | D1 遮除文字区域的背景一致性 | 改字顺便改了背景 |
| E 编辑专项 | E1 旧字残留、E2 非目标原文字保留 | 擦掉所有字也能得高分的假象 |

<figure class="rr-chart"><figcaption>HF 实际发布量（按任务，公开 / 完整基准）</figcaption><div class="rr-simplebars"><div><span>T2V</span><i style="--w:50.00%"></i><b>125/250</b></div><div><span>R2V</span><i style="--w:50.36%"></i><b>70/139</b></div><div><span>I2V</span><i style="--w:50.22%"></i><b>115/229</b></div><div><span>V2V</span><i style="--w:50.27%"></i><b>93/185</b></div></div><p class="rr-note">HF 数据卡：403/803 实际公开，另有 7 个商业模型在公开半集上的 2,821 个生成视频。样本总量与全量论文分数不要混用。</p></figure>

### v4：DPO vs DiffusionNFT

额外构造 1,000 条训练 prompts，和 benchmark 分离。DPO 使用冻结 5B 每 prompt 8 个离线候选的最高/最低分构成偏好对；NFT 用 Overall 奖励进行在线优化，组大小 32、batch 256、40 epoch。两种训练预算不同，不是同算力算法胜负。

<figure class="rr-chart"><figcaption>5B NFT 后的核心改善（百分点）</figcaption><div class="rr-simplebars"><div><span>A1 内容</span><i style="--w:66.57%"></i><b>+23.3</b></div><div><span>A2 字形</span><i style="--w:60.86%"></i><b>+21.3</b></div><div><span>B1 内容稳定</span><i style="--w:69.71%"></i><b>+24.4</b></div><div><span>B2 外观稳定</span><i style="--w:85.71%"></i><b>+30.0</b></div></div><p class="rr-note">Table 4，held-out T2V，四项为增量。后续完整表包含退化的空间指标。</p></figure>

| 指标 | Wan2.2 5B base | DPO Δ (pp) | NFT Δ (pp) | Wan2.1 14B NFT Δ (pp) |
|---|---:|---:|---:|---:|
| A1 内容 | 16.8 | +4.2 | +23.3 | +19.5 |
| A2 字形 | 21.9 | +5.0 | +21.3 | +24.9 |
| B1 内容稳定 | 14.5 | +3.9 | +24.4 | +19.1 |
| B2 外观稳定 | 51.2 | +0.1 | +30.0 | +13.1 |
| C1 颜色 | 51.7 | −2.0 | +7.8 | +6.5 |
| C2 字重 | 50.7 | +0.2 | +3.9 | +6.5 |
| C3 字体风格 | 27.6 | −1.7 | +0.9 | +17.0 |
| C4 载体 | 44.0 | +4.0 | −3.9 | −2.4 |
| C5 空间位置 | 41.2 | +4.6 | −6.7 | +4.1 |
| C6 层级 | 54.0 | +9.3 | +6.8 | +0.5 |
| D1 背景 | 86.6 | +1.0 | +6.1 | +3.6 |

11 分量等权平均改善约 +10.4 / +10.2 pp，**并非 group-balanced Overall 的差值**。5B 的 C4/C5 退化是制定奖励闸门最直接的理由：总分上升不能替代各约束不退化。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2609.36598v4/main_rl.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2609.36598v4/main_rl.png" alt="14B 原模型与 NFT 后的长串字形定性对照" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 6 · 14B 原模型与 NFT 后的长串字形定性对照</strong><span>Zhang et al. · 作者原图 · <a href="https://arxiv.org/abs/2609.36598v4">论文</a> · 原站直链</span></figcaption></figure>

### 局部编辑：不要用残留单指标验收

| V2V 模型 | 旧字残留 E1 ↓ | 区外文字保留 E2 ↑ |
|---|---:|---:|
| PixVerse V6 | 18.6% | 33.1% |
| Wan 3.0 | 19.5% | 69.5% |

来自 Table 2，同一 benchmark，低残留不代表稳定保留区外文字。A1 也会规范化全半角、忽略空格，并用跨帧共识，不等价于每帧逐字严格匹配；C5 是粗网格定位，不是像素级对齐。数据集混合中英文，不能把 T2V 汇总表现当成严格中文 CER。报告了独立的专家评价一致性，但未见独立 NFT 后人评对照或等算力消融；训练代码与 NFT 权重尚未核实公开。

### 最小复验：先冻结候选池审计奖励

| 固定测试分层 | 正例 | 必须失败的反例 |
|---|---|---|
| 内容 / 字形 | 两种近形汉字均正确 | OCR 能读出但缺笔、错笔 |
| 区域绑定 | 两个 slot 文字各自正确 | 字符集合相同但两个位置互换 |
| 编辑隔离 | 目标旧字消失，周边原字保留 | 只擦除全部文字 / 区内仍保留旧字 |
| 视频稳定 | 文字随载体运动仍逐帧正确 | 一帧正确后持续错字 / 缺帧 |

先由独立人审确定可见真值；不清晰样本标记不可判。固定同一池及输出分辨率，比较单 OCR、拆分评分、拆分评分加关键属性否决；衡量错误样本误通过率及正确样本误拒率。确认评分改善后再进行匹配 rollout 数/训练预算的 RL 对照。

## 03 / 少步推理：第一步能否判断哪个 seed 值得继续？

**Efficient Filtering and Selection of Text-to-Image Diffusion Outputs with Conformal Guarantees**

2026-12-24 · Yahav Cohen, Tom Tirer · Bar-Ilan University · [原文](https://arxiv.org/abs/2612.41004) · [全文](https://arxiv.org/html/2612.41004v1)

### 预测与决策分开

先从第一步预测 clean image，使用图文表示及早期评分训练两层 256 隐藏单元 MLP，预测最终分数对早期分数的残差；20,000 条开发轨迹中 16k 训练、4k 验证。固定预测器后，另用全量完整 seed pool 校准。该方法不要求改 DiT 内部 attention。

<div class="rr-flow"><div class="rr-flow-row"><div>同 prompt 10 seeds<br>先走 1/4</div><span class="rr-flow-arrow">→</span><div>预测 clean x0<br>VAE + 图文特征</div><span class="rr-flow-arrow">→</span><div>冻结评分器<br>校准候选阈值</div><span class="rr-flow-arrow">→</span><div>少量 seed 完成<br>最终评分取最大</div></div><p class="rr-note">方法重绘；第一步 VAE 解码、embedding 及 scoring 仍有开销。</p></div>

定义 <span class="rr-math-inline" markdown="0">&#92;(T_K(X)&#92;)</span> 为一个 prompt 候选池中真实最终分数前 K 的集合，<span class="rr-math-inline" markdown="0">&#92;(S_&#92;gamma(X)&#92;)</span> 是随阈值扩大的 shortlist，校准在相互独立的完整候选池中避免把前 K 全部剪掉：

<div class="rr-math">
\[
\ell(\gamma;X)=\mathbb 1[S_\gamma(X)\cap T_K(X)=\varnothing],\qquad
\frac{\sum_{j=1}^{n}\ell(\gamma;X_j)+1}{n+1}\leq\alpha.
\]
</div>

保证针对可交换的校准池与新候选池、独立固定的预测器，且是边际覆盖率。并不保证每个 prompt 有合格图像，也不是生成质量的绝对下界。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41004v1/dev1.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41004v1/dev1.png" alt="FLUX.1-dev 的短名单示例（Fig. 5 一部分，5/25 步）" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 5 · FLUX.1-dev 的短名单示例（Fig. 5 一部分，5/25 步）</strong><span>Cohen & Tirer · 作者原图 · <a href="https://arxiv.org/abs/2612.41004">论文</a> · 原站直链</span></figcaption></figure>

### 关注四步实验的公平口径

<figure class="rr-chart"><figcaption>FLUX.1-schnell：10 个 seed 中 top-1 命中率</figcaption><div class="rr-simplebars"><div><span>Diffusion Probe</span><i style="--w:11.30%"></i><b>11.3%</b></div><div><span>学习评分</span><i style="--w:53.30%"></i><b>53.3%</b></div><div><span>全量 Oracle</span><i style="--w:100.00%"></i><b>100%</b></div></div><p class="rr-note">Table 3，ImageReward、1,000 prompts、都先预览十个；前两项均只完成一个，省 67.5% 去噪步数。</p></figure>

| Top-3 of 10，α=.05 | 命中率 | 均值完成 seed | 步数节省 |
|---|---:|---:|---:|
| Diffusion Probe + CRC | 94.2% | 5.999 | 30.0% |
| Ours + CRC | 96.7% | 2.310 | 57.7% |
| 全量 Oracle | 100% | 10 | 0% |

Table 3 同为 FLUX.1-schnell、1/4 预览、1,000 个 COCO captions、ImageReward。对照 Table 5，Schnell 原始早图 ImageReward 的 Spearman 已是 .9494，学习后 .9509；所以应优先确认简单 score 基线，而非默认必须训练 MLP。

### 预算对照：不只和全部 10 个都跑完相比

均匀随机取 k 个完整 seed，若固定 pool 中恰有 3 个 top-3，则：

<div class="rr-math">
\[
P(\text{hit})=1-\frac{\binom{7}{k}}{\binom{10}{k}},
\qquad C_{\rm random}=4k,\quad C_{\rm early}=10+3m.
\]
</div>

| 策略 | top-3 命中 | 去噪调用单位 |
|---|---:|---:|
| 随机取 3 | 70.83%（计算） | 12 |
| 随机取 4 | 83.33%（计算） | 16 |
| 随机取 5 | 91.67%（计算） | 20 |
| 随机取 6 | 96.67%（计算） | 24 |
| 论文 CRC | 96.7%（实测） | 16.93（由 2.31 推算） |

随机列是组合数学基线，不是论文实测。在近似相等 96.7% 命中目标时，16.93 相对 24 约省 29.5% 去噪调用单位；相比随便跑四个反而多 .93 单位，但命中率更高。VAE、评估器、batch 利用率、CUDA 同步和等待时间不计在内，必须实测端到端成本；论文最高 39.9% wall-clock 节省来自另一个跨 prompt 筛图实验。

### 最小复验

先做离线 shadow：保存生成器第一步状态，所有 seed 仍完整生成，按独立人工/结构/文本最终标记划分训练、校准、测试 pools（按 prompt 切分）。同池测试早图分数、冻结 MLP、随机固定预算及完整 Oracle；分别统计无合格候选、存在合格但早筛剪光、保留合格但最终排序错。评价 shortlist 覆盖、联合条件通过率、每个合格输出的端到端时延，并按任务分层。现有论文没有四步多参考编辑的证据，也未核实代码开源；在改变模型、数据分布、评分器或采样规则后，需重新校准。暂不用于训练组采样剪枝。

## 本期行动顺序

| 顺序 | 值得先验证 | 理由 |
|---|---|---|
| 1 | 结构条件 vs 外观条件冲突测试 | PixRenderer 有同 backbone 对照和公开代码，能明确分离形状与染色泄漏 |
| 2 | 固定候选池细粒度文字裁判 | VidScribe v4 的分量退化暴露了总分优化的风险；无需先做大训练 |
| 3 | 四步第一步 early-score / random / CRC 对照 | 先验证候选排序和实际成本，避免把相对 top-K 当成绝对质量 |

本文仅使用公开论文/项目数据，图表为原文实测数字重绘，原论文图为作者站点直链；实验卡为建议，非独立复现结果。
