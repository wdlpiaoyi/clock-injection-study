# Related work · 相关研究

[Clock Injection](README.md) · [中文报告](REPORT.zh-CN.md) · [Experimental scope](REPORT.md)

**What is shared?** External elapsed time can reach a model without adding a timestamp to its visible text. **What does this report test?** It separates a mid-generation change in what the model should write from the state that its next forward pass can reuse. These questions overlap. We make no priority claim or head-to-head performance comparison.

## Closest comparison · 最接近的工作

Sam Siavoshian, Omar Ramadan, Amir Kashif Saeed, Benjamin A. Johnson, Amin Mohamed El-Amin Diab and Benjamin M. Rodriguez (2026). [Chronometric Injection: A Residual-Stream Channel for Elapsed-Time Conditioning in Frozen Language Models](https://samsiavoshian.com/papers/chronometric-injection.pdf). The [author’s record](https://samsiavoshian.com/research/chronometric-injection) identifies the preprint with [DOI 10.5281/zenodo.22715818](https://doi.org/10.5281/zenodo.22715818). That identifier belongs to their work.

In Sections 3.1–3.3 (pp. 3–4), one external duration becomes 15 sine/cosine pairs and a logarithmic feature. Learned projections and initially closed channel gates modulate residuals with feature-wise scale and shift. Each example uses the same time-conditioned vectors at every position in a selected layer. The main frozen Qwen2.5-3B-Instruct configuration applies the modulation to 35 of 36 decoder layers, skipping the last. Section 4.4 and Table 2 distinguish decoding the signal from using it. The zero-shot policy test is weak, while direct policy supervision enables forced-choice decisions.

|Question|Chronometric Injection|This project|
|---|---|---|
|What changes?|The example is conditioned on elapsed seconds.|R1 changes real elapsed seconds during decoding. The later controlled tests vary a supplied discrete state, including returns and reversals.|
|Where does the signal enter?|Gated residual modulation across selected layers and positions.|R1 writes reserved slots. Late Binding separates persistent computation from a temporary choice. R11 adapts the backbone and edits a temporary query after the ordinary write.|
|What does an evaluation establish?|Signal availability, causal controls and learned policy choices on the authors’ tasks.|Paired counterfactuals, real generated responses, ordinary retention and a separate matched-token audit of persistent storage.|
|What stays open?|The cited experiment does not decide the result of our sequential cache test.|Our discrete task cannot establish general reasoning about elapsed time or reliable free-form steering.|

[ChronoState](https://arxiv.org/abs/2608.09124) (Siavoshian et al., 2026) goes further by combining visible symbolic state with an elapsed-time signal and an adapted action readout. Its forced-choice tests include missing and shuffled time, a competitive prompted LoRA baseline and a difficult held-out task family. This makes both a well-matched explicit baseline and distribution shift important. The native text reference in our main test has different training and is a limited comparison.

**中文对照。** [原论文第 3 节](https://samsiavoshian.com/papers/chronometric-injection.pdf)在同一个样例的各词元位置广播统一时间条件，以带门控的 FiLM 调制多层残差流。第 4.4 节及表 2 还检验了直接监督后的动作选择。因此，非文字时间输入、读数可解码和监督后改变选择都有相关先例。本项目第一轮在生成中直接改表槽。后来的问题是能否先按公开词元完成持久写入，再临时读取此刻的状态，改变后续文字，并在消费同一串词元时保持持久状态相同。两个方向可以分别成立。这里没有运行对方实现，也不推断对方一定会破坏缓存。后期离散三档任务同样不足以证明连续时间推理。

## Other comparisons · 其他可比方法

|Primary source|Why it matters here|
|---|---|
|[FiLM](https://arxiv.org/abs/1709.07871), Perez et al.|Feature-wise affine conditioning explains the modulation family used by Chronometric Injection. Placement relative to a persistent write is a separate design question.|
|[LoRA](https://arxiv.org/abs/2106.09685), Hu et al.|Low-rank adaptation reduces trainable parameters. It does not by itself guarantee unchanged ordinary answers or cache isolation.|
|[Steering Language Models With Activation Engineering](https://arxiv.org/abs/2308.10248), Turner et al.|ActAdd derives a direction from contrasting activations. The R2 residual intervention shares the idea of changing an activation, with different timing and a different signal.|
|[FUDGE](https://aclanthology.org/2021.naacl-main.276/), Yang and Klein|A discriminator on prefixes scores future attributes and adjusts generation. It motivates evaluating what is delivered beyond the next token. The assignment term here is a training loss.|
|[When Context Changes](https://arxiv.org/abs/2609.38866), Guo et al.|Updated facts can be decodable while answers remain stale. Their updates are in text. The old/third-value split here concerns changing an external input during free generation.|
|[SteerablePlex](https://arxiv.org/abs/2610.12201), Zheng et al.|The speech model can receive instructions while a conversation evolves. The instructions enter a text stream. This supplies a useful comparison for timing and task success.|
|[PatchKV](https://arxiv.org/abs/2609.26219), Yang et al., and [CacheBlend](https://arxiv.org/abs/2405.16444), Yao et al.|These address recovery or reuse when text is edited or assembled. Our fixed-prefix comparison deliberately keeps tokens, weights and layout the same.|

这些工作分别给出了条件调制、低秩适配、激活干预、序列控制、旧值错误、运行中指令与缓存重用的参照。不要跨论文比较裸分数。引用用于界定问题，不表示本项目复现了各篇实验。

## Citing a result · 引用具体结果

**wdlpiaoyi** (2026). *Clock Injection — Updating External State During Generation While Isolating the Persistent Cache*. Technical report, Rounds 1–11. Zenodo. [DOI 10.5281/zenodo.25783780](https://doi.org/10.5281/zenodo.25783780).

Use this edition DOI for the December 30, 2026 report and offline evidence package. The ZIP preserves commit [3d61e6d](https://github.com/wdlpiaoyi/clock-injection-study/tree/3d61e6d67cf451829db564515e786d2aaec04184), before the GitHub citation and disclosure update. Specify the panel, arm and denominator when citing a result. The [all-versions DOI](https://doi.org/10.5281/zenodo.25783779) points to the latest edition.

**wdlpiaoyi**（2026）。《Clock Injection｜生成中的外部状态更新与持久缓存隔离》。第一至十一轮技术报告。Zenodo。[DOI 10.5281/zenodo.25783780](https://doi.org/10.5281/zenodo.25783780)。

引用 2026 年 12 月 30 日存档的报告和复算包时，请使用上方版本 DOI，并写明题卷、实验组和分母。存档 ZIP 对应 GitHub 补充引用和分工说明前的提交 [3d61e6d](https://github.com/wdlpiaoyi/clock-injection-study/tree/3d61e6d67cf451829db564515e786d2aaec04184)。全版本 DOI [10.5281/zenodo.25783779](https://doi.org/10.5281/zenodo.25783779) 始终指向最新版。

## BibTeX

```bibtex
@techreport{wdlpiaoyi2026clock,
  author      = {{wdlpiaoyi}},
  title       = {{Clock Injection} — Updating External State During Generation While Isolating the Persistent Cache},
  institution = {Zenodo},
  year        = {2026},
  month       = dec,
  type        = {Technical report},
  doi         = {10.5281/zenodo.25783780},
  url         = {https://doi.org/10.5281/zenodo.25783780}
}
```

[Rights and attribution · 许可与署名](RIGHTS.md)
