#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Jun 10 22:43:31 2020

@author: Grigory Vilkov for the project
Sautner, Zacharias, Laurence van Lent, Grigory Vilkov, and Ruishen Zhang, Firm-level Climate Change Exposure
The Journal of Finance, forthcoming
Available at SSRN: https://ssrn.com/abstract=3642508 or http://dx.doi.org/10.2139/ssrn.3642508

The script prepares the data and exports it to Matlab .mat format to be
processed in Matlab using the adapted code accompanying the paper
TIME-VARYING RISK PREMIUM IN LARGE CROSS-SECTIONAL EQUITY DATASETS
by P.Gagliardini, E.Ossola, O.Scaillet
Econometrica, Volume 84, Issue 3, May 2016, Pages 985-1046
https://doi.org/10.3982/ECTA11069
"""

from JFLocalSetup import *

################################################
# print current state of LocalOptions
for k, v in vars(Options).items():
    if not k.startswith('__'):
        print(k, v)
################################################


# %%
''' 
******************************************************************************************
******* EXPORT DATA TO MATLAB TO RUN PREMIUM ESTIMATION USING GAGLIARDINI ET AL (2016) ***
******************************************************************************************
'''

ReturnSpace = 'SP500'

main_meta = ['date', 'year', 'month', 'gvkey', 'permno', 'ret']
ccvars = ['cc_expo_ew']

# read only the necessary columns to reduce space
dataf = pd.read_hdf(FileNames.fn_monthly, key='crspm_ret_cc')[main_meta + ccvars]
dataf = dataf.reset_index()
dataf = dataf[dataf.dtm < 202101]
dataf.sort_values(by=['isin', 'dtm'], inplace=True)

# fill in
dataf[ccvars] = dataf.groupby(by='isin')[ccvars].fillna(method='ffill', limit=3)

# % CLIMATE FACTOR
meta_cols = ['isin', 'date', 'dtm']
vars4fact = ccvars

data_norm = dataf[meta_cols + vars4fact].copy()
temp = data_norm.groupby(by=['dtm'])[vars4fact].sum()
temp = temp[temp.index > 200111]

# use AR model
fz = []
for z in temp.columns:
    ar_model = AutoReg(temp[z], lags=1).fit()
    fz.append(ar_model.resid)

# concat all
f = pd.concat(fz, axis=1)
f.columns = ccvars
# scale
f = f[f.index > 200112]
f.index = pd.to_datetime(f.index, format="%Y%m").to_period('M')
f[:] = StandardScaler().fit_transform(f.values) / np.sqrt(12) / 10

fdiff = temp.diff().dropna() / np.sqrt(12) / 10
fdiff.index = pd.to_datetime(fdiff.index, format="%Y%m").to_period('M')
fdiff[:] = StandardScaler().fit_transform(fdiff.values) / np.sqrt(12) / 10
########## ########## ##########

# either download the factors from Kenneth French DataLibrary,
# or used the supplied file

# ff = [
#     ['F-F_Research_Data_Factors', 'ff'],
#     ['F-F_Momentum_Factor', 'ff4'],
#     ['F-F_Research_Data_5_Factors_2x3', 'ff5']
# ]
# 
# fact = pd.DataFrame()
# for z in ff:
#     ds = web.DataReader(z[0], 'famafrench', start=2002)
#     indold = fact.columns
#     indnew = ds[0].columns.difference(indold)
#     fact = pd.concat([fact, ds[0].loc[:, indnew] / 100], axis=1)
# 
# fact.columns = [z.strip() for z in fact.columns]
# fact = fact[['Mkt-RF', 'SMB', 'HML', 'Mom', 'CMA', 'RMW', 'RF']]
# fact.rename(columns={'Mkt-RF': 'MKTRF', 'Mom': 'MOM'}, inplace=True)

# ###############################################
# # factors downloaded and saved on July 22, 2022
# fact.to_csv(FileNames.fn_ff_factors, index = True)

fact = pd.read_csv(FileNames.fn_ff_factors).set_index('Date')
fact.index = pd.to_datetime(fact.index, format="%Y-%m").to_period('M')

# %%
# ************************************
# ******** save files : RETURN ******
# ************************************
# restrict to SP500 only
sp500permnos = pd.read_csv(FileNames.fn_spxcomponents_permno, header=None).values.flatten()

goods = dataf.loc[:, 'permno'].isin(sp500permnos)
datam = dataf.loc[goods, :].reset_index()

# ADD FUNDAMEMNTALS
fundvars = ['btmlog']
funda_meta = ['permno', 'dtm_start']
fu = pd.read_hdf(FileNames.fn_fundam, key='funda')[funda_meta + fundvars]

datam = pd.merge(datam, fu, how='left', left_on=['permno', 'dtm'], right_on=['permno', 'dtm_start']).drop(
    columns=['dtm_start'])

# forward fill the fundamental variables for up to 12 months
datam = datam.sort_values(by=['isin', 'dtm'])
datam[fundvars] = datam.groupby(by=['isin'])[fundvars].fillna(method='ffill', limit=12)

rets = datam.pivot(index='dtm', columns=['isin'], values=['ret'])
rets.index = pd.to_datetime(rets.index, format="%Y%m").to_period('M')
rets = rets['2002-01':]

btm = datam.pivot(index='dtm', columns=['isin'], values=['btmlog'])
btm.index = pd.to_datetime(btm.index, format="%Y%m").to_period('M')
btm = btm['2002-01':]

btma = btm.values
ret = rets.values

bads = np.isnan(btma + ret)
selstocks = bads.sum(axis=0) < 200
btma[bads] = 0
ret[bads] = 0

bads = bads[:, selstocks]
ret = ret[:, selstocks]
btma = btma[:, selstocks]

T, na = btma.shape
I = (~bads).astype(float)
Ti = (I).sum(axis=0)[:, None]

mdict = {'R': ret, 'BM': btma, 'n': float(na), 'T': float(T), 'Ti': Ti, 'I': I}
savemat(LocalPaths.path_matlab / f'Wspace_{ReturnSpace}_JF.mat', mdict)

# ************************************
# ***save files : Rf + factors ******
# ************************************
Rf = fact.loc[rets.index, 'RF'].values[:, None]
mdict = {'Rf': Rf}
savemat(LocalPaths.path_matlab / 'RiskFree2002_21_JF.mat', mdict)

cc_fact = ['cc_expo_ew']
ff_fact = ['MKTRF', 'SMB', 'HML', 'MOM', 'CMA', 'RMW']

F = fact.loc[rets.index, ff_fact].values[:, None]
FC = f.loc[rets.index].values[:, None]
FCdiff = fdiff.loc[rets.index].values[:, None]

mdict = {'F': F, 'FC': FC, 'FCdiff': FCdiff, 'Fnames': ff_fact, 'FCnames': cc_fact}
savemat(LocalPaths.path_matlab / 'Wspace_Fact2002_21_JF.mat', mdict)

#######################################

# ************************************
# ***save files : instruments  ******
# ************************************
ds = web.DataReader('T10Y3MM', 'fred', start=2001)  # 10y - 3m
ds.index = ds.index.to_period('M')
TermSpread = ds.loc[rets.index, :].values[:, None] / 100
ds0 = web.DataReader('BAA10YM', 'fred', start=2001)
ds1 = web.DataReader('AAA10YM', 'fred', start=2001)
ds0.index = ds0.index.to_period('M')
ds1.index = ds1.index.to_period('M')
ds0 = ds0.loc[rets.index, :]
ds1 = ds1.loc[rets.index, :]
DefSpread = (ds0.values - ds1.values)[:, None] / 100

mdict = {'TermSpread': TermSpread, 'DefSpread': DefSpread}
savemat(LocalPaths.path_matlab / 'Wspace_Instrum2002_21_JF.mat', mdict)
#####################################

'''
******************************************************************************************
*********************** PROCESS THE DATA IN MATLAB (AAA_GOS_main_JF.m) *******************
*********************** LOAD AND ANALYZE THE OUTPUT **************************************
******************************************************************************************
'''

# %% *************************************
# ****** LOAD AND ANALYZE RISK PREMIUMS **
# ****** CODE FOR TABLE 10 AND FIGURE 4 **
# ****************************************
rpall = pd.DataFrame()

setup = 3
data = 4
cc = 'cc_expo_ew' + '_diff'
Ksel = [1, 2, 3, 4]
fn = '4f'

fnames = ['MKTRF', 'SMB', 'HML', 'MOM', 'CMA', 'RMW']
fcurr = [fnames[i - 1] for i in Ksel] + [cc]

# download the Matlab results
rp = pd.read_csv(LocalPaths.path_matlab / f'AJF_Results/{fn}{cc}_data{data}_rp.csv', header=None)
rp.columns = fcurr
rp.index = rets.index[1:]
rpall.loc[:, fn] = rp.iloc[:, -1].values
rpall.index = rp.index

tab3 = pd.read_csv(LocalPaths.path_matlab / f'AJF_Results/{fn}{cc}_data{data}_table3.csv', header=None)
tab3.columns = ['f', 'flb', 'fub', 'nu', 'nulb', 'nuub']
tab3.loc[:, 'fse'] = (tab3.loc[:, 'fub'] - tab3.loc[:, 'flb']) / 2 / 1.96
tab3.loc[:, 'nuse'] = (tab3.loc[:, 'nuub'] - tab3.loc[:, 'nulb']) / 2 / 1.96
tab3.loc[:, 'ftstat'] = tab3.loc[:, 'f'] / tab3.loc[:, 'fse']
tab3.loc[:, 'nutstat'] = tab3.loc[:, 'nu'] / tab3.loc[:, 'nuse']
tab3.loc[:, ['f', 'fse', 'nu', 'nuse', 'ftstat', 'nutstat', 'flb', 'fub', 'nulb', 'nuub']].to_csv(
    LocalPaths.path_matlab / f'AJF_Results/{fn}{cc}_data{data}_table3Latex.csv')

fig = plt.figure(figsize=(9, 6))  # w/h
ax = fig.add_subplot(111)
ax.plot(rp.index.to_timestamp(), rp.loc[:, cc].values, linewidth=2, label=f'CCEXPOSURE Premium')
ax.plot(rp.index.to_timestamp(), np.ones(len(rp)) * rp.loc[:, cc].values.mean(), color='red', linewidth=1,
        label='Average Premium')
ax.plot(rp.index.to_timestamp(), np.zeros(len(rp)), color='black', linewidth=1)
legend = ax.legend(shadow=False, fontsize='large')

# # format the ticks
years = mdates.YearLocator(1)  # every year
years_fmt = mdates.DateFormatter('%Y')
ax.xaxis.set_major_locator(years)
ax.xaxis.set_major_formatter(years_fmt)

ax.set_ylabel('Risk Premium, % p.a.')
ax.set_xlabel('Date')
ax.grid()
plt.xticks(rotation=45)
fn_pic = LocalPaths.path_matlab / f'AJF_Results/CCRiskPremium_data{data}_fact{fn + cc}.pdf'
plt.savefig(fn_pic, bbox_inches='tight')
plt.show()
