
 
**************************************************************************************************************************************************************
**************************************************************************************************************************************************************
************************************************************ A N A L Y S I S *********************************************************************************
**************************************************************************************************************************************************************
**************************************************************************************************************************************************************

*___________________________________________________________________________________________________
* 									GENERAL INFORMATION
*___________________________________________________________________________________________________

* Sautner, Zacharias, Laurence van Lent, Grigory Vilkov, and Ruishen Zhang, Firm-level Climate Change Exposure
* The Journal of Finance, forthcoming
* Available at SSRN: https://ssrn.com/abstract=3642508 or http://dx.doi.org/10.2139/ssrn.3642508
* This script prepares the main tables and figures and provides information of the scripts used for other tables and figures not included in this file.
* Analysis perfomed in Stata/SE 17.0 (64-bit)

*-------------------------------------------------------------------------------
***                            F1: HUMAN AUDIT EVIDENCE                      ***
*-------------------------------------------------------------------------------

* Note: Code in Python for Figure: See "SvLVZ Do File Figure 1.py"

*-------------------------------------------------------------------------------
***                      F2: SCARCITY OF CCEXPOSURE INITIAL                  ***
*-------------------------------------------------------------------------------

* Note: Code in Python to create for Figure: See "SvLVZ Do File Figure 2.py", then use the data in STATA to generate the figure

use SvLVZ_Figure2.dta, clear

*** Panel A

graph bar ccexposure0in  , over(decileofexposurevariable, relabel(1 "Low" 10 "High") ) ytitle("Perc. of Obs. with {it:Exposure{superscript:Initial}}=0") legend(label(1 "{it:CCExposure}") ) title("Comparison with Approach Using Initial Keywords Only") subtitle("By {it:CCExposure} Decile") graphregion(color(white)) bgcolor(white) 
graph save figure2a, replace

*** Panel B

graph bar ccexposureopp0in ccexposurereg0in ccexposurephy0in , over(decileofexposurevariable, relabel(1 "Low" 10 "High") ) ytitle("Perc. of Obs. with {it:Exposure{superscript:Opp/Reg/Phy Initial}}=0") legend(label(1 "{it:CCExposure{superscript:Opp}}") label(2 "{it:CCExposure{superscript:Reg}}") label(3 "{it:CCExposure{superscript:Phy}}")) title("Comparison with Approach Using Initial Keywords Only") subtitle("By {it:CCExposure{superscript:Opp}}, {it:CCExposure{superscript:Reg}, {it:CCExposure{superscript:Phy}}} Decile") graphregion(color(white)) bgcolor(white) 
graph save figure2b, replace

*-------------------------------------------------------------------------------
***                      F3: CC MEASURES BY INDUSTRY OVER TIME               ***
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

*** Panel A: CC Exposure, Top 10 (based on Means, see Table 3)
sort sic2 year 
preserve

keep if sic2==49 | sic2==16 | sic2==17 | sic2==37 | sic2==36 | sic2==12 | sic2==29 | sic2==41 | sic2==55 | sic2==33

collapse (mean) cc_expo_ew, by(year) 

tsset year,yearly

