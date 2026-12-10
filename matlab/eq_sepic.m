function [dx, y] = eq_sepic(t, x, p)
% SEPIC converter.
% SI parameters, initial state and output order are in catalog.json.
Vin = p.Vin;
D0 = p.D0;
delta = p.delta;
change = p.change;
R = p.R;
L = p.L;
C = p.C;
L2 = p.L2;
Cx = p.Cx;
iL = x(1);
i2 = x(2);
vx = x(3);
vo = x(4);
duty = D0+delta*(t>=change);
gate = duty;
load_current = vo/R;
vout = vo;
dx = [ ...
    (Vin-(1-gate)*(vx+vo))/L; ...
    (gate*vx-(1-gate)*vo)/L2; ...
    ((1-gate)*iL-gate*i2)/Cx; ...
    ((1-gate)*(iL+i2)-load_current)/C; ...
];
y = [vout; iL; load_current; gate];
end
