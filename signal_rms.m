function value = signal_rms(time_s, signal)
%SIGNAL_RMS Time-weighted RMS using trapezoidal integration.
validateattributes(time_s,{'numeric'},{'vector','real','finite','nonempty'});
validateattributes(signal,{'numeric'},{'vector','real','finite','nonempty'});
t = double(time_s(:)); y = double(signal(:));
if numel(t) ~= numel(y) || numel(t)<2 || any(diff(t)<=0)
    error('models:SampleGrid','Expected paired samples with increasing time.');
end
value = sqrt(trapz(t,y.^2)/(t(end)-t(1)));
end
