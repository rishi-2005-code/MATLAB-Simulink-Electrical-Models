function [dx, y] = eq_semi_bridge(t, x, p)
% Single-phase semi-controlled bridge.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
R = p.R;
alpha = p.alpha;
theta = 2*pi*Hz*t;
va = Vpk*sin(theta);
phase = theta-pi*floor(theta/pi);
vout = abs(va)*(phase>=alpha);
current = vout/R;
dx = zeros(0,1);
y = [vout; current];
end