graph twoway tsline cc_expo_ew, xaxis(1 2) xlabel(2005 `""EU Em.""Trading Est./""Hurricane""Katrina""' 2009 `""Copenhagen" "Summit""' 2012 `""Doha" "Summit""' 2015 `""Paris""Agreement/""Hurricane""Sandy""' 2017 `""Hurricane""Harvey""', axis(2)  labsize(small)) xlabel(2002(2)2020, axis(1) labsize(small))  ytitle("{it:CCExposure}") title("{it:CCExposure} Top 10 Industries") tline(2005 2009 2012 2015 2017) xtitle("") graphregion(color(white)) bgcolor(white)
graph save figure3a, replace

restore

*** Panel B: CC Exposure Opp, Top 10 (based on Means, see Table 3)

sort sic2 year 
preserve

keep if sic2==49 | sic2==16 | sic2==17 | sic2==36 | sic2==37 | sic2==55 | sic2==29 | sic2==35 | sic2==75 | sic2==87

collapse (mean) op_expo_ew, by(year) 
tsset year,yearly

graph twoway tsline op_expo_ew, xaxis(1 2) xlabel(2005 `""EU Em.""Trading" "Est.""' 2009 `""Copenhagen" "Summit""' 2012 `""Doha" "Summit""' 2015 `""Paris""Agree-" "ment""' 2017 `""Trump" "Paris" "Withdr.""', axis(2)  labsize(small)) xlabel(2002(2)2020, axis(1) labsize(small))  ytitle("{it:CCExposure{superscript:Opp}}") title("{it:CCExposure{superscript:Opp}} Top 10 Industries") tline(2005 2009 2012 2015 2017) xtitle("") graphregion(color(white)) bgcolor(white)
graph save figure3b, replace

restore

*** Panel C: CC Exposure: Reg, Top 10 (based on Means, see Table 3)

sort sic2 year 
preserve

keep if sic2==49 | sic2==12 | sic2==29 | sic2==32 | sic2==10| sic2==33 | sic2==37 | sic2==35 | sic2==24 | sic2==16

collapse (mean) rg_expo_ew, by(year) 
tsset year,yearly

graph twoway tsline rg_expo_ew, xaxis(1 2) xlabel(2005 `""EU Em.""Trading" "Est.""' 2009 `""Copenhagen" "Summit""' 2012 `""Doha" "Summit""' 2015 `""Paris""Agree-" "ment""' 2017 `""Trump" "Paris" "Withdr.""', axis(2)  labsize(small)) xlabel(2002(2)2020, axis(1) labsize(small))  ytitle("{it:CCExposure{superscript:Reg}}") title("{it:CCExposure{superscript:Reg}} Top 10 Industries") tline(2005 2009 2012 2015 2017) xtitle("") graphregion(color(white)) bgcolor(white)
graph save figure3c, replace

restore

*** Panel D: CC Exposure: Phy, Top 10 (based on Means, see Table 4)

sort sic2 year 
preserve

keep if sic2==41 | sic2==26 | sic2==24 | sic2==49 | sic2==14 | sic2==12 | sic2==64 | sic2==10 | sic2==15 | sic2==35

collapse (mean) ph_expo_ew, by(year) 
tsset year,yearly

graph twoway tsline ph_expo_ew, xaxis(1 2) xlabel(2005 `""Hurricane""Katrina""' 2012 `""Hurricane""Sandy""' 2017 `""Hurricane""Harvey""', axis(2)  labsize(small)) xlabel(2002(2)2020, axis(1) labsize(small))  ytitle("{it:CCExposure{superscript:Phy}}") title("{it:CCExposure{superscript:Phy}} Top 10 Industries") tline(2005 2012 2017) xtitle("") graphregion(color(white)) bgcolor(white)
graph save figure3d, replace

*-------------------------------------------------------------------------------
***                           F4: RISK PREMIUM OVER TIME                     ***
*-------------------------------------------------------------------------------

* Note: Code in Python/MATLAP for Figure: "SvLZ Preparing Data Script for Table 10 and Figure 4.py"

*-------------------------------------------------------------------------------
***                            T1: SUMMARY STATS                             ***
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

local sumstats cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew cc_expo_tfidf op_expo_tfidf rg_expo_tfidf ph_expo_tfidf qa_expo_ew cc_pos_ew m_cc_neg_ew cc_risk_ew s12emission wsj  
	tabstat `sumstats' , stats(mean sd p25 median p75 n) columns(statistics) format(%11.0g)

* Note: _ew refers to frequency-unweighted (equally-weighted) measures, _tfidf to tf-idf-adjusted measures	
	
*-------------------------------------------------------------------------------
***                            T2: BIGRAMS		                             ***
*-------------------------------------------------------------------------------

* Note: Code in Python for Table: See "SvLVZ Table 2 and IA Table 9,11.py"

*-------------------------------------------------------------------------------
***                         T3: CC MEASURES BY INDUSTRY                      ***
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

* Panel A
tabstat cc_expo_ew if obs_cc_sic2>20, stats(mean sd p50 n) columns(statistics) by(sic2_name)   

* Panel B
tabstat op_expo_ew if obs_cc_sic2>20, stats(mean sd p50 n) columns(statistics) by(sic2_name)   

* Panel C:
tabstat rg_expo_ew if obs_cc_sic2>20, stats(mean sd p50 n) columns(statistics) by(sic2_name)   

* Panel D: 
tabstat ph_expo_ew if obs_cc_sic2>20, stats(mean sd p50 n) columns(statistics) by(sic2_name)   

*-------------------------------------------------------------------------------
***                   T4 EXPLAINING CC MEASURES BY EMISSIONS, WSJ            *** 
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

gen wsj_100=wsj*100 //To divide coefficient in the table by 100

global controls1 "lag_W_atlog_usd  lag_W_debt_assets lag_W_cash_assets lag_W_ppent_assets lag_W_ebit_assets lag_W_capex_assets lag_W_rd_assets"

set matsize 11000
eststo clear

* Panel A
eststo: /*(1)*/ reghdfe cc_expo_ew  lag_logs12emission $controls1, absorb(i.sic2##i.year i.hqcountrycode2) vce(cluster i.sic2##i.year) 
gen sample_e = e(sample)
eststo: /*(2)*/ reghdfe op_expo_ew  lag_logs12emission $controls1, absorb(i.sic2##i.year i.hqcountrycode2) vce(cluster i.sic2##i.year) 
eststo: /*(3)*/ reghdfe rg_expo_ew  lag_logs12emission $controls1, absorb(i.sic2##i.year i.hqcountrycode2) vce(cluster i.sic2##i.year) 
eststo: /*(4)*/ reghdfe ph_expo_ew  lag_logs12emission $controls1, absorb(i.sic2##i.year i.hqcountrycode2) vce(cluster i.sic2##i.year) 

* Panel B
eststo: /*(5)*/ reghdfe cc_expo_ew  wsj_100            $controls1, absorb(i.sic2 i.hqcountrycode2) vce(cluster i.sic2##i.year) 
gen sample_w = e(sample)
eststo: /*(6)*/ reghdfe op_expo_ew  wsj_100   		   $controls1, absorb(i.sic2 i.hqcountrycode2) vce(cluster i.sic2##i.year) 
eststo: /*(7)*/ reghdfe rg_expo_ew  wsj_100            $controls1, absorb(i.sic2 i.hqcountrycode2) vce(cluster i.sic2##i.year) 
eststo: /*(8)*/ reghdfe ph_expo_ew  wsj_100            $controls1, absorb(i.sic2 i.hqcountrycode2) vce(cluster i.sic2##i.year) 

esttab, label b(3) se ar2 star(* 0.1 ** 0.05 *** 0.01) order(lag_logs12emission wsj_100)
esttab using  "T4", replace scsv  b(3) se ar2  star(* 0.10 ** 0.05 *** 0.01) nogap order(lag_logs12emission wsj_100)

* To calculate economic magnitudes:

tabstat  cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew lag_logs12emission if sample_e==1 , stats(mean sd)
tabstat  cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew wsj_100 if sample_w==1 , stats(mean sd)

*-------------------------------------------------------------------------------
***          	 			T5: VARIANCE DECOMP     		    			 ***
*-------------------------------------------------------------------------------

* Note: Table uses R2 not Adj R2, reports incremental R2 from adding fixed effects

use SvLVZ_pseudo.dta, clear

* CC Exposure: Use inncremental R2

* Panel A
* 1) Score on time effect
reghdfe cc_expo_ew, absorb(i.year) keepsingletons
* 2) Score on sector effect (Add Sector)
reghdfe cc_expo_ew, absorb(i.year i.sic2) keepsingletons
* 3) Score on sector*time effect
reghdfe cc_expo_ew, absorb(i.sic2##i.year) keepsingletons
* 4.) Score on sector*time effect, country (add country)
reghdfe cc_expo_ew, absorb(i.hqcountrycode2 i.year##i.sic2) keepsingletons
* Panel B
* 5) Score on sector*time and country effect, and firm effect
reghdfe cc_expo_ew, absorb(isin i.hqcountrycode2 i.year##i.sic2) keepsingletons

* CC Opp Exposure: Use inncremental R2

* Panel A
* 1) Score on time effect
reghdfe op_expo_ew, absorb(i.year) keepsingletons
* 2) Score on sector effect (Add Sector)
reghdfe op_expo_ew, absorb(i.year i.sic2) keepsingletons
* 3) Score on sector*time effect
reghdfe op_expo_ew, absorb(i.sic2##i.year) keepsingletons
* 4.) Score on sector*time effect, country (add country)
reghdfe op_expo_ew, absorb(i.hqcountrycode2 i.year##i.sic2) keepsingletons
* Panel B
* 5) Score on sector*time and country effect, and firm effect
reghdfe op_expo_ew ,absorb(isin i.hqcountrycode2 i.year##i.sic2) keepsingletons

*CC Reg Exposure: Use inncremental R2

* Panel A
* 1) Score on time effect
reghdfe rg_expo_ew, absorb(i.year) keepsingletons
* 2) Score on sector effect (Add Sector)
reghdfe rg_expo_ew, absorb(i.year i.sic2) keepsingletons
* 3) Score on sector*time effect
reghdfe rg_expo_ew, absorb(i.sic2##i.year) keepsingletons
* 4.) Score on sector*time effect, country (add country)
reghdfe rg_expo_ew, absorb(i.hqcountrycode2 i.year##i.sic2) keepsingletons
* Panel B
* 5) Score on sector*time and country effect, and firm effect
reghdfe rg_expo_ew, absorb(isin i.hqcountrycode2 i.year##i.sic2) keepsingletons

* CC Phy Exposure: Use inncremental R2

* Panel A
* 1) Score on time effect
reghdfe ph_expo_ew, absorb(i.year) keepsingletons
* 2) Score on sector effect (add Sector)
reghdfe ph_expo_ew, absorb(i.year i.sic2) keepsingletons
* 3) Score on sector*time effect
reghdfe ph_expo_ew, absorb(i.sic2##i.year) keepsingletons
* 4.) Score on sector*time effect, country (add country)
reghdfe ph_expo_ew, absorb(i.hqcountrycode2 i.year##i.sic2) keepsingletons
* Panel B
* 5) Score on sector*time and country effect, and firm effect
reghdfe ph_expo_ew, absorb(isin i.hqcountrycode2 i.year##i.sic2) keepsingletons

*-------------------------------------------------------------------------------
***          	 			T6: MEASUREMENT ERROR     		    			 ***
*-------------------------------------------------------------------------------

insheet using "cc_measurementerror_reg.csv", clear

* Note: Following Hassan et al. (2019), the exposure measures in this analysis are standardized by subtracting the sample mean and dividing by the sample standard deviation.

gen firm_id = gvkey

* Program to bootstrap noise to signal, IV

capture program drop noise_to_signalIV
program noise_to_signalIV, rclass

	version 14
	args y x1 x2 z1 fe1 fe2
	
	if "`fe1'" == "" {
		di "case: no fe"
		
		* OLS
		qui reg `y' `x1' `x2' if `z1' != .
		scalar beta_ols = _b[`x2']
		
		* IV
		qui ivreg2 `y' `x1' (`x2'=`z1')
		scalar beta_iv = _b[`x2']
	}
	else {
		di "case: fe"
		
		* OLS
		qui reghdfe `y' `x1' `x2' if `z1' != ., ///
			absorb(i.`fe1' i.`fe2' i.`fe1'#i.`fe2') old
		scalar beta_ols = _b[`x2']
		di e(command)
		di beta_ols
		
		* IV
		qui reghdfe `y' `x1' (`x2'=`z1'), ///
			absorb(i.`fe1' i.`fe2' i.`fe1'#i.`fe2') old
		scalar beta_iv = _b[`x2']
		di e(command)
		di beta_iv
	}
	
	* Noise-to-signal
	scalar ntos = (beta_iv/beta_ols) - 1

	* Share ME
	scalar shareme = 1 - (beta_ols/beta_iv)
	
	return scalar ntos = ntos
	return scalar shareme = shareme
end

* Program to bootstrap noise to signal, OLS

capture program drop noise_to_signalOLS
program noise_to_signalOLS, rclass

	version 14
	args y x1 x2 lag fe1 fe2
	
	if "`fe1'" == "" {
		
		* OLS
		qui reg `y' `x1' `x2' if `lag' != .
		scalar beta_ols = _b[`x2']
		
		* IV
		qui reg `y' `x1' `lag' if `x2' != .
		scalar beta_lag = _b[`lag']
	}
	else {
		
		* OLS
		qui reghdfe `y' `x1' `x2' if `lag' != ., ///
			absorb(i.`fe1' i.`fe2' i.`fe1'#i.`fe2') old
		scalar beta_ols = _b[`x2']
		
		* IV
		qui reghdfe `y' `x1' `lag' if `x2' != ., ///
			absorb(i.`fe1' i.`fe2' i.`fe1'#i.`fe2') old
		scalar beta_lag = _b[`lag']
	}
	
	* Noise-to-signal
	scalar ntos = (beta_lag/(beta_ols^2)) - 1

	* Share ME
	scalar shareme = 1 - ((beta_ols^2)/beta_lag)
	
	return scalar ntos = ntos
	return scalar shareme = shareme
end


* a) Run regressions for Panel A

* OLS
qui reg cc_expo_ew_stdf cc_expo_ew_std lat if cc_expo_ew_mda_std != .
qui estadd local ntos = " "
qui estadd local sharem = " "
qui estadd local sharem_se = " "
qui estadd local test_sharem = " "
qui estadd local instr " "
est sto panelA_1

* Using cc_expo_ew_mda_std as instrument
qui reg cc_expo_ew_stdf cc_expo_ew_std lat if cc_expo_ew_mda_std != .
scalar beta_ols = _b[cc_expo_ew_std]
qui ivreg2 cc_expo_ew_stdf lat (cc_expo_ew_std=cc_expo_ew_mda_std)
scalar beta_iv = _b[cc_expo_ew_std]
qui estadd scalar ntos = (beta_iv/beta_ols) - 1
qui estadd scalar sharem = 1 - (beta_ols/beta_iv)
qui estadd local instr "CC10K"
est sto x
bootstrap share_me=r(shareme), cluster(firm_id) seed(64827) reps(500): ///
	noise_to_signalIV cc_expo_ew_stdf lat cc_expo_ew_std "cc_expo_ew_mda_std"
local sharem_se = "(" + strtrim("`: di %12.3fc _se[share_me]'") + ")"
est resto x
qui estadd local sharem_se = "`sharem_se'"
est sto panelA_2

* Using L.cc_expo_ew_mda_std as instrument
qui reg cc_expo_ew_stdf cc_expo_ew_std lat if cc_expo_ew_mda_stdl != .
scalar beta_ols = _b[cc_expo_ew_std]
qui ivreg2 cc_expo_ew_stdf lat (cc_expo_ew_std=cc_expo_ew_mda_stdl)
scalar beta_iv = _b[cc_expo_ew_std]
qui estadd scalar ntos = (beta_iv/beta_ols) - 1
qui estadd scalar sharem = 1 - (beta_ols/beta_iv)
qui estadd local instr "L.CC10K"
est sto x
bootstrap share_me=r(shareme), cluster(firm_id) seed(64827) reps(500): ///
	noise_to_signalIV cc_expo_ew_stdf lat cc_expo_ew_std "cc_expo_ew_mda_stdl"
local sharem_se = "(" + strtrim("`: di %12.3fc _se[share_me]'") + ")"
est resto x
qui estadd local sharem_se = "`sharem_se'"
est sto panelA_3

* Using L.cc_expo_ew_std
qui reg cc_expo_ew_stdf cc_expo_ew_std if cc_expo_ew_stdl != .
scalar beta_ols = _b[cc_expo_ew_std]
qui ivreg2 cc_expo_ew_stdf lat (cc_expo_ew_std=cc_expo_ew_stdl)
scalar beta_iv = _b[cc_expo_ew_std]
qui estadd scalar ntos = (beta_iv/beta_ols) - 1
qui estadd scalar sharem = 1 - (beta_ols/beta_iv)
qui estadd local instr "L.CCTP"
est sto x
bootstrap share_me=r(shareme), cluster(firm_id) seed(64827) reps(500): ///
	noise_to_signalIV cc_expo_ew_stdf lat cc_expo_ew_std "cc_expo_ew_stdl"
local sharem_se = "(" + strtrim("`: di %12.3fc _se[share_me]'") + ")"
est resto x
qui estadd local sharem_se = "`sharem_se'"
est sto panelA_4

* b) Run regressions for Panel B

* OLS
qui reghdfe cc_expo_ew_stdf cc_expo_ew_std lat if cc_expo_ew_mda_std != ., ///
	absorb(i.year i.sic2 i.year#i.sic2)
qui estadd local ntos = " "
qui estadd local sharem = " "
qui estadd local sharem_se = " "
qui estadd local test_sharem = " "
qui estadd local instr " "
est sto panelB_1

* Using cc_expo_ew_mda_std as instrument
qui reghdfe cc_expo_ew_stdf cc_expo_ew_std lat if cc_expo_ew_mda_std != ., ///
	absorb(i.year i.sic2 i.year#i.sic2)
scalar beta_ols = _b[cc_expo_ew_std]
qui reghdfe cc_expo_ew_stdf lat (cc_expo_ew_std=cc_expo_ew_mda_std), ///
	absorb(i.year i.sic2 i.year#i.sic2) old
scalar beta_iv = _b[cc_expo_ew_std]
qui estadd scalar ntos = (beta_iv/beta_ols) - 1
qui estadd scalar sharem = 1 - (beta_ols/beta_iv)
qui estadd local instr "CC10K"
est sto x
bootstrap share_me=r(shareme), cluster(firm_id) seed(64827) reps(500): ///
	noise_to_signalIV cc_expo_ew_stdf cc_expo_ew_std lat "cc_expo_ew_mda_std" year sic2
local sharem_se = "(" + strtrim("`: di %12.3fc _se[share_me]'") + ")"
est resto x
qui estadd local sharem_se = "`sharem_se'"
est sto panelB_2

* Using L.cc_expo_ew_mda_std as instrument
qui reghdfe cc_expo_ew_stdf cc_expo_ew_std lat if cc_expo_ew_mda_stdl != ., ///
	absorb(i.year i.sic2 i.year#i.sic2)
scalar beta_ols = _b[cc_expo_ew_std]
qui reghdfe cc_expo_ew_stdf lat (cc_expo_ew_std =cc_expo_ew_mda_stdl), ///
	absorb(i.year i.sic2 i.year#i.sic2) old
scalar beta_iv = _b[cc_expo_ew_std]
qui estadd scalar ntos = (beta_iv/beta_ols) - 1
qui estadd scalar sharem = 1 - (beta_ols/beta_iv)
qui estadd local instr "L.CC10K"
est sto x
bootstrap share_me=r(shareme), cluster(firm_id) seed(64827) reps(500): ///
	noise_to_signalIV cc_expo_ew_stdf lat cc_expo_ew_std "cc_expo_ew_mda_stdl" year sic2
local sharem_se = "(" + strtrim("`: di %12.3fc _se[share_me]'") + ")"
est resto x
qui estadd local sharem_se = "`sharem_se'"
est sto panelB_3

* Using L.cc_expo_ew_std
qui reghdfe cc_expo_ew_stdf cc_expo_ew_std lat if cc_expo_ew_stdl != ., absorb(i.year i.sic2 i.year#i.sic2) old
scalar beta_ols = _b[cc_expo_ew_std]
qui reghdfe cc_expo_ew_stdf lat (cc_expo_ew_std=cc_expo_ew_stdl), absorb(i.year i.sic2 i.year#i.sic2) old
scalar beta_iv = _b[cc_expo_ew_std]
qui estadd scalar ntos = (beta_iv/beta_ols) - 1
qui estadd scalar sharem = 1 - (beta_ols/beta_iv)
qui estadd local instr "L.CCTP"
est sto x
bootstrap share_me=r(shareme), cluster(firm_id) seed(64827) reps(500): ///
	noise_to_signalIV cc_expo_ew_stdf lat cc_expo_ew_std "cc_expo_ew_stdl" year sic2
local sharem_se = "(" + strtrim("`: di %12.3fc _se[share_me]'") + ")"
est resto x
qui estadd local sharem_se = "`sharem_se'"
est sto panelB_4

* c) Print output, panel by panel

esttab panelA_* using mepanoat, star(* 0.1 ** 0.05 *** 0.01) se scalars(instr N sharem ///
	sharem_se) sfmt(%7.2g %9.0fc %9.3f %7.2g) replace
esttab panelB_* using mepb, star(* 0.1 ** 0.05 *** 0.01) se scalars(instr N sharem ///
	sharem_se) sfmt(%7.2g %9.0fc %9.3f %7.2g) replace

*-------------------------------------------------------------------------------
***          			     T7: GREEN JOB POSTINGS   		     			 *** 
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

* Note: Regressions relate green job posts next year to exposure variables and controls this year (implemented by lagging by one year)

global controls1 "lag_W_atlog_usd lag_W_debt_assets lag_W_cash_assets lag_W_ppent_assets lag_W_ebit_assets lag_W_capex_assets lag_W_rd_assets"
set matsize 11000
eststo clear

eststo: /*(1)*/ ppmlhdfe cc_tech_posts_us 	  lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year)  
gen sample1 = e(sample)
eststo: /*(2)*/ ppmlhdfe cc_tech_posts_us 	  lag_log_op_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(3)*/ ppmlhdfe cc_tech_posts_us 	  lag_log_rg_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(4)*/ ppmlhdfe cc_tech_posts_us 	  lag_log_ph_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(5)*/ reghdfe  cc_tech_posts_d_us   lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US" & sample1==1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(6)*/ reghdfe  cc_tech_all_posts_us lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US" & sample1==1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(7)*/ ppmlhdfe non_cc_tech_posts_us lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US" & sample1==1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

esttab, label b(3) se  ar2 pr2 star(* 0.1 ** 0.05 *** 0.01) order(lag_log_cc_expo_ew lag_log_op_expo_ew lag_log_rg_expo_ew lag_log_ph_expo_ew )
esttab using  "T7", replace scsv  b(3) se ar2 pr2  star(* 0.10 ** 0.05 *** 0.01) nogap order(lag_log_cc_expo_ew lag_log_op_expo_ew lag_log_rg_expo_ew lag_log_ph_expo_ew )

* Summary Stats Dep Variables
local sumstats cc_tech_posts_us cc_tech_posts_d_us cc_tech_all_posts_us non_cc_tech_posts_us
	tabstat `sumstats' if sample1==1, stats(mean sd)  

* Within FE group STD
egen group_sic2_year = group(sic2 year)
	xtset group_sic2_year
		xtsum lag_log_cc_expo_ew lag_log_op_expo_ew lag_log_rg_expo_ew lag_log_ph_expo_ew if sample1==1
	
*-------------------------------------------------------------------------------
***          			    	 T8: GREEN PATENTS   		     			 *** 
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

* Note: Regressions relate green patents next year to exposure variables and controls this year (implemented by lagging by one year)

global controls1 "lag_W_atlog_usd lag_W_debt_assets lag_W_cash_assets lag_W_ppent_assets lag_W_ebit_assets lag_W_capex_assets lag_W_rd_assets "

set matsize 11000
eststo clear

eststo: /*(1)*/ ppmlhdfe green_pt_us     lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
gen sample2 = e(sample)
eststo: /*(2)*/ ppmlhdfe green_pt_us     lag_log_op_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(3)*/ ppmlhdfe green_pt_us 	 lag_log_rg_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(4)*/ ppmlhdfe green_pt_us     lag_log_ph_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(5)*/ reghdfe  green_pt_d_us   lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US" & sample2==1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(6)*/ reghdfe  green_all_pt_us lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US" & sample2==1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year)
eststo: /*(7)*/ ppmlhdfe non_green_pt_us lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US" & sample2==1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

esttab, label b(3) se  ar2 pr2 star(* 0.1 ** 0.05 *** 0.01) order(lag_log_cc_expo_ew lag_log_op_expo_ew lag_log_rg_expo_ew lag_log_ph_expo_ew )
esttab using  "T8", replace scsv  b(3) se ar2 pr2  star(* 0.10 ** 0.05 *** 0.01) nogap order(lag_log_cc_expo_ew lag_log_op_expo_ew lag_log_rg_expo_ew lag_log_ph_expo_ew )

* Summary Stats Dep Variables
local sumstats green_pt_us green_pt_d_us green_all_pt_us non_green_pt_us
	tabstat `sumstats' if sample2==1, stats(mean sd)  

* Within FE group STD
	egen group_sic2_year = group(sic2 year)
		xtset group_sic2_year
			xtsum lag_log_cc_expo_ew lag_log_op_expo_ew lag_log_rg_expo_ew lag_log_ph_expo_ew if sample2==1

*-------------------------------------------------------------------------------
***                                T9 RISK VARIABLES                         *** 
*-------------------------------------------------------------------------------

use SvLVZ_OI_pseudo.dta, clear


* Note: Use quarterly and smoothed data here (second "ew" in variable names means exponentially weighted)
* Note: Controls in this data set are already lagged. See Section II.F and Section V.B1 in the paper.
* Note: For IV and vrp: Log means log returns, not log of variable

* Panel A

global controls1 "W_atlog  W_debt_assets W_cash_assets W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets "

set matsize 11000
eststo clear

eststo: /*(1)*/ reghdfe W_ivlog  log_cc_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(2)*/ reghdfe W_is     log_cc_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(3)*/ reghdfe W_ik     log_cc_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(4)*/ reghdfe W_sloped log_cc_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(5)*/ reghdfe W_slopeu log_cc_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(6)*/ reghdfe W_vrplog log_cc_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

esttab, label b(3) se ar2 star(* 0.1 ** 0.05 *** 0.01)     
esttab using  "T9a", replace scsv  b(3) se ar2  star(* 0.10 ** 0.05 *** 0.01) nogap 

local sumstats  W_ivlog W_is W_ik W_sloped W_slopeu W_vrplog 
tabstat `sumstats' if e(sample), stats(mean sd)  
	
egen group_sic2_year = group(sic2 year)
xtset group_sic2_year
xtsum log_cc_expo_ew log_op_expo_ew log_rg_expo_ew log_ph_expo_ew  if e(sample)

* Panel B

global controls1 "W_atlog  W_debt_assets W_cash_assets  W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets "

set matsize 11000
eststo clear

eststo: /*(1)*/ reghdfe W_ivlog  log_op_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(2)*/ reghdfe W_is     log_op_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(3)*/ reghdfe W_ik     log_op_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(4)*/ reghdfe W_sloped log_op_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(5)*/ reghdfe W_slopeu log_op_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(6)*/ reghdfe W_vrplog log_op_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

esttab, label b(3) se ar2 star(* 0.1 ** 0.05 *** 0.01)     
esttab using  "T9b", replace scsv  b(3) se ar2  star(* 0.10 ** 0.05 *** 0.01) nogap  

* Panel C

global controls1 "W_atlog  W_debt_assets W_cash_assets  W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets "

set matsize 11000
eststo clear

eststo: /*(1)*/ reghdfe W_ivlog  log_rg_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(2)*/ reghdfe W_is     log_rg_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(3)*/ reghdfe W_ik     log_rg_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(4)*/ reghdfe W_sloped log_rg_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(5)*/ reghdfe W_slopeu log_rg_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(6)*/ reghdfe W_vrplog log_rg_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

esttab, label b(3) se ar2 star(* 0.1 ** 0.05 *** 0.01)   
esttab using  "T9c", replace scsv  b(3) se ar2  star(* 0.10 ** 0.05 *** 0.01) nogap 

* Panel D

global controls1 "W_atlog  W_debt_assets W_cash_assets  W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets "

set matsize 11000
eststo clear

eststo: /*(1)*/ reghdfe W_ivlog  log_ph_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(2)*/ reghdfe W_is     log_ph_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(3)*/ reghdfe W_ik     log_ph_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(4)*/ reghdfe W_sloped log_ph_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(5)*/ reghdfe W_slopeu log_ph_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(6)*/ reghdfe W_vrplog log_ph_expo_ewew $controls1, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

esttab, label b(3) t(2) se ar2 star(* 0.1 ** 0.05 *** 0.01)     
esttab using  "T9d", replace scsv  b(3) se ar2  star(* 0.10 ** 0.05 *** 0.01) nogap 

*-------------------------------------------------------------------------------
***                                 T10 RISK PREMIUMS                        *** 
*-------------------------------------------------------------------------------

* Note: Code in Python/MATLAP for Table: "SvLZ Preparing Data Script for Table 10 and Figure 4.py"

*-------------------------------------------------------------------------------
***          			 		INTERNET APPENDIX     						 ***
*-------------------------------------------------------------------------------

*-------------------------------------------------------------------------------
***                      IAT 1: COUNTRY DISTRIBUTION                         ***
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

tab headquarterscountry

--------------------------------------------------------------------------------
***             IAT 2: DATA COVERAGE EMISSIONS VS EXPOSURE                   ***
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

local sumstats cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew W_at_usd  W_debt_assets W_cash_assets W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets us 
tabstat `sumstats' if s12_data==1, stats(mean sd median n) columns(statistics) 

local sumstats cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew W_at_usd  W_debt_assets W_cash_assets W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets us 
tabstat `sumstats' if s12_data==0, stats(mean sd median n) columns(statistics) 

foreach v of varlist  cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew W_at_usd W_debt_assets W_cash_assets W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets us  {
  ttest `v', by(s12_data)
}

--------------------------------------------------------------------------------
***                             IAT 3-4: LIST OF BIGRAMS                     ***
*-------------------------------------------------------------------------------

* Note: No data analysis performed for this table

*-------------------------------------------------------------------------------
***               IAT 5: Correlation of EW and TFIDF Versions                ***
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

pwcorr cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew cc_expo_tfidf op_expo_tfidf rg_expo_tfidf ph_expo_tfidf

*-------------------------------------------------------------------------------
***                      IAT 6-8: SUMMARY STATS CC_EXP>0                     ***
*-------------------------------------------------------------------------------

* Note: Code in Python for Table: See "SvLVZ Do File IA Table 6,7,8.py"

*-------------------------------------------------------------------------------
***                            IAT 9: TOP BIGRAMS                            ***
*-------------------------------------------------------------------------------

* Note: Code in Python for Table: See "SvLVZ Table 2 and IA Table 9,11.py"

*-------------------------------------------------------------------------------
***                             IAT 10: SNIPPETS                             ***
*-------------------------------------------------------------------------------

* Note: No data analysis performed for this table

*-------------------------------------------------------------------------------
***                           IAT 11: TOP BIGRAMS EGKLS                      ***
*-------------------------------------------------------------------------------

* Note: Code in Python for Table: See "SvLVZ Table 2 and IA Table 9,11.py"

*-------------------------------------------------------------------------------
***                   IAT12: Pre-Specified Bigrams from EGKLS                 ***
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

* Panel A
tabstat cc_expo_engle_ew cc_expo_engle_tfidf, stats(mean sd p25 median p75 n) columns(statistics) 

* Panel B
pwcorr cc_expo_ew cc_expo_engle_ew  cc_expo_engle_tfidf

pwcorr cc_expo_ew cc_expo_engle_ew  cc_expo_engle_tfidf if wsj_high==1
pwcorr cc_expo_ew cc_expo_engle_ew  cc_expo_engle_tfidf if wsj_high==0

*-------------------------------------------------------------------------------
***                      IAT 13: ADDITIONAL CONTROLS                         ***
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

global controls1 "lag_W_atlog_usd  lag_W_debt_assets lag_W_cash_assets lag_W_ppent_assets lag_W_ebit_assets lag_W_capex_assets lag_W_rd_assets lag_logs12emission "

set matsize 11000
eststo clear

eststo: /*(1)*/ ppmlhdfe cc_tech_posts_us lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(2)*/ ppmlhdfe cc_tech_posts_us lag_log_op_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(3)*/ ppmlhdfe cc_tech_posts_us lag_log_rg_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(4)*/ ppmlhdfe cc_tech_posts_us lag_log_ph_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

eststo: /*(5)*/ ppmlhdfe green_pt_us      lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(6)*/ ppmlhdfe green_pt_us      lag_log_op_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(7)*/ ppmlhdfe green_pt_us      lag_log_rg_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(8)*/ ppmlhdfe green_pt_us      lag_log_ph_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

esttab, label b(3) se pr2 ar2 star(* 0.1 ** 0.05 *** 0.01) order(lag_log_cc_expo_ew lag_log_op_expo_ew lag_log_rg_expo_ew lag_log_ph_expo_ew)
esttab using  "IAT13", replace scsv  b(3) se pr2 ar2  star(* 0.10 ** 0.05 *** 0.01) nogap order(lag_log_cc_expo_ew lag_log_op_expo_ew lag_log_rg_expo_ew lag_log_ph_expo_ew)

*-------------------------------------------------------------------------------
***          	       IA T14: GREEN JOB POSTINGS   		     			 *** 
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

global controls1 "lag_W_atlog_usd  lag_W_debt_assets lag_W_cash_assets lag_W_ppent_assets lag_W_ebit_assets lag_W_capex_assets lag_W_rd_assets"
set matsize 11000
eststo clear

eststo: /*(1)*/ ppmlhdfe cc_tech_posts_us 	    lag_log_cc_expo_ew  lag_W_earnings_surprise lag_W_ret lag_ncc_sent $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(2)*/ ppmlhdfe cc_tech_posts_in_bg_us lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) /*Within BG*/
eststo: /*(3)*/ ppmlhdfe cc_tech_posts_us 	    lag_log_qa_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(4)*/ ppmlhdfe cc_tech_posts_us       lag_log_cc_pos_ew lag_log_m_cc_neg_ew $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year)
eststo: /*(5)*/ ppmlhdfe cc_tech_posts_us       lag_log_cc_risk_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(6)*/ reghdfe  cc_tech_posts_us       lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US", noabsorb vce(cluster i.sic2##i.year) 
eststo: /*(7)*/ reghdfe  cc_tech_posts_us       lag_cc_expo_ew      $controls1 if hqcountrycode=="US", noabsorb vce(cluster i.sic2##i.year) 
eststo: /*(8)*/ reghdfe  log_cc_tech_posts_us   lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US", noabsorb vce(cluster i.sic2##i.year) 
eststo: /*(9)*/ reghdfe  log_cc_tech_posts_us   lag_log_cc_expo_ew  $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

esttab, label b(3) se  ar2 pr2 star(* 0.1 ** 0.05 *** 0.01) order(lag_log_cc_expo_ew lag_log_qa_expo_ew lag_log_cc_pos_ew lag_log_m_cc_neg_ew lag_log_cc_risk_ew lag_cc_expo_ew )
esttab using  "IAT14", replace scsv  b(3) se ar2 pr2  star(* 0.10 ** 0.05 *** 0.01) nogap order(lag_log_cc_expo_ew lag_log_qa_expo_ew lag_log_cc_pos_ew lag_log_m_cc_neg_ew lag_log_cc_risk_ew lag_cc_expo_ew )

*-------------------------------------------------------------------------------
***          	         IA T15: GREEN PATENTS       		     			 *** 
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

global controls1 "lag_W_atlog_usd  lag_W_debt_assets lag_W_cash_assets lag_W_ppent_assets lag_W_ebit_assets lag_W_capex_assets lag_W_rd_assets"

set matsize 11000
eststo clear
eststo: /*(1)*/ ppmlhdfe green_pt_us 	   lag_log_cc_expo_ew  lag_W_earnings_surprise lag_W_ret lag_ncc_sent $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(2)*/ ppmlhdfe green_pt_in_gg_us lag_log_cc_expo_ew $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) /*Within GP*/ 
eststo: /*(3)*/ ppmlhdfe green_pt_us       lag_log_qa_expo_ew $controls1 if hqcountrycode=="US" , absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(4)*/ ppmlhdfe green_pt_us       lag_log_cc_pos_ew lag_log_m_cc_neg_ew $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(5)*/ ppmlhdfe green_pt_us       lag_log_cc_risk_ew $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(6)*/ reghdfe  green_pt_us       lag_log_cc_expo_ew $controls1 if hqcountrycode=="US", noabsorb vce(cluster i.sic2##i.year) 
eststo: /*(7)*/ reghdfe  green_pt_us       lag_cc_expo_ew     $controls1 if hqcountrycode=="US", noabsorb vce(cluster i.sic2##i.year) 
eststo: /*(8)*/ reghdfe  log_green_pt_us   lag_log_cc_expo_ew $controls1 if hqcountrycode=="US", noabsorb vce(cluster i.sic2##i.year) 
eststo: /*(9)*/ reghdfe  log_green_pt_us   lag_log_cc_expo_ew $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

esttab, label b(3) se  ar2 pr2 star(* 0.1 ** 0.05 *** 0.01) order(lag_log_cc_expo_ew  lag_log_qa_expo_ew lag_log_cc_pos_ew lag_log_m_cc_neg_ew lag_log_cc_risk_ew lag_cc_expo_ew)
esttab using  "IAT15", replace scsv  b(3) se ar2 pr2  star(* 0.10 ** 0.05 *** 0.01) nogap order(lag_log_cc_expo_ew lag_log_qa_expo_ew lag_log_cc_pos_ew lag_log_m_cc_neg_ew lag_log_cc_risk_ew lag_cc_expo_ew )

*-------------------------------------------------------------------------------
***                       IA T16 INITIAL EXPOSURE IS ZERO                    *** 
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

global controls1 "lag_W_atlog_usd lag_W_debt_assets lag_W_cash_assets lag_W_ppent_assets lag_W_ebit_assets lag_W_capex_assets lag_W_rd_assets"
set matsize 11000
eststo clear

eststo: /*(1)*/ ppmlhdfe cc_tech_posts_us lag_log_cc_expo_ew $controls1 if hqcountrycode=="US"&lag_log_cc_expo_seed==0, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year)
eststo: /*(2)*/ ppmlhdfe cc_tech_posts_us lag_log_op_expo_ew $controls1 if hqcountrycode=="US"&lag_log_op_expo_seed==0, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(3)*/ ppmlhdfe cc_tech_posts_us lag_log_rg_expo_ew $controls1 if hqcountrycode=="US"&lag_log_rg_expo_seed==0, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(4)*/ ppmlhdfe cc_tech_posts_us lag_log_ph_expo_ew $controls1 if hqcountrycode=="US"&lag_log_ph_expo_seed==0, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

eststo: /*(5)*/ ppmlhdfe green_pt_us      lag_log_cc_expo_ew $controls1 if hqcountrycode=="US"&lag_log_cc_expo_seed==0, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(6)*/ ppmlhdfe green_pt_us      lag_log_op_expo_ew $controls1 if hqcountrycode=="US"&lag_log_op_expo_seed==0, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(7)*/ ppmlhdfe green_pt_us 	  lag_log_rg_expo_ew $controls1 if hqcountrycode=="US"&lag_log_rg_expo_seed==0, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 
eststo: /*(8)*/ ppmlhdfe green_pt_us      lag_log_ph_expo_ew $controls1 if hqcountrycode=="US"&lag_log_ph_expo_seed==0, absorb(i.sic2##i.year) vce(cluster i.sic2##i.year) 

esttab, label b(3) se  ar2 pr2 star(* 0.1 ** 0.05 *** 0.01) order()
esttab using  "IAT16", replace scsv  b(3) se ar2 pr2  star(* 0.10 ** 0.05 *** 0.01) nogap order(lag_log_cc_expo_ew lag_log_op_expo_ew lag_log_rg_expo_ew lag_log_ph_expo_ew)

--------------------------------------------------------------------------------
***             IAT 17: DATA COVERAGE FULL VS REDUCED REG SAMPLE             ***
*-------------------------------------------------------------------------------

use SvLVZ_pseudo.dta, clear

* Panel A: Green Jobs

global controls1 "lag_W_atlog_usd lag_W_debt_assets lag_W_cash_assets lag_W_ppent_assets lag_W_ebit_assets lag_W_capex_assets lag_W_rd_assets"
set matsize 11000
eststo clear

quietly: /*(1)*/ reg cc_tech_posts_us 	  lag_log_cc_expo_ew $controls1 if hqcountrycode=="US" 
gen sample_full1=e(sample)
eststo: /*(1)*/ ppmlhdfe cc_tech_posts_us lag_log_cc_expo_ew $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year)  
gen sample_red1 =e(sample)

local sumstats cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew W_at_usd W_debt_assets W_cash_assets W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets 
tabstat `sumstats' if sample_red1==1 & sample_full1==1, stats(mean sd median n) columns(statistics) 

local sumstats cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew W_at_usd W_debt_assets W_cash_assets W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets 
tabstat `sumstats' if sample_red1==0 & sample_full1==1, stats(mean sd median n) columns(statistics) 

foreach v of varlist  cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew W_at_usd W_debt_assets W_cash_assets W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets  {
  ttest `v' if sample_full1==1, by(sample_red1)
}

* Panel B: Green Patents

global controls1 "lag_W_atlog_usd lag_W_debt_assets lag_W_cash_assets lag_W_ppent_assets lag_W_ebit_assets lag_W_capex_assets lag_W_rd_assets"
set matsize 11000
eststo clear

quietly: /*(1)*/ reg green_pt_us 	 lag_log_cc_expo_ew $controls1 if hqcountrycode=="US" 
gen sample_full2=e(sample)
eststo: /*(1)*/ ppmlhdfe green_pt_us lag_log_cc_expo_ew $controls1 if hqcountrycode=="US", absorb(i.sic2##i.year) vce(cluster i.sic2##i.year)  
gen sample_red2 =e(sample)

local sumstats cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew green_pt_us W_at_usd W_debt_assets W_cash_assets W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets 
tabstat `sumstats' if sample_red2==1 & sample_full2==1, stats(mean sd median n) columns(statistics) 

local sumstats cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew green_pt_us W_at_usd  W_debt_assets W_cash_assets W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets 
tabstat `sumstats' if sample_red2==0 & sample_full2==1, stats(mean sd median n) columns(statistics) 

foreach v of varlist  cc_expo_ew op_expo_ew rg_expo_ew ph_expo_ew green_pt_us W_at_usd  W_debt_assets W_cash_assets W_ppent_assets W_ebit_assets W_capex_assets W_rd_assets  {
  ttest `v' if sample_full2==1, by(sample_red2)  
}





