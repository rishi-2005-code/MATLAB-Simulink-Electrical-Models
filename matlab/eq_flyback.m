function [dx, y] = eq_flyback(t, x, p)
% Isolated flyback converter.
% SI parameters, initial state and output order are in catalog.json.
Vin = p.Vin;
D0 = p.D0;
delta = p.delta;
change = p.change;
R = p.R;
L = p.L;
C = p.C;
turns = p.turns;
iL = x(1);
vo = x(2);
duty = D0+delta*(t>=change);
gate = duty;
load_current = vo/R;
vout = vo;
dx = [ ...
    (gate*Vin-(1-gate)*vo/turns)/L; ...
    ((1-gate)*iL/turns-load_current)/C; ...
];
y = [vout; iL; load_current; gate];
end
