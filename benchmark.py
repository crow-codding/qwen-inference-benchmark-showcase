"""Summarize and compare inference measurements from portable CSV files."""

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median


def percentile95(values):
    ordered = sorted(values)
    return ordered[math.ceil(0.95 * len(ordered)) - 1]


def comparison(baseline_ttft, candidate_ttft, baseline_tps, candidate_tps):
    values = (baseline_ttft, candidate_ttft, baseline_tps, candidate_tps)
    if not all(math.isfinite(value) and value > 0 for value in values):
        raise ValueError("TTFT and throughput must be positive finite numbers")
    return {
        "ttft_reduction_pct": round(100 * (1 - candidate_ttft / baseline_ttft), 2),
        "throughput_increase_pct": round(100 * (candidate_tps / baseline_tps - 1), 2),
    }


def summarize_requests(rows):
    groups = defaultdict(list)
    seen = set()
    for row in rows:
        length = int(row["input_tokens"])
        variant = row["variant"]
        request_id = row["request_id"]
        ttft = float(row["ttft_ms"])
        output = int(row["output_tokens"])
        elapsed = float(row["elapsed_ms"])
        identity = (length, variant, request_id)
        if identity in seen:
            raise ValueError(f"Duplicate request: {identity}")
        seen.add(identity)
        if length <= 0 or variant not in {"baseline", "candidate"}:
            raise ValueError("Expected a positive input length and baseline/candidate")
        if output <= 0 or not 0 < ttft <= elapsed or not math.isfinite(elapsed):
            raise ValueError("Invalid timing or token count")
        groups[(length, variant)].append((ttft, 1000 * output / elapsed))

    result = {}
    for (length, variant), measurements in sorted(groups.items()):
        ttfts = [m[0] for m in measurements]
        throughputs = [m[1] for m in measurements]
        length_result = result.setdefault(length, {})
        length_result[variant] = {
            "requests": len(measurements),
            "ttft_p50_ms": round(median(ttfts), 3),
            "ttft_p95_ms": round(percentile95(ttfts), 3),
            "output_tokens_per_s_p50": round(median(throughputs), 3),
        }
    for length, values in result.items():
        if set(values) != {"baseline", "candidate"}:
            raise ValueError(f"Missing comparison variant for {length} input tokens")
        base, candidate = values["baseline"], values["candidate"]
        values["delta"] = comparison(
            base["ttft_p50_ms"], candidate["ttft_p50_ms"],
            base["output_tokens_per_s_p50"],
            candidate["output_tokens_per_s_p50"],
        )
    return result


def summarize_reported(rows):
    result = []
    for row in rows:
        length = int(row["input_tokens"])
        if length <= 0:
            raise ValueError("Input length must be positive")
        baseline_ttft = float(row["baseline_ttft_ms"])
        candidate_ttft = float(row["candidate_ttft_ms"])
        baseline_tps = float(row["baseline_output_tps"])
        candidate_tps = float(row["candidate_output_tps"])
        result.append({
            "input_tokens": length,
            "baseline_ttft_ms": baseline_ttft,
            "candidate_ttft_ms": candidate_ttft,
            "baseline_output_tps": baseline_tps,
            "candidate_output_tps": candidate_tps,
            **comparison(baseline_ttft, candidate_ttft, baseline_tps, candidate_tps),
        })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["requests", "reported"])
    parser.add_argument("csv_path", type=Path)
    args = parser.parse_args()
    with args.csv_path.open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        parser.error("The input CSV is empty")
    result = summarize_requests(rows) if args.mode == "requests" else summarize_reported(rows)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
