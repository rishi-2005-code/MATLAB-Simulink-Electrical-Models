function [dx, y] = eq_vsi_full(t, x, p)
% Single-phase unipolar H-bridge inverter.
% SI parameters, initial state and output order are in catalog.json.
Vdc = p.Vdc;
Hz = p.Hz;
fsw = p.fsw;
m = p.m;
R = p.R;
L = p.L;
ia = x(1);
theta = 2*pi*Hz*t;
frac = fsw*t-floor(fsw*t);
carrier = 4*abs(frac-0.5)-1;
refa = m*sin(theta+0);
polea = 0.5*Vdc*(2*(refa>=carrier)-1);
vout = polea-0.5*Vdc*(2*(-refa>=carrier)-1);
dx = [ ...
    (vout-R*ia)/L; ...
];
y = [vout; ia];
end
