function [dx, y] = eq_zeta(t, x, p)
% Zeta converter.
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
    (gate*Vin-(1-gate)*vx)/L; ...
    (gate*(Vin+vx)-vo)/L2; ...
    ((1-gate)*iL-gate*i2)/Cx; ...
    (i2-load_current)/C; ...
];
y = [vout; iL; load_current; gate];
end
