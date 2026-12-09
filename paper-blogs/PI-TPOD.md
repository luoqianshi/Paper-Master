---
title: "Physics-informed transformation proper orthogonal decomposition for hypersonic oblique detonation wave flow fields with moving discontinuities"
category: 流场降维建模
date: 2026-12-09
source_url: https://doi.org/10.1016/j.compfluid.2026.107345
---

# Physics-informed transformation proper orthogonal decomposition for hypersonic oblique detonation wave flow fields with moving discontinuities

Paper Reading 是从个人角度进行的一些总结分享，受到个人关注点的侧重和实力所限，可能有理解不到位的地方。具体的细节还需要以原文的内容为准，博客中的图表若未另外说明则均来自原文。

| 论文概况 | 详细 |
| --- | --- |
| 标题 | 《Physics-informed transformation proper orthogonal decomposition for hypersonic oblique detonation wave flow fields with moving discontinuities》 |
| 作者 | Peng Gao、Aifeng Wang、Wenxing Hong、Jiong Lin、Zicheng Dong |
| 发表期刊 | Computers and Fluids（Vol. 322, 107345） |
| 期刊等级 | 未获取 |
| 发表年份 | 2027 |
| 论文代码 | 未获取 |

作者单位：

1. 厦门大学航空航天学院
2. 中国航空发动机研究院

## 研究动机

斜爆震波（oblique detonation wave，ODW）流场的快速预测是高超声速推进设计中的重要问题，表现为激波与放热化学反应强耦合形成的尖锐移动间断，导致波系结构随工况显著迁移、全场信息难以廉价获取。高保真数值模拟虽能给出完整的时空细节，但是其计算成本在多参数扫描与一体化设计优化中难以承受。数据驱动降阶模型为此提供了一条捷径，然而纯数据回归缺乏显式物理约束，在强梯度与局部间断区域容易违背守恒律；更根本的困难在于，对流主导流场的解流形线性可压缩性差，Kolmogorov $N$-width 衰减缓慢，使标准 POD 必须保留大量模态才能刻画平移的激波，模态截断还会在间断附近引入非物理的 Gibbs 振荡。围绕这一困难，移位 POD、配准映射与 Lagrangian 基等坐标变换类降阶方法相继出现，把输运结构搬回参考系以恢复压缩性，并在跨声速与超声速进气道流场中得到应用。但是面向激波-反应强耦合的 ODW 全场降阶仍处起步阶段，已有爆震数据驱动研究多停留在性能量或低维间接特征的预测，主导间断结构随工况的剧烈变化尚未被显式建模。如何在不依赖 CFD 求解器的前提下同时保证全场重构精度与关键间断位置精度，仍是一个有待解决的问题。

## 文章贡献

针对移动间断导致的模态模糊与降阶表示不紧凑问题，本文提出了物理信息变换本征正交分解耦合反向传播神经网络的非侵入式快速预测框架 PiTPOD-BPNN。其核心是用物理意义明确的特征锚点把主导间断的几何位移从流场状态变化中解耦。首先，沿压力梯度提取激波 fronts 轨迹并选取三波点与出口激波等特征锚点，构造激波对齐的坐标变换，将物理空间的非刚性变形映射到统一参考空间；接着，在参考空间中对齐后的快照上执行 POD，获得能量高度集中的低维模态；最终，由 BPNN 学习工况参数到模态系数与几何变换参数的联合非线性映射，在线预测仅需网络前向、参考空间重构与逆映射三步。实验表明，该框架在一维激波管、无反应斜激波与两类诱导结构的 ODW 流场上均优于 POD 与 LLE 类基线，在显著降低计算成本的同时保持了对三波点与出口位置的高精度预测。

## 预备知识

### POD 降维的基本形式

POD 的目标是在最小二乘意义下用一组正交模态表示高维流场快照。设 $n$ 个工况、每个快照含 $m$ 个空间自由度，快照矩阵构造为：

$$\mathbf{U}=[\mathbf{u}_1,\mathbf{u}_2,\dots,\mathbf{u}_n]\in\mathbb{R}^{m\times n}$$

其中 $\mathbf{u}_j$ 为第 $j$ 个工况的流场向量。为聚焦参数诱导的脉动，先减去系综平均得到脉动矩阵：

$$\mathbf{U}'=[\mathbf{u}_1-\bar{\mathbf{u}},\mathbf{u}_2-\bar{\mathbf{u}},\dots,\mathbf{u}_n-\bar{\mathbf{u}}]$$

