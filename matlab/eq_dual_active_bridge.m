function [dx, y] = eq_dual_active_bridge(t, x, p)
% Dual-active-bridge isolated converter.
% SI parameters, initial state and output order are in catalog.json.
V1 = p.V1;
Vref = p.Vref;
turns = p.turns;
fsw = p.fsw;
Llk = p.Llk;
C = p.C;
R = p.R;
phi = p.phi;
vo = x(1);
phase = phi*(1-2*(t>=0.025));
transfer = turns*V1*phase*(1-abs(phase)/pi)/(2*pi*fsw*Llk);
power = transfer*vo;
battery = (vo-Vref)/R;
dx = [ ...
    (transfer-battery)/C; ...
];
y = [vo; transfer; power; phase];
end
