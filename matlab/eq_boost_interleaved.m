function [dx, y] = eq_boost_interleaved(t, x, p)
% Two-phase interleaved synchronous boost.
% SI parameters, initial state and output order are in catalog.json.
Vin = p.Vin;
D = p.D;
fsw = p.fsw;
L = p.L;
C = p.C;
R = p.R;
ia = x(1);
ib = x(2);
vo = x(3);
tick = fsw*t;
ga = (tick-floor(tick))<D;
gb = (tick+0.5-floor(tick+0.5))<D;
input_current = ia+ib;
dx = [ ...
    (Vin-(1-ga)*vo)/L; ...
    (Vin-(1-gb)*vo)/L; ...
    ((1-ga)*ia+(1-gb)*ib-vo/R)/C; ...
];
y = [vo; input_current; ia; ib];
end
