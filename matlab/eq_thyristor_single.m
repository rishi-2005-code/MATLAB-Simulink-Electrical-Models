function [dx, y] = eq_thyristor_single(t, x, p)
% Single-phase full SCR bridge.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
R = p.R;
alpha = p.alpha;
L = p.L;
current = x(1);
theta = 2*pi*Hz*t;
va = Vpk*sin(theta);
vout = va*(2*(sin(theta-alpha)>=0)-1);
dx = [ ...
    (vout-R*current)/L; ...
];
y = [vout; current];
end
