# 无条件凸体的正象限投影比

[阅读论文 PDF · 9 页](./orthant-projections.pdf)  |  [下载完整研究包](./orthant-research.zip?raw=true)  |  [LaTeX 源码](./paper.tex)  |  [验证脚本](./verify.py)  |  [运行记录](./checks.txt)

投影到平面时，整个凸体的投影面积能否超过其正象限部分的四倍？手稿给出一个四维例子，面积比恰好为 **5**。在正象限投影为三角形的条件下，文中给出的最优面积比为 **16/3**。

这份中文研究手稿讨论 [Fradelizi、Manui、Meyer 与 Ndiaye 的预印本](https://arxiv.org/pdf/2607.03582#page=3) 第 3 页的猜想 3。最短的反例在手稿第 1 页。稿件由 OpenAI Codex 生成，尚未经过独立同行评审。下述计算可以复查有限维数值，不能确立首创权或替代一般证明。

## 先看哪部分

- 第 1–2 页给出四维到二维反例和所有维数对的分类。矩阵 T 和正交投影相差一个可逆线性变换。正文使用 T 的坐标计算面积，比例保持不变。
- 第 3 页给出任意维数投影比的等价刻画，并证明允许增加维数时，可再要求坐标置换对称。
- 第 4–6 页处理正象限投影为单纯形的情形，给出极值、最小环境维数和体积有限和。
- 第 7–9 页给出渐近公式、一般上下界和未决问题。单纯形情形的最优值是一般情形的下界。文中没有解决单个 ℓ_q 球的猜想 2。

## 复核

在仓库根目录或研究包解压目录打开终端，使用 Python 3.10 及以上版本。不要加关闭断言的 -O 参数。以下命令只使用标准库。

```powershell
python verify.py --max-n 36
```

程序用整数检查全部顶点和半平面，用有理数检查两个平面面积比和分母为 12 的 91 个重心坐标向量，并按式 (9) 算出 C_n 的既约分数。n 次根和渐近比使用浮点显示。

以下命令另外需要 NumPy 与 SciPy。它从式 (7) 的各个块直接生成点，使用 Qhull 算体积，与式 (9) 交叉核对。Qhull 可能保留共面冗余点，所以用第 5 页的整数坐标特征区分暴露顶点。[checks.txt](./checks.txt) 是运行记录。

```powershell
python verify.py --hulls --max-n 36
```

## 编译

正文在 [paper.tex](./paper.tex)，[build.py](./build.py) 负责生成 PDF。Windows 上需有 Tectonic、ReportLab、pypdf 及宋体、黑体、微软雅黑、Arial、Times New Roman 和 Consolas。确保 tectonic 位于 PATH 中。首次编译可能需要联网下载 TeX 宏包。

```powershell
python build.py
```

build.py 从反例坐标生成矢量图，用 Tectonic 排版公式，再加页眉、页码和书签。生成文件位于 output/pdf/orthant-projections.pdf。已验证的环境使用 Python 3.14.0、Tectonic 0.17.0、ReportLab 5.1.3、pypdf 6.16.1、NumPy 2.4.4 与 SciPy 1.17.1。

## A short check in English

[Read the Chinese manuscript (PDF)](./orthant-projections.pdf) · [Verification code](./verify.py) · [Full archive](./orthant-research.zip?raw=true)

Conjecture 3 in [arXiv:2607.03582](https://arxiv.org/pdf/2607.03582#page=3) asks whether projecting an unconditional convex body onto an n-dimensional subspace gives at most 2^n times the projected volume of its positive part. Here is the four-dimensional counterexample in the paper.

Let B be the planar unit ball of the ℓ₁ norm, K = B × B and T(x) = (x₁ − x₃ − x₄, x₂ + x₄). For E equal to the row space of T, the map T factors as orthogonal projection onto E followed by an isomorphism. The same constant multiplies both areas.

The positive image is the triangle with vertices (−1,0), (1,0), (−1,2). The full image is the sum of the two parallelograms with vertex sets {±(1,0), ±(0,1)} and {±(1,0), ±(−1,1)}. Its cyclic vertices are (−2,0), (−1,−1), (1,−2), (2,−1), (2,0), (1,1), (−1,2), (−2,1). The respective areas are 2 and 10, giving a ratio of 5. This does not settle the separate question on projections of a single ℓ_q ball.

The manuscript further determines the sharp ratio when the positive image is a simplex. It gives a finite sum for that ratio, its asymptotic equivalent, and the least source dimension needed for equality. The unrestricted optimum remains undetermined.
