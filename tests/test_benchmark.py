import unittest

from benchmark import comparison, summarize_requests


class BenchmarkTests(unittest.TestCase):
    def test_reported_percentage(self):
        result = comparison(10807, 5472, 57.48, 81.93)
        self.assertAlmostEqual(result["ttft_reduction_pct"], 49.37, places=2)
        self.assertAlmostEqual(result["throughput_increase_pct"], 42.54, places=2)

    def test_request_throughput_includes_elapsed_time(self):
        rows = [
            dict(input_tokens="10", variant=variant, request_id="1",
                 ttft_ms=str(ttft), output_tokens="100", elapsed_ms=str(elapsed))
            for variant, ttft, elapsed in [("baseline", 200, 1000), ("candidate", 100, 800)]
        ]
        summary = summarize_requests(rows)[10]
        self.assertEqual(summary["delta"]["throughput_increase_pct"], 25.0)
        self.assertEqual(summary["delta"]["ttft_reduction_pct"], 50.0)

    def test_missing_variant_rejected(self):
        with self.assertRaises(ValueError):
            summarize_requests([dict(input_tokens="10", variant="baseline",
                                     request_id="1", ttft_ms="5", output_tokens="2",
                                     elapsed_ms="10")])


if __name__ == "__main__":
    unittest.main()
