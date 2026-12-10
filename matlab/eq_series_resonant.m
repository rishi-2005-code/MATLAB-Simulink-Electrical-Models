function [dx, y] = eq_series_resonant(t, x, p)
% Full-bridge series resonant inverter.
% SI parameters, initial state and output order are in catalog.json.
Vdc = p.Vdc;
fsw = p.fsw;
R = p.R;
L = p.L;
C = p.C;
current = x(1);
vcap = x(2);
vbridge = Vdc*(2*(sin(2*pi*fsw*t)>=0)-1);
load_voltage = R*current;
dx = [ ...
    (vbridge-R*current-vcap)/L; ...
    current/C; ...
];
y = [vbridge; load_voltage; current; vcap];
end
