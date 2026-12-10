function [dx, y] = eq_vsi_npc(t, x, p)
% Three-level neutral-point-clamped PWM inverter.
% SI parameters, initial state and output order are in catalog.json.
Vdc = p.Vdc;
Hz = p.Hz;
fsw = p.fsw;
m = p.m;
R = p.R;
L = p.L;
ia = x(1);
ib = x(2);
theta = 2*pi*Hz*t;
frac = fsw*t-floor(fsw*t);
carrier = 4*abs(frac-0.5)-1;
refa = m*sin(theta+0);
polea = 0.5*Vdc*(1.0*(refa>=(carrier+1)/2)+1.0*(refa>=(carrier-1)/2)-1);
refb = m*sin(theta+-2*pi/3);
poleb = 0.5*Vdc*(1.0*(refb>=(carrier+1)/2)+1.0*(refb>=(carrier-1)/2)-1);
refc = m*sin(theta+2*pi/3);
polec = 0.5*Vdc*(1.0*(refc>=(carrier+1)/2)+1.0*(refc>=(carrier-1)/2)-1);
neutral = (polea+poleb+polec)/3;
vout = polea-neutral;
vab = polea-poleb;
ic = -ia-ib;
dx = [ ...
    (vout-R*ia)/L; ...
    (poleb-neutral-R*ib)/L; ...
];
y = [vab; vout; ia; ib; ic];
end
