---
layout: research_classic
title: "生成模型日报 12.31 · 精确空间控制与局部反事实训练，ART 150 步更新"
date: 2026-12-31 08:00:00 +0800
categories: [每日论文精选]
tags: [DiT, 图像编辑, 结构控制, 强化学习, 视频生成, DiffusionART]
paper_keywords: ["PreciseGen 2612.47191", "Frame-of-Reference Collapse 2612.47005", "FoR-Bench", "DiffusionART verl-omni PR 1106"]
research_topics: [图像编辑, DiT, 强化学习, 视频生成]
description: "PreciseGen：空间编辑 IoU 0.176→0.826；FoR：同4,000步追加训练 Strict 49.35%→62.00%；ART：96个未见提示词的150步公开复测与合并。"
research_date: "2026-12-31"
archive_takeaways:
  - paper: "PreciseGen"
    note: "区域注意力与边界 RoPE 执行对象级布局；空间编辑 IoU 0.176→0.826，公开代码为独立复现。"
  - paper: "FoR-Bench"
    note: "同图同噪声对比左右方向词；局部高噪声反事实令同4千步 Strict 49.35%→62.00%，非四步验证。"
  - paper: "DiffusionART #1106"
    note: "LTX-2.3 recipe 合并；96条未见提示词 30→150步 combined 13.55→14.79，并非少步部署实测。"
cover_figure:
  url: "https://arxiv.org/html/2612.47191v1/method1.png"
  number: "Fig. 3"
  label: "对象级计划与区域注意力执行"
  author: "Yawen Luo et al."
  paper: "https://arxiv.org/abs/2612.47191"
  license: remote
---

> **本期判断**：图像模型读懂空间关系不等于能画对。PreciseGen 把对象级规划真正注入注意力，FoR 用同图同噪声反事实放大空间词监督。两条路线分别解决条件执行和训练信号。附 ART 上游合并的150步实测更新，不把它当作6/8步 video RL 的证明。

| 优先级 | 工作 | 关键对照 | 建议 |
|---|---|---|---|
| A+ | PreciseGen | 同计划设置 bbox MAE 125.46→6.69 px | 比较文本扩写、路由、边界 RoPE |
| A | FoR | 同追加4,000步 Strict 49.35→62.00% | 先诊断方向词信号及局部噪声区间 |
| 工程更新 | ART #1106 | 同96条未见提示词，30→150步 13.55→14.79 | 审查逐提示词退化，不只看总分 |

## 01 / PreciseGen：从「看懂位置」到「生成位置」

**PreciseGen: Enabling Precise Image Generation and Editing in Unified Multimodal Models**

