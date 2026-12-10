function [dx, y] = eq_diode_bridge(t, x, p)
% Single-phase diode bridge.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
R = p.R;
theta = 2*pi*Hz*t;
va = Vpk*sin(theta);
vout = abs(va);
current = vout/R;
dx = zeros(0,1);
y = [vout; current];
end
