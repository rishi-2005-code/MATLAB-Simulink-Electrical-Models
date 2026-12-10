function [dx, y] = eq_buck_pwm(t, x, p)
% Synchronous PWM buck converter.
% SI parameters, initial state and output order are in catalog.json.
Vin = p.Vin;
D0 = p.D0;
delta = p.delta;
change = p.change;
R = p.R;
L = p.L;
C = p.C;
fsw = p.fsw;
iL = x(1);
vo = x(2);
duty = D0+delta*(t>=change);
gate = (t*fsw-floor(t*fsw))<duty;
load_current = vo/R;
vout = vo;
dx = [ ...
    (gate*Vin-vo)/L; ...
    (iL-load_current)/C; ...
];
y = [vout; iL; load_current; gate];
end
