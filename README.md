# The Great British House Price Divide: 1995-2025

Thirty years of official **HM Land Registry UK House Price Index** data across **361 local authorities**, presented consulting-report style: a vertical animated data story, choropleth maps, and growth hotspot analysis.

**Business framing:** where has housing wealth concentrated, where are the growth hotspots, and what does it mean for affordability?

## The animated story

![House price divide story](gifs/house_price_divide_story.gif)

One vertical animation (540x960), built frame by frame with matplotlib + imageio: title, regional price race, 30 years of map evolution, growth hotspots, and affordability. An MP4 version is included for platforms that do not animate GIFs.

## Key findings

| Finding | Numbers |
|---|---|
| The divide is structural | Average London home: GBP 566,614. North East: GBP 156,010. A 3.6x gap |
| Affordability is broken in the South | London homes cost 11.9 years of median full-time salary; North East 2.9 years |
| The last decade flipped the script | Top 2015-2025 growth: Blaenau Gwent +100%, Bolsover +96%, Manchester +94%, Salford +94%, Oldham +90%. London barely grew |
| The UK market 5x'd in 30 years | UK average: GBP 51,617 (1995) to GBP 265,497 (2025) |

## Honest limitations

- The UK HPI is a hedonic index of average prices, not individual transactions; small local authorities have volatile monthly figures.
- Affordability uses ONS ASHE 2024 median full-time regional earnings against April 2025 prices - a simple ratio, ignoring interest rates, deposits, and household (vs individual) income.
- Local authority boundaries changed over the period; areas that cannot be matched to 2024 boundaries appear grey on early maps.

## What's in the analysis

1. UK HPI full file (33 MB, monthly since 1968) cleaned and pivoted by region and local authority
2. ONS local authority boundary geometry rendered with raw matplotlib (no GIS dependencies)
3. Regional price trajectories, log-scale choropleth maps, decade growth hotspots, salary-to-price ratios
4. A 55-frame vertical animated story in a McKinsey-inspired design system

## Repository structure

```
build_visuals.py     # Full pipeline: data -> charts -> animated story
data/                # UK HPI full file + local authority boundaries (GeoJSON)
charts/              # Static charts (PNG)
gifs/                # Vertical animated story (GIF + MP4)
linkedin-post.txt    # Ready-to-publish post copy
```

Run: `pip install pandas numpy matplotlib imageio imageio-ffmpeg`, then `python build_visuals.py`.

**Data sources:** HM Land Registry UK House Price Index (April 2025); ONS Annual Survey of Hours and Earnings 2024; ONS Open Geography Portal. Contains public sector information licensed under the Open Government Licence v3.0.

*Author: Ibtisam Ahmed Khan - [linkedin.com/in/ibtisam-ahmed-khan](https://linkedin.com/in/ibtisam-ahmed-khan)*
