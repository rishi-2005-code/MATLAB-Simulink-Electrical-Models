function [dx, y] = eq_cycloconverter(t, x, p)
% Single-phase step-down cycloconverter.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
R = p.R;
division = p.division;
theta = 2*pi*Hz*t;
vin = Vpk*sin(theta);
vout = abs(vin)*(2*(sin(theta/division)>=0)-1);
current = vout/R;
dx = zeros(0,1);
y = [vin; vout; current];
end