2026-12-29 · Yawen Luo et al. · CUHK / Adobe Research / CPII · [论文](https://arxiv.org/abs/2612.47191) · [项目](https://luo0207.github.io/PreciseGen/) · [代码](https://github.com/luo0207/PreciseGen) · [权重](https://huggingface.co/yawenluo/PreciseGen) · [数据](https://huggingface.co/datasets/yawenluo/PreciseGen360K)

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.47191v1/method1.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.47191v1/method1.png" alt="对象级计划、源框与目标框、区域路由" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 对象级计划、源框与目标框、区域路由</strong><span>Luo et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.47191">来源</a> · 原站直链</span></figcaption></figure>

### 两级注入：先解决对象，再解决边界

<div class="rr-flow"><div class="rr-flow-row"><div>源图 + 指令</div><span class="rr-flow-arrow">→</span><div>理解分支<br>每个对象的源/目标框和描述</div><span class="rr-flow-arrow">→</span><div>区域路由<br>局部文本绑定</div><span class="rr-flow-arrow">→</span><div>边界 RoPE<br>连续坐标</div><span class="rr-flow-arrow">→</span><div>生成分支</div></div><p class="rr-note">按 Fig. 3–4 重绘。全局 instruction 对所有图像 token 可见；对象 caption 只对对应框内 token 可见。不能保证局部属性永不通过图像 token 间接传播。</p></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.47191v1/method_rope.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.47191v1/method_rope.png" alt="框边缘穿过一个 patch 时，调整对象描述注意力的 RoPE 坐标" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · 框边缘穿过一个 patch 时，调整对象描述注意力的 RoPE 坐标</strong><span>Luo et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.47191">来源</a> · 原站直链</span></figcaption></figure>

边界 token 对本对象 caption 使用沿框边界吸附的坐标；和其它视觉 token / 全局文本交互时保持原坐标。没有新增可训练控制模块，但论文**训练了生成分支**（SenseNova-U1 MoT、32 A100、3,000 steps），不是免训练外挂。

<div class="rr-math">
\[
q_u=R(p_u)\bar q_u,\quad \tilde q_u=R(\tilde p_u)\bar q_u,\qquad
S_{uv}=\begin{cases}\tilde q_u^\top k_v/\sqrt d & u\in\partial\mathcal V_i,\ v\in C_i\\q_u^\top k_v/\sqrt d&\text{otherwise.}\end{cases}
\]
</div>

### 相同计划，不同执行机制

<div class="rr-chart"><h3>COCO-MIG · 框坐标平均绝对误差 MAE（px，越低越好）</h3><div class="rr-simplebars"><div><span>仅作为文本</span><i style="--w:96.508%"></i><b>125.46</b></div><div><span>特殊文本 token</span><i style="--w:87.169%"></i><b>113.32</b></div><div><span>注意力加权</span><i style="--w:53.700%"></i><b>69.81</b></div><div><span>区域路由</span><i style="--w:22.085%"></i><b>28.71</b></div><div><span>路由 + 特殊 token</span><i style="--w:21.492%"></i><b>27.94</b></div><div><span>路由 + 边界 RoPE</span><i style="--w:5.146%"></i><b>6.69</b></div></div><p class="rr-note">原始数据重绘：Table 6，同计划与对照设置；检测及实例匹配用 GPT 模型，误差不是像素级分割精度。</p></div>

| 注入机制（Table 6） | COCO-MIG SR ↑ | mIoU ↑ | SpatialEdit IoU ↑ | Object Consistency ↑ |
|---|---:|---:|---:|---:|
| 纯文本 | 31.13% | 62.50% | .182 | .431 |
| 区域路由 | 46.12% | 74.99% | .713 | .581 |
| 路由 + 特殊 token | 47.38% | 74.70% | .719 | .593 |
| 路由 + 边界 RoPE | **53.12%** | **82.48%** | **.826** | **.647** |

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.47191v1/editing_case.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.47191v1/editing_case.png" alt="局部缩放、移动与指代删除的可视化对照" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 7 · 局部缩放、移动与指代删除的可视化对照</strong><span>Luo et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.47191">来源</a> · 原站直链</span></figcaption></figure>

Table 3 独立模型对照：SenseNova-U1-8B 空间编辑 IoU .176→.826；BAGEL .039→.713。对 RefEdit Hard Overall，SenseNova 5.93→7.52。通用 ImgEdit 平均 3.92→4.16，仍低于 Qwen-Image-Edit 4.42，因此不是全能力领先。

### 公共复现材料：不是原始论文训练包

<div class="rr-chart"><h3>公开数据卡：360,119 条样本分布</h3><div class="rr-simplebars"><div><span>多实例生成</span><i style="--w:30.118%"></i><b>108,459</b></div><div><span>局部语义编辑</span><i style="--w:56.510%"></i><b>203,502</b></div><div><span>空间编辑</span><i style="--w:1.835%"></i><b>6,609</b></div><div><span>通用生成</span><i style="--w:11.538%"></i><b>41,549</b></div></div><p class="rr-note">原始发布数据卡重绘；四类互斥。论文为约108K/203K/11K/38K；公开空间编辑只有6,609对，其他类别也有差异。</p></div>

- Apache-2.0 [仓库](https://github.com/luo0207/PreciseGen) 已有训练、推理与测试脚本；README 明确这是作者**独立复现**，非 Adobe 官方原始实现，精确复现还缺部分数据与采样权重。模型卡标注 BF16 18B；仓库 demo 为50步、CFG 2.5，未执行模型推理。
- [数据卡](https://huggingface.co/datasets/yawenluo/PreciseGen360K) 标注的空间编辑图像对随包发布，其它图像需要从上游恢复；数据浏览器当前有解析错误，不意味着 ZIP 文件均不可用。

**最小实验卡**：固定公开模型、同192个成对输出（24条双/多人或小目标指令 ×2 seed ×4组），比较原始指令、同计划文本、区域路由、区域路由+边界 RoPE；给定相同可靠人工框，先隔离执行误差。记录实例正确率、框 MAE、错绑定、背景变化及延迟；含重叠框/遮挡、边界跨 token 的独立切片。只有相对路由基线框误差下降且身份/背景不退化，才进入少步适配。SenseNova 的 patch token 与 latent DiT 并不等价。

## 02 / FoR：左右词不是全局重建损失能学好的

**Frame-of-Reference Collapse: FoR-Aware Text-to-Image Generation via Frame-Decoupled Contrastive Caption Optimization**

2026-12-29 · Juncheng Zhou et al. · 南开 / 复旦 / 上交 / 华东师大等 · [论文](https://arxiv.org/abs/2612.47005)（代码、模型、benchmark 声明将公开，当前未核实可运行发布）

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.47005v1/overview.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.47005v1/overview.png" alt="几何数据筛选、坐标系解耦反事实和双语评估" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 几何数据筛选、坐标系解耦反事实和双语评估</strong><span>Zhou et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.47005">来源</a> · 原站直链</span></figcaption></figure>

正面人像的解剖学左侧通常在图像右侧。数据与评价分别借助关键点、朝向、深度和局部 VLM 证据判断；对实际生成朝向的正确性与位置绑定分开计分。FoR-Bench 1,000个中英 prompt，各4个固定 seed；640个人体绑定、360个朝向物体空间关系。Strict 要求所有条件通过，Position 是约束级得分，Collapse 是自身/画面坐标冲突题中的错误率，不是同一分母。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.47005v1/probe.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.47005v1/probe.png" alt="固定图像、噪声和时间步，仅反转方向词后的去噪差值" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 固定图像、噪声和时间步，仅反转方向词后的去噪差值</strong><span>Zhou et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.47005">来源</a> · 原站直链</span></figcaption></figure>

745张 COCO 图（600正面、145背面），固定图、噪声与 timestep，只交换左右方向。全局相对误差变化绝对值约0.3–0.6%，局部在高噪声窗约1–1.5%；注意这是损失敏感性而非因果损失分解，方向正确的 signed gap 还更小。高噪声窗对应该文调度 <span class="rr-math-inline" markdown="0">&#92;(&#92;sigma&#92;in[0.65,0.93]&#92;)</span>，不能直接复制离散索引到其它 scheduler。

### 训练：保持原方向，同时推离错误方向

分别构造人体/物体自身坐标负 caption 和相机坐标负 caption；前者只关注目标区域及对应另一侧，后者使用全图。保持其余描述、图像和加噪完全一致。

<div class="rr-math">
\[
a=\mathcal L_M(x_t,c^+),\quad b=\mathcal L_M(x_t,c^-),\qquad
\Delta_M=(b-a)/\operatorname{sg}[a],\quad
\mathcal L_{\rm margin}=\tau\log\big(1+\exp((m-\Delta_M)/\tau)\big).
\]
</div>
<div class="rr-math">
\[
\mathcal L=\mathcal L_{\rm SFT}+\lambda(\mathcal L_{\rm intr}+\mathcal L_{\rm cam}),\quad
m=\tau=0.01,\quad\lambda=0.1.
\]
</div>

顺序反传通过先计算并 detach 公共权重、分别反传正/负 caption，避免同时保存两份计算图；仍需额外 forward，不是免费。原文32 GPU 全参 DiT：Continued SFT .98s/step，contrastive 5.00s/step，峰值显存 +8.7%；其 DPO-style 对照 5.67–6.58s/step、+36.5% 显存。

<div class="rr-chart"><h3>FoR-Bench Strict（%，越高越好）· 相同 SFT checkpoint 后均追加4,000步</h3><div class="rr-simplebars"><div><span>Continued SFT</span><i style="--w:49.350%"></i><b>49.35</b></div><div><span>全时间窗</span><i style="--w:55.500%"></i><b>55.5</b></div><div><span>DPO-style</span><i style="--w:59.380%"></i><b>59.38</b></div><div><span>联合翻转负例</span><i style="--w:60.580%"></i><b>60.58</b></div><div><span>完整方法</span><i style="--w:62.000%"></i><b>62.00</b></div></div><p class="rr-note">Table 3 原始数据重绘：同更新步数，不是同 GPU 小时；DPO-style 是作者匹配负例的实现，并非复刻所有 Diffusion-DPO 方法。</p></div>

| Table 1/3 | Strict ↑ | Position ↑ | Collapse ↓ | Aesthetic ↑ |
|---|---:|---:|---:|---:|
| Qwen-Image-2512 | 31.88% | 46.39% | 54.77% | 6.3475 |
| 初始 SFT | 44.77% | 56.28% | 44.46% | 6.3252 |
| Continued SFT | 49.35% | 61.75% | 36.74% | 6.3499 |
| 完整方法 | 62.00% | 74.05% | 18.50% | 6.3304 |

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.47005v1/comparison.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.47005v1/comparison.png" alt="相同文本提示下的人体绑定与外部空间关系示例" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · 相同文本提示下的人体绑定与外部空间关系示例</strong><span>Zhou et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.47005">来源</a> · 原站直链</span></figcaption></figure>

中文 prompt Strict：38.70→56.30%，不是中文字符生成准确率。GenEval Overall 73.05→72.09（相对 base）；外部空间题 Collapse 仍60.08%，说明不是彻底解决。训练为连续 flow matching DiT 的 SFT/反事实追加，并非少步模型的 RL/ART 结果。

**最小实验卡**：先用24张有人工左右标注的公开图，正面/背面各12张，Caption 正负最小对，固定图、latent、seed、scheduler，四个实际部署 sigma 分别输出全图/双侧区域的 signed gap 与绝对 gap（每张2噪声×4 sigma×2 caption=384次单步 forward）。需看到在真实区域与正确方向上正 gap 稳定才训练；对称物/不可见部位独立标为不可判。若做训练比较，同预算的继续 SFT、局部高噪声反事实及全局/全时间反事实，独立测试左右、遮挡、结构完整性和质量，不把原文 time index 硬套到4步网格。

## 03 / 工程更新：DiffusionART LTX-2.3 已合并，150步不等于收敛

2026-12-30 · [PR #1106](https://github.com/verl-project/verl-omni/pull/1106#issuecomment-8178478028) · [合并 commit](https://github.com/verl-project/verl-omni/commit/1dbb2b8a003680bd0363c14f09d1f74fd79d5d58) · [原始逐提示词 CSV](https://github.com/KeWang0622/verl-omni/blob/5ad5ea6ec4517350a77225e8741927033ddf0132/heldout96_scores.csv)

<figure class="paper-figure remote-paper-figure"><a href="https://raw.githubusercontent.com/KeWang0622/verl-omni/5ad5ea6ec4517350a77225e8741927033ddf0132/ltx2_diffusionart_heldout150.png" target="_blank" rel="noopener"><img src="https://raw.githubusercontent.com/KeWang0622/verl-omni/5ad5ea6ec4517350a77225e8741927033ddf0132/ltx2_diffusionart_heldout150.png" alt="96条未见提示词的各 reward 随训练更新步数变化" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>作者更新图 · 96条未见提示词的各 reward 随训练更新步数变化</strong><span>Ke Wang · 作者原图 · <a href="https://github.com/verl-project/verl-omni/pull/1106#issuecomment-8178478028">来源</a> · 原站直链</span></figcaption></figure>

<div class="rr-chart"><h3>96条未见提示词 · Combined reward（越高越好）</h3><div class="rr-simplebars"><div><span>0</span><i style="--w:64.563%"></i><b>10.33</b></div><div><span>30</span><i style="--w:84.688%"></i><b>13.55</b></div><div><span>60</span><i style="--w:86.813%"></i><b>13.89</b></div><div><span>90</span><i style="--w:88.625%"></i><b>14.18</b></div><div><span>120</span><i style="--w:89.125%"></i><b>14.26</b></div><div><span>150</span><i style="--w:92.438%"></i><b>14.79</b></div></div><p class="rr-note">作者 PR 数据重绘。横向条目为训练更新步数；从零开始。同一训练文件未见行、单样本/提示词、同评分设置。</p></div>

| 配对比较 | combined 提升 | 对比 |
|---|---:|---|
| 0→30 | +3.22 | 93/96 高于 base |
| 30→150 | +1.24 | 64/96 增加、32/96 减少（原始 CSV 复算） |
| 0→150 | +4.46 | 88/96 高于 base；少于 step 30 |

30→150 的均值差 bootstrap 区间为 [+0.74,+1.76]（作者报告）。维度间不等价：VideoAlign 1.57→1.75；HPSv3 10.09→10.91；AudioBox .365→.415；CLAP .742→.737；DeSync .776→.969。逐行变化比平均分更能定位退化，不能把 DeSync 的离散零偏移判断当完美同步认证。

**适用边界**：这是上游单次中断并恢复的20步 rollout、40步验证设置，不是6/8步少步实证；无同预算 OmniNFT baseline。先固定 checkpoint、prompt、seed、分辨率、时长、采样网格及 reward，再比较全采样和训练 timestep 子集。若采用更短 rollout 代理部署采样，先核对同 prompt 内候选排序与 top/bottom 选择一致性，另报告真实测得端到端 GPU 时间。

---

本期数据均来自作者公开论文、代码/模型卡及公开 PR；原始图为原站直链。实验卡为可检验的建议，未运行模型训练，不是论文结果。
