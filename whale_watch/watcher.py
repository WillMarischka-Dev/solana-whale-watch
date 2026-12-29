"""Whale transfer filtering and address flow aggregation."""

from __future__ import annotations

from dataclasses import dataclass
import pandas as pd


@dataclass(frozen=True)
class WhaleTransfer:
    signature: str
    slot: int
    timestamp_utc: str
    asset: str          # "SOL" or SPL token symbol/mint
    amount: float
    usd_est: float
    sender: str
    recipient: str


def filter_whale_transfers(
    transfers: list[WhaleTransfer],
    min_usd: float = 100_000.0,
    asset: str | None = None,
) -> list[WhaleTransfer]:
    """Keep transfers meeting the minimum USD threshold (and optional asset filter)."""
    out = []
    for t in transfers:
        if t.usd_est < min_usd:
            continue
        if asset is not None and t.asset.upper() != asset.upper():
            continue
        out.append(t)
    return sorted(out, key=lambda x: x.usd_est, reverse=True)


def summarize_whale_flows(transfers: list[WhaleTransfer]) -> dict[str, object]:
    """Aggregate whale volume by asset and net flow per wallet address."""
    if not transfers:
        return {
            "count": 0,
            "total_usd": 0.0,
            "by_asset": pd.DataFrame(columns=["asset", "count", "amount", "usd_est"]),
            "wallet_flows": pd.DataFrame(columns=["wallet", "inflow_usd", "outflow_usd", "net_usd"]),
            "top_concentration_pct": 0.0,
        }

    df = pd.DataFrame([t.__dict__ for t in transfers])
    by_asset = (
        df.groupby("asset", as_index=False)
        .agg(count=("signature", "count"), amount=("amount", "sum"), usd_est=("usd_est", "sum"))
        .sort_values("usd_est", ascending=False)
        .reset_index(drop=True)
    )

    inflows = df.groupby("recipient")["usd_est"].sum()
    outflows = df.groupby("sender")["usd_est"].sum()
    wallets = sorted(set(inflows.index).union(outflows.index))
    wf = pd.DataFrame(
        [
            {
                "wallet": w,
                "inflow_usd": float(inflows.get(w, 0.0)),
                "outflow_usd": float(outflows.get(w, 0.0)),
                "net_usd": float(inflows.get(w, 0.0) - outflows.get(w, 0.0)),
            }
            for w in wallets
        ]
    ).sort_values("net_usd", ascending=False).reset_index(drop=True)

    total_usd = float(df["usd_est"].sum())
    top3_usd = float(df.nlargest(3, "usd_est")["usd_est"].sum())
    top_conc = (top3_usd / total_usd * 100.0) if total_usd > 0 else 0.0

    return {
        "count": len(df),
        "total_usd": total_usd,
        "by_asset": by_asset,
        "wallet_flows": wf,
        "top_concentration_pct": top_conc,
    }
