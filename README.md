# Qwen Inference Benchmark

Long-context inference optimization and performance evaluation on domestic accelerator hardware. Public engineering portfolio by **Du Zhiben**.

## Historical reported result

The project evaluated Qwen3.5-9B inference at different input lengths, including 65,536 tokens. The following aggregate figures were supplied for public presentation and appear in the project experiment report. The baseline values were checked against an original performance log. The candidate's original raw log has yet to be located independently.

| Metric, 64K input | Baseline | Optimized | Relative change |
| --- | ---: | ---: | ---: |
| Time to first token (TTFT) | 10.807 s | 5.472 s | **49.37% reduction** |
| Output throughput | 57.48 tokens/s | 81.93 tokens/s | **42.54% increase** |

![Historical 64K benchmark comparison](results/reported_64k.svg)

Source: [reported aggregate CSV](results/reported_64k.csv) and [calculated comparison](results/reported_64k_summary.json). These figures describe a historical experiment; the public scripts below operate on aggregate or synthetic records.

## Technical focus

- **Chunked prefill:** divide long prompts into manageable blocks; measure the TTFT and throughput impact across input lengths.
- **KV cache optimization:** reduce overhead associated with long-context KV handling and evaluate its effect independently.
- **Speculative decoding:** study the relationship between draft acceptance, verification cost, and generation performance.
- **Performance and accuracy:** compare TTFT, throughput, request latency, and GSM8K accuracy with consistent decoding and evaluation conditions.

### Benchmark workflow

Request configuration → inference service → timing and token-count capture → aggregation by input length and variant → performance/accuracy review.

For a reliable benchmark, keep the model, input/output lengths, concurrency, decoding settings, warmup and hardware configuration comparable. Report both quality and latency/throughput outcomes, and investigate failed checks separately.

## Runnable public demonstration

The Python example was independently prepared for this public showcase with AI assistance. It implements portable CSV processing, p50/p95 TTFT, per-request output throughput, and baseline/candidate comparisons. The synthetic input records are hand-authored illustrations.

```bash
python benchmark.py reported results/reported_64k.csv
python benchmark.py requests examples/synthetic_requests.csv
python -m unittest discover -s tests -v
```

Python 3.10+ and its standard library are sufficient. Optional figure reproduction uses `pip install matplotlib` followed by `python plot_results.py`.

The example's per-request throughput is output tokens divided by total elapsed request time. A serving-level throughput experiment may use a different denominator, such as total generated tokens divided by total wall-clock duration.

### Files

| Path | Purpose |
| --- | --- |
| [benchmark.py](benchmark.py) | Portable metric aggregation and comparison |
| [results/reported_64k.csv](results/reported_64k.csv) | Historical aggregate figures |
| [examples/synthetic_requests.csv](examples/synthetic_requests.csv) | Illustrative 4K and 16K inputs |
| [results/synthetic_summary.json](results/synthetic_summary.json) | Reproducible synthetic analysis |
| [tests/](tests/) | Unit tests |

## My contributions

I independently completed most of the project work with AI assistance. This portfolio highlights my experience in LLM inference optimization, benchmark analysis, and performance/quality trade-offs. Individual ownership of specific original optimization modules remains to be confirmed against the project records.

## Limitations and repository scope

The full domestic-accelerator environment, original implementation, competition logs, model assets, detailed accuracy records and team materials are retained in the private project repository. This public example demonstrates benchmark measurement and reporting methodology. The full serving pipeline and historical hardware experiment require authorized access to the original environment.

The example code was prepared for public demonstration. A project-wide reuse license is pending selection.

## 中文说明

本项目重点展示大模型长输入推理的 TTFT 与吞吐评测方法。64K 输入历史报告记录首字延迟 10.807 s → 5.472 s，吞吐 57.48 → 81.93 tokens/s；基线日志已核对，候选原始日志仍待定位。公开代码包含独立编写的评测汇总示例和合成请求记录。项目大部分工作由本人在 AI 辅助下独立完成，具体原始模块归属待进一步核实。
