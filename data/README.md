# Data acquisition and provenance

## Primary dataset

Use the monthly CSV `data/pokemon_pricecharting.csv` from the public repository [RokiTheWise/pokemon-card-market-analysis](https://github.com/RokiTheWise/pokemon-card-market-analysis/tree/main/data). Its project README describes this source data as originating from the Kaggle dataset [Pokemon Card Prices](https://www.kaggle.com/datasets/zeynepc/pokemon-card-prices) (uploaded by Zeynep Cahan; the source project lists Apache 2.0), scraped from PriceCharting.

If the CSV link is not visible in the repository browser, open the repository's `data/` folder, select `pokemon_pricecharting.csv`, choose **Download raw file**, and save it here with that exact filename. Check the source's current license and metadata at download time, include attribution in any redistribution, and do not commit a large file until its size and license are confirmed. If it cannot be redistributed, include retrieval instructions and keep it out of Git.

Documented coverage: 23,314 monthly rows, 540 selected cards, 49 sets, January 2021–November 2025. The source describes the sample as higher-value chase cards from the Sun & Moon, Sword & Shield, and Scarlet & Violet eras, not a random sample of all cards. The source data is a static snapshot; its history ends in November 2025.

## Columns expected

The analysis script accepts case and punctuation variations of these common field names:

- `date`: month or date of observation
- `used price` / `price` / `ungraded price`: raw/ungraded market price (USD)
- `product` / `card` / `name`: card/product identifier
- `set`: expansion set, if present

Additional fields such as graded price, artist, or popularity are retained only as provenance and are not used in the main index. Missing, zero, and non-positive prices are excluded from log-return calculations. Confirm the printed column mapping and row counts when you run the script.

## Broader alternative

The Kaggle dataset [Pokemon PriceCharting Historic Data](https://www.kaggle.com/datasets/davidkim2003/pokemon-pricecharting-historic-data) is documented by a public analysis repository as 30,277 products with monthly ungraded and graded prices and volume from December 2020 to November 2024. Kaggle may require sign-in/API credentials. This broad panel offers more historical breadth but requires parsing nested JSON price histories and matching product IDs, so it is a useful extension rather than the quick-start dataset.

## Market-index alternative / recent cross-check

[Sparkl.gg's public datasets](https://sparkl.gg/data/) are CC BY 4.0 and provide monthly Pokémon TCG index and set values using TCGplayer (USD) and Cardmarket (EUR). Their November 2026 page documents the game-level monthly index from October 2025 to November 2026 (14 months) and set-value histories from December 2025 to November 2026. This is too short to identify a robust annual cycle, but it can be used as an independently constructed, recent-period cross-check. Cite Sparkl.gg and its data page if used.

## Important interpretation limits

- PriceCharting values are market references, not guaranteed realized sale prices. PriceCharting's current API/CSV does not itself provide historic prices; the study uses a separately archived dataset.
- The 540-card sample is purposive and weighted toward chase cards. Do not generalize its index to the whole hobby.
- These are monthly observations, and prices can be stale or missing. A month without a recorded value is not a zero-dollar sale.
- A cross-sectional median of each card's price relative to its first observed price limits domination by expensive cards, but changing card coverage can still affect the index. The analysis reports monthly coverage.
- Approximately five years of monthly data gives few repetitions of an annual cycle. Fourier peaks are exploratory, sensitive to the sample window, and not causal evidence.