对脉动矩阵做奇异值分解（SVD），形式化为：

$$\mathbf{U}'=\mathbf{W}\boldsymbol{\Sigma}\mathbf{V}^{\mathrm T}$$

其中 $\mathbf{W}$ 的列向量即空间模态，$\mathbf{V}$ 的列向量给出模态系数方向，$\boldsymbol{\Sigma}$ 为降序排列的奇异值矩阵。取前 $r$ 个奇异值对应的左奇异向量即为主模态，单模态能量占比与累计能量占比定义为：

$$\xi_k=\frac{\lambda_k}{\sum_{j=1}^{n}\lambda_j},\quad \zeta_r=\frac{\sum_{k=1}^{r}\lambda_k}{\sum_{j=1}^{n}\lambda_j}$$

其中 $\lambda_k=\sigma_k^2$ 为相关矩阵 $(\mathbf{U}')^{\mathrm T}\mathbf{U}'$ 的特征值。直观上，$\zeta_r$ 越接近 1 说明前 $r$ 个模态承载的能量越多，第 $j$ 个工况用前 $r$ 阶模态的重构即为：

$$\mathbf{u}_j\approx\sum_{k=1}^{r}a_{jk}\boldsymbol{\phi}_k+\bar{\mathbf{u}}$$

这等价于用少量空间模态的线性叠加加平均场来近似原流场，本文后续的对齐操作正是为了让这一叠加在更少的模态下成立。主要符号的含义如下表所示：

| 符号 | 含义 |
| --- | --- |
| $\mathbf{U}$ / $\mathbf{U}'$ | 快照矩阵 / 去均值后的脉动矩阵 |
| $\boldsymbol{\phi}_k$ / $a_{jk}$ | 第 $k$ 个空间模态 / 第 $j$ 工况在第 $k$ 模态上的系数 |
| $\sigma_k$ / $\lambda_k$ | 奇异值 / 相关矩阵特征值 |
| $\xi_k$ / $\zeta_r$ | 单模态能量占比 / 前 $r$ 模态累计能量占比 |
| $r$ | 保留模态数 |

### 移动间断为何难降维

标准 POD 用固定空间模态的线性叠加近似流场，当激波等主导间断在物理域内平移时，同一组基既要表达流态变化又要表达几何位移，解流形的 Kolmogorov $N$-width 衰减缓慢，奇异值谱呈现长尾，能量无法集中到低维子空间。模态截断进一步在间断附近产生 Gibbs 振荡，使锐利结构被抹平。坐标变换类方法的思路是先把输运结构搬回统一参考系，再在参考空间做线性降维，本文的特征锚点对齐即属于这一路线。

## 本文方法

PiTPOD-BPNN 由激波对齐变换、参考空间 POD 与 BPNN 代理三部分串成，本节按数据流顺序展开。框架的整体流程如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-6-p006.png)

图中离线阶段完成锚点提取、对齐参数计算、参考空间 POD 与网络训练，在线阶段仅由工况参数经训练好的 BPNN 一次性给出模态系数与变换系数，再经重构与逆映射回到物理空间。

### 压力梯度激波 fronts 轨迹提取

对齐的前提是逐点定位激波 fronts。本文在固定横向坐标 $y$ 处沿流向搜索压力梯度幅值最大的位置，激波 fronts 轨迹计算为：

$$x_{\mathrm{shock}}(y)=\arg\max_x \|\nabla p(x,y)\|_2=\arg\max_x\sqrt{\left(\frac{\partial p}{\partial x}\right)^2+\left(\frac{\partial p}{\partial y}\right)^2}$$

其中 $p$ 为压力场。该式把激波识别转化为压力梯度的极值搜索，无需预设波面形状，输出的轨迹为后续锚点选取提供几何依据。

### 特征锚点的选取

在激波 fronts 轨迹上，本文选取三波点 $(x_{\mathrm{TP}},y_{\mathrm{TP}})$ 与出口激波位置 $(x_{\mathrm{out}},y_{\mathrm{out}})$ 作为变换约束锚点，计算域与波系几何如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-2-p003.png)

三波点反映诱导区的发展程度与 OSW 向 ODW 的转捩位置，出口激波则刻画波面的下游位置与宏观倾角。对于不存在三波点的光滑转捩工况，改用诱导区内弯曲激波附近的压力最大点作为替代锚点；对高马赫数、大楔角且诱导区几乎消失的工况，则取坐标原点为上游锚点。由此不同诱导结构被纳入统一的锚点表示，供下一步坐标映射使用。

