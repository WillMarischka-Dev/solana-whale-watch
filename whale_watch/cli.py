"""CLI entrypoint for solana-whale-watch."""

from __future__ import annotations

import argparse
from .rpc import fetch_recent_whale_transfers, generate_synthetic_whale_transfers
from .watcher import filter_whale_transfers, summarize_whale_flows


def run_cli(argv: list[str] | None = None) -> str:
    parser = argparse.ArgumentParser(description="Read-only Solana whale transfer watcher.")
    parser.add_argument("--address", default="", help="Solana address to inspect via public RPC")
    parser.add_argument("--min-usd", type=float, default=150_000.0, help="Minimum USD transfer size")
    parser.add_argument("--limit", type=int, default=15, help="RPC signature lookback")
    parser.add_argument("--offline", action="store_true", help="Use deterministic synthetic feed")
    args = parser.parse_args(argv)

    if args.offline or not args.address:
        raw = generate_synthetic_whale_transfers(count=24)
        src = "synthetic"
    else:
        try:
            raw = fetch_recent_whale_transfers(args.address, limit=args.limit)
            src = "solana-mainnet-rpc"
        except Exception:
            raw = generate_synthetic_whale_transfers(count=24)
            src = "synthetic-fallback"

    whales = filter_whale_transfers(raw, min_usd=args.min_usd)
    summary = summarize_whale_flows(whales)

    lines = [
        f"=== Solana Whale Watch ({src} | threshold ${args.min_usd:,.0f}) ===",
        f"Whale transfers : {summary['count']}   Total volume: ${summary['total_usd']:,.0f}   Top-3 share: {summary['top_concentration_pct']:.1f}%",
        "",
        "Volume by Asset:",
    ]
    for _, row in summary["by_asset"].iterrows():
        lines.append(
            f"  {row['asset']:<6} {int(row['count']):>3} txs | {row['amount']:>14,.2f} units | ${row['usd_est']:>13,.0f}"
        )
    lines.append("")
    lines.append("Net Wallet Flows (Top 5):")
    for _, row in summary["wallet_flows"].head(5).iterrows():
        w = row["wallet"][:14] + "..."
        lines.append(
            f"  {w:<18} In ${row['inflow_usd']:>12,.0f} | Out ${row['outflow_usd']:>12,.0f} | Net ${row['net_usd']:>+13,.0f}"
        )
    out = "\n".join(lines)
    print(out)
    return out
