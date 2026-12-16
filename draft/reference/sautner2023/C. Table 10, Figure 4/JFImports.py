import numpy as np
import pandas as pd
import itertools
import datetime
import time
import wrds

import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import matplotlib.dates as mdates
from statsmodels.tsa.ar_model import AutoReg
import pandas_datareader.data as web
from scipy.stats.mstats import winsorize
from sklearn.preprocessing import PowerTransformer, StandardScaler
from pathlib import Path

from scipy.io import savemat

import warnings
warnings.filterwarnings('ignore')

import platform

# can be used to switch the root folder in JFLocalSetup.py
my_system = platform.uname()


if __name__ == '__main__':
    pass
