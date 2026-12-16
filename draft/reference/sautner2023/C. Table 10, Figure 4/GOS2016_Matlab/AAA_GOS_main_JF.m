
%% ========================================================================
%%  TIME-VARYING RISK PREMIUM IN LARGE CROSS-SECTIONAL EQUITY DATASETS 
%% P.Gagliardini, E.Ossola, O.Scaillet
%% June 2014
%% Modified by Grigory Vilkov for Firm-specific Climate Change Exposure project
%% ========================================================================
clc;
clear;

%% INPUT
% Factors matrix
load Wspace_Fact2002_21_JF

cc_num = 1;
cc_name = 'cc_expo_ew';
fconstr = 'diff'; 
Ksel = [1,2,3,4]; 
fn = ['AJF_Results/4f' cc_name '_' fconstr];   
K    = size(Ksel,2) + 1;

% Model 
Mod=1;              % Mod=1 --> the code estimates time-invariant and time-varying models 
dataset = 4; 

%% Load Datasets
% Each dataset contains:
% R=returns, I=indicator for unbalanced characteristic, BM=book-to-mkt
% Ti= time-series observations for each asset, T=TS size, n=CS size

load Wspace_SP500_JF; 
% Factors matrix
load Wspace_Fact2002_21_JF;

F = F(:,Ksel);                               %Rescaled factors   
FC = FCdiff(:,cc_num);

F = [F,FC]*10; 
F(isnan(F)) = 0; % first three of cc are NAN -- set to zero 
% Excess Returns
load RiskFree2002_21_JF;                                  %Free-risk rate
ExcR=(I==1).*(R-repmat(Rf,1,n))+0;              %Txn matrix of excess returns

%%  OUTPUT
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%		TIME-VARYING MODEL		
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

%load Instruments
[Z,Zi]=InstrChoice_JF(T,n,Ti,BM,I);  

%Number of instruments
p=size(Z,2);                %number of common instruments Z    
q=size(Zi,2);               %number of asset-specific instruments Zi

%Estimation of time varying risk premia, nu, and statistic (see Section 3) 
[n,nchi,nchiSTAT,Table3,Table5,RiskPremia,CIbRiskPremia,CIuRiskPremia,nuT,CIbnuT,CIunuT,TimeVarTest]=EstTimeVariantMod(K,p,q,n,T,ExcR,[],I,F,Z,Zi,dataset);
%Display annualized results
display(n);         %cross-sectional dimension
display(nchi);      %trimmed cross-sectional dimension (Estimation)
display(Table3);    %estimated components and CI: [vec(Fhat'),CIvecFbelow,CIvecFup,nu,CInubelow,CInuup]
if dataset>2; display(nchiSTAT); end         %trimmed cross-sectional dimension (Statistics - Table 5)
display(TimeVarTest);%Time variation test statistics and p-value, [XiF,pvF;XiNU,pvNU]


Dates=(1:1:T);
k = K;
ly = RiskPremia;
lCondMod=mean(ly,2);    %average over time of time-varying risk premia
figure;
hold on;
plot(Dates(1,2:T),ly(end,:), 'LineWidth',2.2);
plot(Dates(1,2:T),CIuRiskPremia(k,:), '.k','MarkerSize',3.7);
plot(Dates(1,2:T),CIbRiskPremia(k,:),'.k','MarkerSize',3.7);
plot(Dates(1,2:T),lCondMod(k,1).*ones(T-1,1),'b','LineWidth',1.5);
plot(Dates(1,2:T),zeros(T-1,1),'k','LineWidth',1.5);
% ylim([-300,700])
title(fn)
hold off


csvwrite([fn '_data' num2str(dataset)  '_rp.csv'], ly')
csvwrite([fn '_data' num2str(dataset)  '_lb.csv'], CIbRiskPremia')
csvwrite([fn '_data' num2str(dataset)  '_ub.csv'], CIuRiskPremia')
csvwrite([fn '_data' num2str(dataset)  '_table3.csv'], Table3)
csvwrite([fn '_data' num2str(dataset)  '_timevartest.csv'], TimeVarTest)




