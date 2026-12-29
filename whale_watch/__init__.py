"""Read-only Solana whale transfer watcher and flow summarizer."""

from .watcher import WhaleTransfer, filter_whale_transfers, summarize_whale_flows
from .rpc import fetch_recent_whale_transfers, generate_synthetic_whale_transfers

__all__ = [
    "WhaleTransfer",
    "filter_whale_transfers",
    "summarize_whale_flows",
    "fetch_recent_whale_transfers",
    "generate_synthetic_whale_transfers",
]
