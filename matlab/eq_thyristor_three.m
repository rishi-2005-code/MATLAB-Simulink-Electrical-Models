function [dx, y] = eq_thyristor_three(t, x, p)
% Three-phase six-pulse full SCR bridge.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
R = p.R;
alpha = p.alpha;
L = p.L;
current = x(1);
theta = 2*pi*Hz*t;
va = Vpk*sin(theta);
sector = theta-alpha+pi/6;
vout = sqrt(3)*Vpk*cos(sector-floor(sector/(pi/3))*(pi/3)-pi/6+alpha);
dx = [ ...
    (vout-R*current)/L; ...
];
y = [vout; current];
end
