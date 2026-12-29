import unittest
from whale_watch import (
    filter_whale_transfers,
    generate_synthetic_whale_transfers,
    summarize_whale_flows,
)
from whale_watch.cli import run_cli


class TestWhaleWatch(unittest.TestCase):
    def test_filter_and_sort_descending(self):
        raw = generate_synthetic_whale_transfers(count=30, seed=31)
        filtered = filter_whale_transfers(raw, min_usd=250_000.0)
        self.assertTrue(all(t.usd_est >= 250_000.0 for t in filtered))
        usd_vals = [t.usd_est for t in filtered]
        self.assertEqual(usd_vals, sorted(usd_vals, reverse=True))

    def test_asset_filter_and_flow_conservation(self):
        raw = generate_synthetic_whale_transfers(count=20, seed=12)
        sol_only = filter_whale_transfers(raw, min_usd=10_000.0, asset="SOL")
        self.assertTrue(all(t.asset == "SOL" for t in sol_only))
        summary = summarize_whale_flows(sol_only)
        # Sum of net flows across all wallets must be 0
        net_sum = float(summary["wallet_flows"]["net_usd"].sum())
        self.assertAlmostEqual(net_sum, 0.0, places=2)

    def test_cli_offline(self):
        out = run_cli(["--offline", "--min-usd", "150000"])
        self.assertIn("Solana Whale Watch", out)
        self.assertIn("Net Wallet Flows", out)


if __name__ == "__main__":
    unittest.main()
