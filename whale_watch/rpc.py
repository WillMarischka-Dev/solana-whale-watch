"""Read-only public Solana JSON-RPC client with synthetic fallback."""

from __future__ import annotations

from datetime import datetime, timezone
import numpy as np
import requests
from .watcher import WhaleTransfer

PUBLIC_SOLANA_RPC = "https://api.mainnet-beta.solana.com"
LAMPORTS_PER_SOL = 1_000_000_000

# Well-known public SPL token mints for human-readable labels
KNOWN_MINTS = {
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v": ("USDC", 1.0),
    "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB": ("USDT", 1.0),
    "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN": ("JUP", 0.90),
    "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263": ("BONK", 0.00003),
}


def _rpc_call(method: str, params: list, rpc_url: str = PUBLIC_SOLANA_RPC, timeout: int = 15) -> dict:
    resp = requests.post(
        rpc_url,
        json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
        timeout=timeout,
    )
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        raise RuntimeError(f"Solana RPC error: {data['error']}")
    return data["result"]


def fetch_recent_whale_transfers(
    address: str,
    limit: int = 15,
    sol_price_usd: float = 185.0,
    rpc_url: str = PUBLIC_SOLANA_RPC,
    timeout: int = 15,
) -> list[WhaleTransfer]:
    """Read recent SOL and SPL token transfers touching a public Solana address."""
    sigs = _rpc_call(
        "getSignaturesForAddress",
        [address, {"limit": limit}],
        rpc_url=rpc_url,
        timeout=timeout,
    )
    transfers: list[WhaleTransfer] = []
    for item in sigs:
        if item.get("err") is not None:
            continue
        sig = item["signature"]
        tx = _rpc_call(
            "getTransaction",
            [sig, {"encoding": "jsonParsed", "maxSupportedTransactionVersion": 0}],
            rpc_url=rpc_url,
            timeout=timeout,
        )
        if not tx:
            continue
        slot = int(tx.get("slot", 0))
        bt = tx.get("blockTime")
        ts = (
            datetime.fromtimestamp(bt, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
            if bt
            else "unknown"
        )
        instructions = tx.get("transaction", {}).get("message", {}).get("instructions", [])
        for ix in instructions:
            parsed = ix.get("parsed")
            if not isinstance(parsed, dict):
                continue
            ix_type = parsed.get("type")
            info = parsed.get("info", {})
            program = ix.get("program", "")
            if program == "system" and ix_type == "transfer":
                amt = float(info.get("lamports", 0)) / LAMPORTS_PER_SOL
                transfers.append(
                    WhaleTransfer(
                        signature=sig,
                        slot=slot,
                        timestamp_utc=ts,
                        asset="SOL",
                        amount=amt,
                        usd_est=amt * sol_price_usd,
                        sender=str(info.get("source", "")),
                        recipient=str(info.get("destination", "")),
                    )
                )
            elif program == "spl-token" and ix_type in ("transfer", "transferChecked"):
                mint = str(info.get("mint", "SPL"))
                label, unit_usd = KNOWN_MINTS.get(mint, (mint[:8], 1.0))
                if "tokenAmount" in info:
                    amt = float(info["tokenAmount"].get("uiAmount") or 0.0)
                else:
                    amt = float(info.get("amount", 0)) / 1e6
                transfers.append(
                    WhaleTransfer(
                        signature=sig,
                        slot=slot,
                        timestamp_utc=ts,
                        asset=label,
                        amount=amt,
                        usd_est=amt * unit_usd,
                        sender=str(info.get("source", "")),
                        recipient=str(info.get("destination", "")),
                    )
                )
    return transfers


def generate_synthetic_whale_transfers(count: int = 24, seed: int = 31) -> list[WhaleTransfer]:
    """Generate realistic deterministic SOL and SPL whale transfers for offline runs/tests."""
    rng = np.random.default_rng(seed)
    wallets = [
        "WhaleVault111111111111111111111111111111111",
        "DeskHot222222222222222222222222222222222222",
        "CexDeposit333333333333333333333333333333333",
        "MmPool4444444444444444444444444444444444444",
        "Treasury55555555555555555555555555555555555",
    ]
    assets = [("SOL", 185.0, 400.0, 9500.0), ("USDC", 1.0, 80_000.0, 2_400_000.0), ("JUP", 0.90, 90_000.0, 900_000.0)]
    out: list[WhaleTransfer] = []
    base_slot = 315_000_000
    for i in range(count):
        asset, price, lo, hi = assets[int(rng.integers(0, len(assets)))]
        amt = float(rng.uniform(lo, hi))
        s_idx, r_idx = rng.choice(len(wallets), size=2, replace=False)
        out.append(
            WhaleTransfer(
                signature=f"5WhaleSig{i:04d}xxxxxxxxxxxxxxxxxxxxxxxxxxxx",
                slot=base_slot + i * 12,
                timestamp_utc=f"2026-12-29 12:{i:02d}:00 UTC",
                asset=asset,
                amount=round(amt, 2),
                usd_est=round(amt * price, 2),
                sender=wallets[int(s_idx)],
                recipient=wallets[int(r_idx)],
            )
        )
    return out
