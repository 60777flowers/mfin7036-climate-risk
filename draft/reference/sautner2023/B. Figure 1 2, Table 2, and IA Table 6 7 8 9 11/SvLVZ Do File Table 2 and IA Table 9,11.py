# %% [markdown]
# # SetUp

# %%
import pandas as pd
import numpy as np
import os, gc
import re
#import deepdish as dd

# %%
from sklearn.feature_extraction.text import CountVectorizer
from itertools import compress
from joblib import Parallel, delayed
import multiprocessing
from datetime import datetime
import json

# %%
from itertools import compress

# %%
import pickle
import spacy
import en_core_web_sm
from torch import cudnn_convolution

# %% [markdown]
# # Path




# %% [markdown]
# # Vectorizer

# %%
nlp = spacy.load('en_core_web_sm')
tp_vectorizer = CountVectorizer(analyzer='word', strip_accents='unicode', ngram_range=(2,2),
                                 lowercase=True, stop_words='english')


# %%
### Load bigrams 
cc_bigrams = pickle.load(open('./bigrams/bigrams_07222021.pkl','rb'))
cc_bigrams = [x.lower() for x in cc_bigrams]
cc_bigrams.sort()


# %%
rg_bgs = pickle.load(open('./bigrams/regulatory_bigrams_4.pkl','rb'))
op_bgs = pickle.load(open('./bigrams/opportunity_bigrams_4.pkl','rb'))
ph_bgs = pickle.load(open('./bigrams/physical_bigrams_4.pkl','rb'))

egdata = list(pd.read_excel('./bigrams/engle_fig1.xlsx').ccv.values)
ccv = [' '.join(i.lemma_ for i in nlp(v)) for v in egdata]

# %% [markdown]
# # Score Function

# %%
def text_freq(text, textfreq, key_bigrams):
    tp_train = tp_vectorizer.fit_transform(text)
    tp_bigrams = tp_vectorizer.get_feature_names()
    tpfreq = dict(zip(tp_bigrams, list(np.sum(tp_train.toarray(),axis=0))))
    if set(tp_bigrams) & set(key_bigrams):
        for bigram in list(set(tp_bigrams) & set(key_bigrams)):
            textfreq[bigram] += tpfreq[bigram]


# %% [markdown]

# %% [markdown]
# # Load Transcripts 

# %%

## Load transcrpits (processed and NLPed)
# %%
tppath = './pseudo_transcripts'

tp_list = [file for file in os.listdir(tppath)]


# %%
tp_list.sort()

# %%
print(tp_list)


# %%
text_freq_dict = dict(zip(cc_bigrams, np.zeros(len(cc_bigrams))))
errors = {}

# %%
for tp in tp_list:
    #bigram_docfreq = dict.fromkeys(sics, np.zeros(len(ipcc_bigrams)))
    print(str(tp)+' started at '+ str(datetime.now()))
    tpdict = json.load(open(tppath+'/'+tp, 'r'))
    for tp_id, text in tpdict.items():
        try:
            text_freq(text, text_freq_dict, cc_bigrams)
        except:
            errors[tp_id] = text
    gc.collect()
json.dump(text_freq_dict, open('cc_bigram_text_frequency.json', 'w'))

# %%
textfreq_df = pd.DataFrame.from_dict(text_freq_dict, orient='index').sort_values(by=[0], ascending=False)



# %%
op_freq_dict = dict(zip(op_bgs, np.zeros(len(cc_bigrams))))
rg_freq_dict = dict(zip(rg_bgs, np.zeros(len(cc_bigrams))))
ph_freq_dict = dict(zip(ph_bgs, np.zeros(len(cc_bigrams))))

# %%
errors={}

# %%
for tp in tp_list:
    #bigram_docfreq = dict.fromkeys(sics, np.zeros(len(ipcc_bigrams)))
    print(str(tp)+' started at '+ str(datetime.now()))
    tpdict = json.load(open(tppath+'/'+tp, 'r'))
    for tp_id, text in tpdict.items():
        try:
            text_freq(text, op_freq_dict, op_bgs)
            text_freq(text, rg_freq_dict, rg_bgs)
            text_freq(text, ph_freq_dict, ph_bgs)
        except:
            errors[tp_id] = text
    gc.collect()
json.dump(op_freq_dict, open('op_bigram_text_frequency.json', 'w'))
json.dump(rg_freq_dict, open('rg_bigram_text_frequency.json', 'w'))
json.dump(ph_freq_dict, open('ph_bigram_text_frequency.json', 'w'))

# %%
textfreq_op_df = pd.DataFrame.from_dict(op_freq_dict, orient='index').sort_values(by=[0], ascending=False)
textfreq_rg_df = pd.DataFrame.from_dict(rg_freq_dict, orient='index').sort_values(by=[0], ascending=False)
textfreq_ph_df = pd.DataFrame.from_dict(ph_freq_dict, orient='index').sort_values(by=[0], ascending=False)

# %% Create Table 2 
textfreq_df.head(100).to_csv('top100expo.csv', index=True)


# %% Create IA Table 9
textfreq_op_df.head(100).to_csv('top100opp.csv', index=True)
textfreq_rg_df.head(100).to_csv('top100reg.csv', index=True)
textfreq_ph_df.head(50).to_csv('top50phy.csv', index=True)

# %% Create IA Table 11
eg_freq_dict = dict(zip(ccv, np.zeros(len(ccv))))
for tp in tp_list:
    #bigram_docfreq = dict.fromkeys(sics, np.zeros(len(ipcc_bigrams)))
    print(str(tp)+' started at '+ str(datetime.now()))
    tpdict = json.load(open(tppath+'/'+tp, 'r'))
    for tp_id, text in tpdict.items():
        try:
            text_freq(text, eg_freq_dict, ccv)
        except:
            errors[tp_id] = text
    gc.collect()
json.dump(eg_freq_dict, open('engel_bigram_text_frequency.json', 'w'))

eg_freq_df = pd.DataFrame.from_dict(eg_freq_dict, orient='index').sort_values(by=[0], ascending=False)
eg_freq_df.head(100).to_csv('top100engle.csv', index=True)

