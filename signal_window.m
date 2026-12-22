function [tw,yw] = signal_window(time_s,signal,start_s,stop_s)
%SIGNAL_WINDOW Slice a trace, interpolating exact interval endpoints.
validateattributes(time_s,{'numeric'},{'vector','real','finite','nonempty'});
validateattributes(signal,{'numeric'},{'vector','real','finite','nonempty'});
validateattributes(start_s,{'numeric'},{'scalar','real','finite'});
validateattributes(stop_s,{'numeric'},{'scalar','real','finite'});
t=double(time_s(:)); y=double(signal(:));
if numel(t)~=numel(y) || numel(t)<2 || any(diff(t)<=0)
    error('models:SampleGrid','Expected paired samples with increasing time.');
end
if start_s<t(1) || stop_s>t(end) || start_s>=stop_s
    error('models:Window','Expected a positive interval within the trace.');
end
tw=[start_s; t(t>start_s & t<stop_s); stop_s];
yw=interp1(t,y,tw,'linear');
if any(~isfinite(yw))
    error('models:NonfiniteTrajectory','Interpolation produced a nonfinite value. Check signal scale.');
end
end