### 双锚点仿射坐标变换

坐标映射首先形式化为受锚点约束的仿射变换。对一般坐标方向 $\mathbf{s}\in\{\mathbf{x},\mathbf{y}\}$，物理坐标到参考坐标的映射写为：

$$\tilde{s}=k_{\mathbf{s}}\,s+b_{\mathbf{s}}$$

其中 $k_{\mathbf{s}}$ 与 $b_{\mathbf{s}}$ 为该方向的缩放与平移参数。将上游锚点与出口锚点的物理坐标和预设参考坐标代入，得到约束方程：

$$\begin{bmatrix}s_{\mathrm{TP}}&1\\ s_{\mathrm{out}}&1\end{bmatrix}\begin{bmatrix}k_{\mathbf{s}}\\ b_{\mathbf{s}}\end{bmatrix}=\begin{bmatrix}\tilde{s}_{\mathrm{TP}}\\ \tilde{s}_{\mathrm{out}}\end{bmatrix}$$

其中左端矩阵记为 $\mathbf{A}_{\mathbf{s}}$，右端为参考坐标向量。求解该 2×2 方程组即得几何变换参数向量，缩放项调整激波对齐坐标的相对尺度，平移项修正绝对位移，二者共同定义物理场到参考构型的映射。

### 变换参数反演的适定性

为保证参数反演有唯一解，本文考察 $\mathbf{A}_{\mathbf{s}}$ 的秩。将其写为 $\mathbf{A}_{\mathbf{s}}=[\mathbf{v}_1,\mathbf{v}_2]$，其中 $\mathbf{v}_1=[s_{\mathrm{TP}},s_{\mathrm{out}}]^{\mathrm T}$、$\mathbf{v}_2=[1,1]^{\mathrm T}$。由于上游锚点与出口锚点是流场中两个不同的特征点，$s_{\mathrm{TP}}\neq s_{\mathrm{out}}$，故 $\mathbf{v}_1$ 与 $\mathbf{v}_2$ 线性无关，满足：

$$\mathrm{rank}(\mathbf{A}_{\mathbf{s}})=2$$

即 $\mathbf{A}_{\mathbf{s}}$ 满秩，每个坐标方向的变换参数存在唯一解。这一论证保证了 PiTPOD 参数反演过程的数学适定性，也为下一步更一般的对齐形式提供了基础。

### 锚点对齐的统一形式

有限锚点仿射映射可嵌入更一般的加权混合形式，定义如下：

$$\tilde{s}=\sum_{q=1}^{Q}\omega_q(x)\left(k_{\mathbf{s}}^{(q)}s+b_{\mathbf{s}}^{(q)}\right)$$

其中 $Q$ 为局部仿射分量数，权函数满足单位分解条件 $\sum_q\omega_q(x)=1$。当 $Q=1$ 且 $\omega_1=1$ 时退化为单仿射映射；单锚点缩放情形再约束 $b_{\mathbf{s}}=0$。当 $Q=2$ 时取 $\omega_1=1-h(x)$、$\omega_2=h(x)$，混合函数计算为：

$$h(x)=\frac{1}{2}\left[1+\tanh\left(\frac{x-x_{\mathrm{tr}}}{\delta}\right)\right]$$

其中 $x_{\mathrm{tr}}$ 为相邻仿射分量的过渡位置，$\delta$ 控制光滑过渡区宽度。直观上，单锚点缩放、双锚点对齐与多段光滑混合是同一对齐形式的不同实现；本文对单一主导移动间断采用单锚点缩放，对需同时约束上游转捩与下游出口的情形采用双段光滑混合。原文还给出了锚点沿波面连续分布的积分极限形式，作为进一步抑制模态模糊的理论扩展。

### 参考空间中的 POD

对齐后的快照被映射到统一参考域，参考空间快照矩阵记为 $\tilde{\mathbf{U}}$，去均值后做 SVD 得到参考模态与系数，分解形式为：

$$\tilde{\mathbf{U}}'\approx\sum_{k=1}^{r}\tilde{\boldsymbol{\phi}}_k\tilde{\mathbf{a}}_k^{\mathrm T}=\tilde{\boldsymbol{\Phi}}\tilde{\mathbf{A}}^{\mathrm T}$$

其中 $\tilde{\boldsymbol{\phi}}_k$ 与 $\tilde{\mathbf{a}}_k$ 为参考空间模态与系数向量。变换只改变物理量的空间分布而不改变其物理取值，几何位移被预处理剥离后，模态能量比 $\xi_k$ 的衰减显著快于原始数据，累计能量 $\zeta_r$ 用更少模态即达到高水平，输出的模态系数交给 BPNN 作为回归目标。

