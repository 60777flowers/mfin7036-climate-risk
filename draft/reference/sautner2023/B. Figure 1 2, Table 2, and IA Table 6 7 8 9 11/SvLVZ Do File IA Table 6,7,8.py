# %%
import pandas as pd
import numpy as np
import gc, os
import math 

# %% [markdown]
# # Load data
# %%

# %%
df = pd.read_csv('./data/pseudo_transcript_score.csv')

# %%
df = df[df.year>= 2002]

# %%
df['firmyearid'] =  df.groupby(['isin','year']).ngroup()    

# %%
df = df[df.groupby(['headquarterscountry'])['firmyearid'].transform('nunique') > 150]

# %%
df = df[df.sic<9000]

# %% [markdown]
# # Tabulate

# %%
df['cc'] = 1*(df.cc_expo_ew > 0)

# %%
byyear = df.groupby('year').agg({'cc':['sum', 'count']}).reset_index()

# %%
df['sic2'] = np.floor(df.sic /100)

# %%
bysic = df.groupby('sic2').agg({'cc':['sum', 'count']}).reset_index()

# %%
bycountry = df.groupby('headquarterscountry').agg({'cc':['sum', 'count']}).reset_index()

# %%
## Load sic 2 names
sic2 = pd.read_excel('./data/sic2.xlsx')


# %%
sic2.sic2 = sic2.sic2.astype(float)

# %%
bysic = pd.merge(bysic, sic2, how='inner', on=['sic2'])

# %%
bysic.columns = ['sic2', 'sic2_y','ccsum', 'count', 'sic2_name']

# %%

# %%
###Produce IA Tables 6, 7, 8 
byyear.to_excel('byyear.xlsx')
bycountry.to_excel('by_country.xlsx')
bysic.to_excel('by_sic.xlsx')

# %%



