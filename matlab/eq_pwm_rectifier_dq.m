function [dx, y] = eq_pwm_rectifier_dq(t, x, p)
% Three-phase active PWM rectifier in dq.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
L = p.L;
R = p.R;
C = p.C;
Vref = p.Vref;
Rload = p.Rload;
Kv = p.Kv;
Ki = p.Ki;
idq = x(1);
iqq = x(2);
vbus = x(3);
we = 2*pi*Hz;
iref = Vref^2/(1.5*Vpk*Rload)+Kv*(Vref-vbus);
vd = Vpk-R*idq+we*L*iqq-Ki*(iref-idq);
vq = -R*iqq-we*L*idq+Ki*iqq;
ac_power = 1.5*(vd*idq+vq*iqq);
dx = [ ...
    (Vpk-R*idq+we*L*iqq-vd)/L; ...
    (-R*iqq-we*L*idq-vq)/L; ...
    (ac_power/vbus-vbus/Rload)/C; ...
];
y = [vbus; idq; iqq; ac_power];
end
