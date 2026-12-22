function energy_j = signal_energy(time_s, power_w)
%SIGNAL_ENERGY Net signed energy in joules from power samples.
validateattributes(time_s,{'numeric'},{'vector','real','finite','nonempty'});
validateattributes(power_w,{'numeric'},{'vector','real','finite','nonempty'});
t=double(time_s(:)); p=double(power_w(:));
if numel(t)~=numel(p) || numel(t)<2 || any(diff(t)<=0)
    error('models:SampleGrid','Expected paired samples with increasing time.');
end
energy_j=trapz(t,p);
end
