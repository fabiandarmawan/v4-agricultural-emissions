# Farm emissions in the Visegrad Group, 1993-2024

How have agricultural greenhouse gas emissions changed in Hungary, Poland, Czechia and Slovakia since 1993, and where do they come from?

I'm a third-year Agribusiness and Rural Development student in Debrecen. I wanted a small, reproducible project on agriculture and emissions, so I took FAOSTAT's emissions data for the four V4 countries and compared them. Hungary is the country I focus on.

## What I found

- **Hungary is the second-largest V4 emitter from farming, but a long way behind Poland.** In 2024 Hungary's farm emissions were about 14,313 kt CO2eq. Poland's were about 72,636 kt, Czechia's about 8,408 kt and Slovakia's about 2,513 kt. The V4 average is about 24,468 kt, so Hungary sits below it, and Poland pulls the average up.
- **Every country has cut emissions since 1993, but by very different amounts.** Hungary is down 12.7%, Poland 19.4%, Czechia 43.4% and Slovakia 61.4%. Hungary has the smallest drop of the four.
- **Hungary's decline has nearly stalled.** Over the last 10 years its emissions fell only 2.5%, against 3.0% in Czechia, 0.2% in Poland and 17.5% in Slovakia.
- **The mix of sources has shifted toward fertilizer.** In Hungary, synthetic fertilizers went from 14.6% of farm emissions in 1993 to 30.8% in 2024. Enteric fermentation (livestock digestion) dropped from 45.1% to 34.1%, and manure management from 21.1% to 13.4%.
- **Hungary now has the highest fertilizer share and the lowest livestock share of the four.** Its 2024 fertilizer share is 30.8%, against 28.3% in Czechia, 27.6% in Slovakia and 22.5% in Poland. Its enteric fermentation share is 34.1%, against 41.8% to 45.3% elsewhere.

These are descriptive results. The data shows what changed, not why, so I haven't claimed causes.

## Charts

### Emissions over time
![Agricultural emissions by country](outputs/charts/emissions_trend.png)

### Emissions indexed to 1993 = 100
This lets countries of very different sizes be compared on one scale.

![Emissions index, 1993 = 100](outputs/charts/emissions_index_1993.png)

### Where the emissions come from
![Source breakdown by country](outputs/charts/source_breakdown_stacked.png)

### Change over the last 10 years
![10-year percentage change](outputs/charts/recent_change_bar.png)

## Data

- **Source:** FAOSTAT, Climate Change: Agrifood Systems Emissions (Emissions Totals domain). Downloaded on 16 December 2026.
- **Countries:** Hungary, Poland, Czechia, Slovakia.
- **Period:** 1993 to 2024. I start in 1993 because that is the first year FAOSTAT has separate series for both Czechia and Slovakia.
- **Unit:** kt CO2eq.
- **Sources included:** enteric fermentation, manure management, synthetic fertilizers, crop residues, manure applied to soils, manure left on pasture and rice cultivation.

The raw download is in `data/raw/` and I haven't changed it.

## Method

1. Filter the raw FAOSTAT file to the four countries and the farm-gate items.
2. Drop rows with no recorded value. I didn't fill gaps or interpolate. The Change_Log sheet in the cleaned file lists everything that was removed.
3. Keep totals (Farm gate, Agrifood systems) separate from the individual sources so nothing is counted twice.
4. Calculate totals, the 1993 index, percentage changes and each source's share of the farm emissions.

The cleaned data is `data/processed/fao_emissions_v4_cleaned_v1.xlsx`. It has three sheets: Cleaned_Emissions, Change_Log and Data_Dictionary.

## Limitations

- FAOSTAT estimates mostly use standard IPCC default emission factors with national activity data. They won't match national inventories exactly.
- Czechia and Slovakia have no separate data before 1993, so I can't compare the four countries earlier than that.
- Emissions per unit of output weren't available in this FAOSTAT domain, so I only compare totals and shares.
- This is a descriptive comparison, not a causal analysis.

## Run it yourself

1. Unzip `data/raw/Emissions_Totals_E_All_Data.zip`.
2. Run `python code/process_emissions.py`.
3. The cleaned file, charts and `outputs/results_summary.json` are regenerated.

## Repository layout

```
code/        process_emissions.py
data/raw/        original FAOSTAT download
data/processed/  cleaned Excel file
outputs/         charts and results_summary.json
docs/            notes on dropped rows
```

## AI use

I used an AI agent (Hermes) to help clean the data, run the analysis and draft documentation. I chose the topic, scope and countries, and I reviewed the results before publishing.
