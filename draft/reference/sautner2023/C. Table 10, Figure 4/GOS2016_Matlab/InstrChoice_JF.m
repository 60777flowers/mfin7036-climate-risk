function [Z,Zi]=InstrChoice_JF(T,n,Ti,BM,I)
% This function loads and standardizes common instruments and
% asset-specific instruments.


% Common Instruments
load Wspace_Instrum2002_21_JF 
ds=(DefSpread-mean(DefSpread))./std(DefSpread);       
ts=(TermSpread-mean(TermSpread))./std(TermSpread);  
Z=[ones(T,1),ds,ts]; 

 	
% Asset-specific instruments
q = 1; 
Zi=zeros(T,q,n);   
for i=1:n
    %Standardiz. of BM (book-to-mkt)
    m=sum(BM(:,i))/Ti(i);
    s=sqrt(sum((BM(:,i)-I(:,i).*repmat(m,T,1)).^2)/Ti(i));
    z1=I(:,i).*((BM(:,i)-m)/s);
    Zi(:,1,i)=z1;
end
    

end

