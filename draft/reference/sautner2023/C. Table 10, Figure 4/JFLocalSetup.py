'''
@author: Grigory Vilkov for the project
Sautner, Zacharias and van Lent, Laurence and Vilkov, Grigory and Zhang, Ruishen, Firm-level Climate Change Exposure.
European Corporate Governance Institute – Finance Working Paper No. 686/2020
Accounting for Transparency Working Paper Series No. TRR 266,
Journal of Finance, forthcoming,
Available at SSRN: https://ssrn.com/abstract=3642508 or http://dx.doi.org/10.2139/ssrn.3642508
'''

from JFImports import *

# some options and definitions for the project
idx = pd.IndexSlice


class LocalRoot:
    if my_system.node=='XXX':
        localpath_dropbox = ''
    else:
        localpath_dropbox = ''
        pass

class Options:
    datayear  = ''
    wrds_user = 'XXX'
    pass


class LocalPaths:
    path_input = LocalRoot.localpath_dropbox + 'Data/'
    path_output = LocalRoot.localpath_dropbox + 'Data/'
    path_matlab = LocalRoot.localpath_dropbox + 'Analysis/CCJFFinal/GOS2016_Matlab/'

    path_input = Path(path_input)
    path_output = Path(path_output)
    path_matlab = Path(path_matlab)


class FileNames:
    fn_ff_factors = LocalPaths.path_input / Options.datayear / 'ff_factors.csv'
    fn_monthly = LocalPaths.path_input / Options.datayear / 'monthly_data_cc.h5'
    # a reduced fundamentals file containing only the btmlog
    fn_fundam = LocalPaths.path_input / Options.datayear / 'fundamentals_annualfile.h5'
    # PERMNOs for the sample used -- SP500 components as described in the paper
    fn_spxcomponents_permno = LocalPaths.path_input / Options.datayear / 'spx_comp_permno.csv'

    # data not provided due to copyright / not needed for replication of the final results
    fn_firmquarter_scores = LocalPaths.path_input / Options.datayear / 'firmquarter_scores_07292021.csv'
    fn_transcript_scores = LocalPaths.path_input / Options.datayear / 'transcript_scores_07292021.csv'
    fn_quartcc = LocalPaths.path_input / Options.datayear / 'quarterly_data_cc.h5'
    fn_quartoi = LocalPaths.path_input / Options.datayear / 'quarterly_data_oi.h5'

    fn_retdata = LocalPaths.path_input / 'retdata.h5'
    fn_qmom = LocalPaths.path_input / Options.datayear / 'qmom.h5'
    fn_pmom = LocalPaths.path_input / Options.datayear / 'pmom.h5'
    fn_spxcomponents = LocalPaths.path_input / Options.datayear / 'dsp500list2020.csv'
    fn_meta = LocalPaths.path_input / Options.datayear / 'Markus Schwedeler - metadata.csv'


if __name__ == '__main__':
    pass
