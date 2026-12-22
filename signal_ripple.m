function value = signal_ripple(time_s,signal,start_s)
%SIGNAL_RIPPLE Peak-to-peak amplitude at samples at or after start_s.
validateattributes(time_s,{'numeric'},{'vector','real','finite','nonempty'});
validateattributes(signal,{'numeric'},{'vector','real','finite','nonempty'});
validateattributes(start_s,{'numeric'},{'scalar','real','finite'});
t=double(time_s(:)); y=double(signal(:));
if numel(t)~=numel(y) || numel(t)<2 || any(diff(t)<=0)
    error('models:SampleGrid','Expected paired samples with increasing time.');
end
if start_s<t(1) || start_s>t(end)
    error('models:Window','Start must be within the sampled interval.');
end
y=y(t>=start_s);
if numel(y)<2
    error('models:Window','Need at least two samples in the requested window.');
end
value=max(y)-min(y);
end
