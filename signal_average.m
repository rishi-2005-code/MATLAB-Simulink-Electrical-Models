function value = signal_average(time_s,signal)
%SIGNAL_AVERAGE Time-weighted mean; suitable for irregular sampling.
validateattributes(time_s,{'numeric'},{'vector','real','finite','nonempty'});
validateattributes(signal,{'numeric'},{'vector','real','finite','nonempty'});
t=double(time_s(:)); y=double(signal(:));
if numel(t)~=numel(y) || numel(t)<2 || any(diff(t)<=0)
    error('models:SampleGrid','Expected paired samples with increasing time.');
end
value=trapz(t,y)/(t(end)-t(1));
end
