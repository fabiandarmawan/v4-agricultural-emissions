import os
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = os.getcwd()
raw_path = os.path.join(ROOT, 'data/raw/Emissions_Totals_E_All_Data.csv')
processed_excel = os.path.join(ROOT, 'data/processed/fao_emissions_v4_cleaned_v1.xlsx')

# 1. Load Data
df = pd.read_csv(raw_path, encoding='latin1')

v4_countries = ['Hungary', 'Poland', 'Czechia', 'Slovakia']
elements_of_interest = ['Emissions (CO2eq) (AR5)', 'Emissions (CH4)', 'Emissions (N2O)']
items_of_interest = ['Enteric Fermentation', 'Manure Management', 'Synthetic Fertilizers', 'Crop Residues', 'Manure applied to Soils', 'Manure left on Pasture', 'Rice Cultivation', 'Farm gate', 'Agrifood systems']

mask = (df['Area'].isin(v4_countries) & df['Element'].isin(elements_of_interest) & df['Item'].isin(items_of_interest))
sub_df = df[mask].copy()

year_cols = [c for c in sub_df.columns if c.startswith('Y') and c[1:].isdigit() and int(c[1:]) >= 1990]
id_vars = ['Area Code', 'Area', 'Item Code', 'Item', 'Element Code', 'Element', 'Unit']
melted = sub_df.melt(id_vars=id_vars, value_vars=year_cols, var_name='Year_Col', value_name='Value')
melted['Year'] = melted['Year_Col'].str.replace('Y', '').astype(int)
melted.drop(columns=['Year_Col'], inplace=True)
cleaned = melted.dropna(subset=['Value']).copy()

# 2. Save cleaned Excel & Change Log
wb = openpyxl.Workbook()
ws_data = wb.active
ws_data.title = 'Cleaned_Emissions'
ws_data.append(cleaned.columns.tolist())
for row in cleaned.itertuples(index=False): ws_data.append(list(row))

ws_log = wb.create_sheet(title='Change_Log')
ws_log.append(['Step', 'Description', 'Rows_Before', 'Rows_After', 'Rationale'])
log_data = [
    [1, 'Filter raw data for V4 countries/items/elements', len(df), len(sub_df), 'Scope restriction.'],
    [2, 'Melt wide year columns to long format', len(sub_df) * len(year_cols), len(melted), 'Standardize format.'],
    [3, 'Drop missing (NaN) emission values', len(melted), len(cleaned), 'No imputation.']
]
for row in log_data: ws_log.append(row)

ws_dict = wb.create_sheet(title='Data_Dictionary')
ws_dict.append(['Column_Name', 'Data_Type', 'Description'])
dict_data = [['Area', 'String', 'Country Name'], ['Item', 'String', 'Source'], ['Element', 'String', 'Metric'], ['Unit', 'String', 'Unit'], ['Value', 'Float', 'Emissions'], ['Year', 'Integer', 'Year']]
for row in dict_data: ws_dict.append(row)

for ws in wb.worksheets:
    for col in ws.columns:
        ws.column_dimensions[get_column_letter(col[0].column)].width = 15
wb.save(processed_excel)

# 3. Analysis
farm_gate_co2 = cleaned[(cleaned['Item'] == 'Farm gate') & (cleaned['Element'] == 'Emissions (CO2eq) (AR5)')]
pivot_emissions = farm_gate_co2.pivot(index='Year', columns='Area', values='Value').dropna()
latest_year = int(pivot_emissions.index.max())
base_year = int(pivot_emissions.index.min())

index_series = pivot_emissions / pivot_emissions.loc[base_year] * 100
pivot_emissions['V4_Average'] = pivot_emissions[v4_countries].mean(axis=1)

def get_pct_change(s, b, l): return (s.loc[l] - s.loc[b]) / s.loc[b] * 100
def get_10yr_change(s, l): return (s.loc[l] - s.loc[l-10]) / s.loc[l-10] * 100 if (l-10) in s.index else 0

