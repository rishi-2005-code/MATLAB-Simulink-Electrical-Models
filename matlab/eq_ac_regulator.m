function [dx, y] = eq_ac_regulator(t, x, p)
% Single-phase AC voltage controller.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
R = p.R;
alpha = p.alpha;
theta = 2*pi*Hz*t;
vin = Vpk*sin(theta);
phase = theta-pi*floor(theta/pi);
vout = vin*(phase>=alpha);
current = vout/R;
dx = zeros(0,1);
y = [vin; vout; current];
end
