# Solana Whale Watch

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-10B981.svg)

Watches large SOL and SPL token transfers through public Solana RPC and summarizes whale flows. Read-only, no keys.

## Features

- Read-only JSON-RPC client targeting `https://api.mainnet-beta.solana.com` (`getSignaturesForAddress` + `getTransaction` with `jsonParsed`).
- Extracts both native SOL (`system` program) and SPL token (`transfer` / `transferChecked`) movements with USD value estimates.
- Aggregates whale volume by asset, top-3 concentration share, and net inflow/outflow per wallet address.
- Deterministic synthetic whale transfer feed for offline analysis and automated tests.

## Install

```bash
git clone https://github.com/WillMarischka-Dev/solana-whale-watch.git
cd solana-whale-watch
pip install -r requirements.txt
```

## Quickstart

Run with live public market data (no API keys required):

```bash
python3 -m whale_watch --address <SOLANA_ADDRESS> --min-usd 150000 --limit 15
```

Run offline with deterministic synthetic data:

```bash
python3 -m whale_watch --offline --min-usd 150000
```

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Example Output

```text
=== Solana Whale Watch (synthetic | threshold $150,000) ===
Whale transfers : 24   Total volume: $23,936,211   Top-3 share: 28.8%

Volume by Asset:
  USDC    13 txs |  16,257,524.74 units | $   16,257,525
  SOL      6 txs |      27,585.99 units | $    5,103,408
  JUP      5 txs |   2,861,420.04 units | $    2,575,278

Net Wallet Flows (Top 5):
  DeskHot2222222...  In $   7,436,845 | Out $   3,213,643 | Net $   +4,223,201
  Treasury555555...  In $   6,533,926 | Out $   3,093,799 | Net $   +3,440,127
  MmPool44444444...  In $   3,502,339 | Out $   2,740,463 | Net $     +761,877
  CexDeposit3333...  In $   4,262,265 | Out $   7,391,796 | Net $   -3,129,531
  WhaleVault1111...  In $   2,200,836 | Out $   7,496,510 | Net $   -5,295,674
```

## Project Structure

```text
solana-whale-watch/
├── whale_watch/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py          # CLI whale transfer & net flow report
│   ├── rpc.py          # Read-only public Solana RPC + synthetic feed
│   └── watcher.py      # Threshold filtering & wallet flow aggregation
├── tests/
│   └── test_whale_watch.py
├── requirements.txt
└── LICENSE
```

## How It Works

Parsed Solana transactions are filtered for native SOL and SPL token transfers exceeding a configurable USD threshold. Flows are then grouped by asset and by wallet to show net accumulators versus distributors while conserving total net flow across the network graph.

## Disclaimer

Educational/research software. Not financial advice.