### BPNN 代理回归

快速预测由 BPNN 完成工况参数到 PiTPOD 特征向量的回归。网络输入为 $Ma_\infty$、$\theta$、ER 三个工况参数，隐层采用 ReLU 激活，第 $l$ 层前向传播表示为：

$$\mathbf{h}^{(l)}=f\left(\mathbf{W}^{(l)}\mathbf{h}^{(l-1)}+\mathbf{b}^{(l)}\right)$$

其中 $\mathbf{W}^{(l)}$、$\mathbf{b}^{(l)}$ 为权重矩阵与偏置向量。输出层同时给出保留模态系数与逆变换所需的几何变换参数，训练以均方误差为目标损失，定义如下：

$$\mathcal{L}=\frac{1}{N_{\mathrm{batch}}}\sum_{i=1}^{N_{\mathrm{batch}}}\|\hat{\mathbf{t}}_i-\mathbf{t}_i\|_2^2$$

其中 $\mathbf{t}_i$ 与 $\hat{\mathbf{t}}_i$ 为目标特征向量及其预测，拼接了模态系数与几何变换参数两类物理信息。优化采用 Adam，通过一阶、二阶矩估计自适应调整学习率；训练完成后网络即成为脱离 CFD 求解器的代理模型。

### 在线预测与逆映射

在线阶段不再调用 CFD：BPNN 对新工况一次性预测模态系数与变换系数，前者在参考空间线性重构流场，后者确定该工况下主导间断的锚点位置并构造逆映射，把参考场搬回物理空间。由于几何变换参数由网络直接回归，预测无需未知工况的任何 CFD 先验信息，整个在线流程仅含网络前向、矩阵重构与网格插值三步。

## 实验结果

### 物理模型与数据集

实验以二维楔诱导 ODW 为对象，发动机整体构型如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-1-p003.png)

计算域取 0.04×0.02 m 矩形，楔角通过改变来流方向等效实现，以保证所有工况快照定义在同一网格上；控制方程为含 11 组分、23 步基元反应的二维多组分 Euler 方程。网格无关性验证中 Mesh 3 相对最密网格的三波点与出口位置误差仅 1.331% 与 0.117%，故采用 800×400 网格。设计变量的采样范围如下表所示。

![](../assets/paper-imgs/PI-TPOD/table-3-p005.png)

表中 $Ma_\infty$、$\theta$、ER 分别覆盖 6–12、20°–40° 与 0.6–1.4，Sobol 序列共生成 128 个稳态快照。并非所有采样都能维持稳定 ODW：诱导区过长的工况会使三波点逼近出口，如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-5-p005.png)

该算例中燃料在离开计算域前难以充分放热，此类样本与不起爆、脱体激波样本一起按物理准则筛除，以保证降阶模型的可训练性。特征位置相对误差定义为：

$$E_{\mathrm{pos}}=\frac{\|\mathbf{P}_{\mathrm{pred}}-\mathbf{P}_{\mathrm{true}}\|_2}{\|\mathbf{P}_{\mathrm{true}}\|_2}\times 100\%$$

其中 $\mathbf{P}$ 为三波点或出口激波等特征位置向量，该指标贯穿后续各算例。

### 一维激波管

激波管以左右压力 $p_L$、$p_R$ 为参数，64 个 Sobol 样本经 FCM 聚成 3 簇，簇心作为测试工况。单锚点缩放把右行激波对齐到平均锚点位置，对齐前后的压力剖面如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-8-p009.png)

可见对齐前系综平均在移动间断处被抹平，对齐后红色平均曲线保留了锐利跳跃。模态能量对比如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-9-p009.png)

前 5 阶累计能量由 0.9912 升至 0.9997，表明对齐显著加快了能量集中。两模型均保留 40 阶模态，预测误差如下表所示。

![](../assets/paper-imgs/PI-TPOD/table-4-p010.png)

PiTPOD-BPNN 的平均特征位置误差由 0.6052% 降至 0.0772%，降幅约 87.2%。预测剖面与逐点误差如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-10-p011.png)

可见 POD-BPNN 在右行激波附近出现更强的局部振荡与位置偏差，而 PiTPOD-BPNN 的误差更集中于高梯度区，验证了对齐对移动间断预测的改善。

### 二维无反应斜激波

