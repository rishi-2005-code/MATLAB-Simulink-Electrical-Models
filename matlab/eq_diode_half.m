function [dx, y] = eq_diode_half(t, x, p)
% Single-phase half-wave diode rectifier.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
R = p.R;
theta = 2*pi*Hz*t;
va = Vpk*sin(theta);
vout = (va+abs(va))/2;
current = vout/R;
dx = zeros(0,1);
y = [vout; current];
end
