function [dx, y] = eq_diode_three(t, x, p)
% Three-phase six-pulse diode bridge.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
R = p.R;
theta = 2*pi*Hz*t;
va = Vpk*sin(theta);
vb = Vpk*sin(theta-2*pi/3);
vc = Vpk*sin(theta+2*pi/3);
hiab = (va+vb+abs(va-vb))/2;
loab = (va+vb-abs(va-vb))/2;
high = (hiab+vc+abs(hiab-vc))/2;
low = (loab+vc-abs(loab-vc))/2;
vout = high-low;
current = vout/R;
dx = zeros(0,1);
y = [vout; current];
end
