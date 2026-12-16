# %%
import pandas as pd
import numpy as np
import os
import csv
import re
import spacy
import en_core_web_sm

# %%
import pickle
import json
from itertools import compress

# %%
from sklearn.feature_extraction.text import CountVectorizer

# %%
import random
import gc
from sklearn.utils import shuffle
from collections import Counter
import shutil


# %%
import seaborn as sns
import matplotlib.pyplot as plt



# %%

hamaterial = pd.read_csv('./audit/Human Audit Backend Data.csv')
hamaterial.head()

# %%
# %%
results = os.listdir('./audit/audit results')

# %%
audit_result = pd.DataFrame(columns=['transcript_id','code','confidence','auditor'])

# %%
for result in results:
    auditor = result.split('_')[2]
    data = pd.read_excel('./audit/audit results/'+result)
    data['auditor'] = auditor
    data.columns = data.columns.str.lower()
    audit_result = audit_result.append(data[['transcript_id','code','confidence','auditor']])


# %%
audit_result = pd.merge(hamaterial[['transcript_id','year','quarter','sic','cc_expo_ew','decile_ew']],audit_result, how='inner', on=['transcript_id'])
# %%
audit_result.shape
# %%
audit_result.code = pd.to_numeric(audit_result.code, errors='coerce')
audit_result.confidence = pd.to_numeric(audit_result.confidence, errors='coerce')

# %%
audit_result.loc[audit_result.code>1,'code'] = np.nan

# %%
audit_result['CCExposure > 0?'] = audit_result.cc_expo_ew>0

# %%
audit_result[pd.isna(audit_result.decile_ew)].describe()

# %%
audit_result.decile_ew = audit_result.decile_ew.fillna(-1)

# %%
audit_result.decile_ew = audit_result.decile_ew +1

# %%

# %%
audit_gp = audit_result.groupby(['decile_ew']).agg({'code':'mean','cc_expo_ew':np.median}).reset_index()

# %%
plotdata = audit_result.melt(id_vars='decile_ew', value_vars=['cc_expo_ew','code'], value_name = 'cc_metrics')

# %%
deciles = ["Non CCExposure", '1st', '2nd', '3rd', '4th', '5th', '6th', '7th', '8th', '9th','10th']

# %%
labels = [ deciles[i]+'\n'+ str(np.round(audit_gp.cc_expo_ew*1000, 3)[i]) for i in range(0,11)]

# %%
labels

# %%
sns.set(font_scale = 1.5, style='white')
plt.figure(figsize=(16, 10))
ax = sns.regplot(data = audit_result, x="decile_ew", y="code", scatter="",logistic=True)
ax.set(xlabel='Deciles of the CCExposure distribution', ylabel="""CCAudit""")
ax.set_yticks([0,1])
ax.set_xticks(range(0,11))
ax.set_xticklabels(labels = labels)
plt.savefig('audit.png')
plt.show()





# %%
