# %%
from random import seed
import pandas as pd
import numpy as np
import os, gc
import deepdish as dd
import json
import pickle


# %%

# %%
crq = pd.read_csv('./data/pseudo_firmquarter_scores.csv')
seedq = pd.read_csv('./data/pseudo_firmquarter_seed_score.csv')

# %%
checkseedq = pd.merge(crq[['isin','year','quarter','cc_expo_ew','op_expo_ew','rg_expo_ew','ph_expo_ew']], seedq[['isin','year','quarter','cc_expo_seed','op_expo_seed','rg_expo_seed','ph_expo_seed']],\
    how='inner', on=['isin', 'year', 'quarter'])

# %% Get summary stats
checkseedq[['cc_expo_ew','op_expo_ew','rg_expo_ew','ph_expo_ew','cc_expo_seed','op_expo_seed','rg_expo_seed','ph_expo_seed']].describe().T

# %%Get correaltions
checkseedq[['cc_expo_ew','op_expo_ew','rg_expo_ew','ph_expo_ew','cc_expo_seed','op_expo_seed','rg_expo_seed','ph_expo_seed']].corr()

# %%
checkseedq_cc = checkseedq[checkseedq.cc_expo_ew>0]
checkseedq_op = checkseedq[checkseedq.op_expo_ew>0]
checkseedq_rg = checkseedq[checkseedq.rg_expo_ew>0]
checkseedq_ph = checkseedq[checkseedq.ph_expo_ew>0]


# %%
checkseedq_cc['cc_expo_decile'] = pd.qcut(checkseedq_cc.cc_expo_ew, 10, labels = False)
checkseedq_op['op_expo_decile'] = pd.qcut(checkseedq_op.op_expo_ew, 10, labels = False)
checkseedq_rg['rg_expo_decile'] = pd.qcut(checkseedq_rg.rg_expo_ew, 10, labels = False)
checkseedq_ph['ph_expo_decile'] = pd.qcut(checkseedq_ph.ph_expo_ew, 10, labels = False)


# %%
(checkseedq_cc.groupby(['cc_expo_decile']).cc_expo_seed.agg(lambda x: x.eq(0).sum())/checkseedq_cc.groupby(['cc_expo_decile']).cc_expo_seed.count()).reset_index().to_excel('cc.xlsx')

# %%
(checkseedq_op.groupby(['op_expo_decile']).op_expo_seed.agg(lambda x: x.eq(0).sum())/checkseedq_op.groupby(['op_expo_decile']).op_expo_seed.count()).reset_index().to_excel('op.xlsx')

# %%
(checkseedq_rg.groupby(['rg_expo_decile']).rg_expo_seed.agg(lambda x: x.eq(0).sum())/checkseedq_rg.groupby(['rg_expo_decile']).rg_expo_seed.count()).reset_index().to_excel('rg.xlsx')

# %%
(checkseedq_ph.groupby(['ph_expo_decile']).ph_expo_seed.agg(lambda x: x.eq(0).sum())/checkseedq_ph.groupby(['ph_expo_decile']).ph_expo_seed.count()).reset_index().to_excel('ph.xlsx')

#