results = {'Hungary_V4_Context': {}}
for country in v4_countries:
    s = pivot_emissions[country]
    rank = pivot_emissions.loc[latest_year, v4_countries].rank(ascending=False).loc[country]
    results['Hungary_V4_Context'][country] = {
        'Total_Emissions_Latest': float(s.loc[latest_year]),
        'Rank_Among_V4': int(rank),
        'Pct_Change_1993_Latest': float(get_pct_change(s, base_year, latest_year)),
        'Recent_10yr_Change': float(get_10yr_change(s, latest_year))
    }

source_items = ['Enteric Fermentation', 'Manure Management', 'Synthetic Fertilizers', 'Crop Residues', 'Manure applied to Soils', 'Manure left on Pasture', 'Rice Cultivation']
source_sub = cleaned[(cleaned['Item'].isin(source_items)) & (cleaned['Element'] == 'Emissions (CO2eq) (AR5)') & (cleaned['Year'].isin([1993, 2000, 2010, latest_year]))]
source_shares = {}
for country in v4_countries:
    country_yr = {}
    for yr in [1993, 2000, 2010, latest_year]:
        yr_df = source_sub[(source_sub['Area'] == country) & (source_sub['Year'] == yr)]
        tot = yr_df['Value'].sum()
        country_yr[str(yr)] = {item: float(yr_df[yr_df['Item']==item]['Value'].sum() / tot * 100) for item in source_items if tot > 0}
    source_shares[country] = country_yr
results['source_shares'] = source_shares

with open(os.path.join(ROOT, 'outputs/results_summary.json'), 'w') as f:
    json.dump(results, f, indent=2)

# 4. Charts
# Chart 1: Trend
fig, ax = plt.subplots(figsize=(10,6))
for country in v4_countries: ax.plot(pivot_emissions.index, pivot_emissions[country], label=country)
ax.plot(pivot_emissions.index, pivot_emissions['V4_Average'], label='V4 Average', linestyle='--')
ax.set_title('Agricultural GHG Emissions (Farm Gate, kt CO2eq), 1993-2024')
ax.legend(); plt.tight_layout()
plt.savefig(os.path.join(ROOT, 'outputs/charts/emissions_trend.png'), dpi=300); plt.close()

# Chart 2: Index (1993 = 100)
fig, ax = plt.subplots(figsize=(10,6))
for country in v4_countries: ax.plot(index_series.index, index_series[country], label=country)
ax.set_title(f'Agricultural Emissions Index ({base_year} = 100), {base_year}-{latest_year}')
ax.set_ylabel(f'Index ({base_year} = 100)')
ax.legend(); plt.tight_layout()
plt.savefig(os.path.join(ROOT, 'outputs/charts/emissions_index_1993.png'), dpi=300); plt.close()

# Chart 3: Stacked Bar source breakdown latest year
fig, ax = plt.subplots(figsize=(12, 6))
latest_shares = pd.DataFrame([source_shares[c][str(latest_year)] for c in v4_countries], index=v4_countries).T
latest_shares.plot(kind='bar', stacked=True, ax=ax)
ax.set_title(f'Share of Agricultural GHG Emissions by Source ({latest_year})')
ax.set_ylabel('Percentage Share (%)')
plt.tight_layout()
plt.savefig(os.path.join(ROOT, 'outputs/charts/source_breakdown_stacked.png'), dpi=300); plt.close()

# Chart 4: Recent Change
fig, ax = plt.subplots(figsize=(8,5))
change_vals = [results['Hungary_V4_Context'][c]['Recent_10yr_Change'] for c in v4_countries]
ax.bar(v4_countries, change_vals)
ax.set_title('Recent Change (Last 10 Years, %)')
ax.set_ylabel('Percentage Change (%)')
plt.tight_layout()
plt.savefig(os.path.join(ROOT, 'outputs/charts/recent_change_bar.png'), dpi=300); plt.close()

print("Pipeline execution complete.")
