function [dx, y] = eq_pmsm_interior(t, x, p)
% Interior permanent-magnet synchronous motor.
% SI parameters, initial state and output order are in catalog.json.
pp = p.pp;
R = p.R;
Ld = p.Ld;
Lq = p.Lq;
J = p.J;
B = p.B;
PmFlux = p.PmFlux;
Vd = p.Vd;
Vq = p.Vq;
load = p.load;
idq = x(1);
iqq = x(2);
speed = x(3);
psi = PmFlux;
vd = Vd;
vq = Vq;
shaft = -load*(t>=0.2);
we = pp*speed;
ed = vd-R*idq+we*Lq*iqq;
eq = vq-R*iqq-we*(Ld*idq+psi);
torque = 1.5*pp*(psi*iqq+(Ld-Lq)*idq*iqq);
rpm = speed*30/pi;
power_out = -1.5*(vd*idq+vq*iqq);
dx = [ ...
    ed/Ld; ...
    eq/Lq; ...
    (torque+shaft-B*speed)/J; ...
];
y = [rpm; torque; idq; iqq];
end