关闭化学反应后，同一批参数向量生成无反应 OSW 流场，出口激波位置作为单锚点约束横向缩放。对齐前后的模态能量如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-13-p012.png)

前 5 阶累计能量由 0.9750 升至 0.9969，说明对齐抑制了斜激波位移造成的模态模糊。代表工况的马赫数预测与误差如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-14-p014.png)

POD-BPNN 的误差沿波面形成较宽误差带，PiTPOD-BPNN 的误差则被限制在界面附近窄区。三工况定量指标如下表所示。

![](../assets/paper-imgs/PI-TPOD/table-5-p013.png)

平均 MAE 由 0.0411 降至 0.0120，降幅约 70.8%，表明物理对齐有效降低了移动激波带来的表示误差。

### 光滑诱导结构 ODW

引入反应后，三个 FCM 测试工况均呈光滑诱导结构；除 POD-BPNN 外增设 LLE-BPNN 与 POD-LLE-BPNN 两个非线性基线，以区分改进来自非线性降维还是物理对齐。出口锚点对齐后的模态能量如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-17-p017.png)

标准 POD 约需 15 阶模态捕捉主要结构，PiTPOD 前几阶即达到很高累计能量。高马赫数工况的预测与误差如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-20-p020.png)

POD-BPNN 波面增宽拖尾、波后出现振荡误差，LLE 类基线在激波根部仍留误差带，PiTPOD-BPNN 的误差主要集中于波面附近。三工况五指标如下表所示。

![](../assets/paper-imgs/PI-TPOD/table-6-p021.png)

Case 3 中 PiTPOD-BPNN 的相对 $L_2$ 误差为 0.67%、$R^2$ 为 0.9995，较 POD-BPNN 降低约 69.7%。15 次独立重复训练的不确定性分析如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-22-p022.png)

出口跳跃附近 95% 置信带较窄，说明激波位置预测受网络随机性影响弱。计算效率对比如下表所示。

![](../assets/paper-imgs/PI-TPOD/table-7-p022.png)

PiTPOD-BPNN 在线耗时 0.8867–3.1206 s，加速比 $5.499\times10^3$–$2.578\times10^4$，逆映射插值的额外开销相对数小时的 CFD 仍可忽略。

### 突跃诱导结构 ODW

突跃诱导算例 Case 4 取 [7.1, 30.0, 1.0]，位于结构转捩边界附近，波系由 OSW、横波与 ODW 交于三波点；网络加宽至 2×256，联合预测 40 个模态系数与 4 个几何变换参数。四模型预测与误差如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-23-p023.png)

PiTPOD-BPNN 更清晰地重建了三波点区域，误差集中于波面与三波点相关间断区。定量指标如下表所示。

![](../assets/paper-imgs/PI-TPOD/table-8-p022.png)

其相对 $L_2$ 误差 4.84%、SSIM 0.9815 均为最优；POD-LLE-BPNN 虽 MAE 最低，但波面抹平说明点均偏差小并不等于间断保持好。三波点位置预测如下表所示。

![](../assets/paper-imgs/PI-TPOD/table-9-p024.png)

PiTPOD-BPNN 预测坐标 (7.3, 1.3525) mm，$E_{\mathrm{pos}}$ 为 3.97%，轴向诱导长度偏差约 0.20 mm，优于其余模型。出口剖面对比如下图所示。

![](../assets/paper-imgs/PI-TPOD/figure-24-p024.png)

LLE-BPNN 出现非物理负马赫数，PiTPOD-BPNN 与 CFD 参考最接近，出口残余位移约 0.36 mm。诊断实验表明该位移主要源于仿射参数预测误差：以 CFD 参考参数替换后出口误差归零，但全场相对 $L_2$ 误差反而由 0.048350 升至 0.077654，说明单个特征位置的精确恢复并不必然带来全场精度提升。

## 优点和创新点

个人认为，本文有如下一些优点和创新点可供参考学习：

1. 把激波几何位移从流场状态变化中解耦，以物理特征锚点构造坐标对齐后再做 POD，使模态能量集中并抑制截断振荡，为对流主导流场的降维提供了可供参考的处理范式。
2. 以加权仿射混合的统一形式涵盖单锚点缩放、双锚点对齐与多段光滑混合，并给出变换参数满秩唯一解的论证，兼顾了实现简洁性与数学适定性。
3. 实验从一维激波管、无反应斜激波逐级推进到光滑与突跃诱导 ODW，辅以 LLE 类非线性基线、重复训练不确定性分析与效率对比，结论说服力强。
