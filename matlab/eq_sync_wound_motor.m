function [dx, y] = eq_sync_wound_motor(t, x, p)
% Wound-field synchronous motor.
% SI parameters, initial state and output order are in catalog.json.
pp = p.pp;
R = p.R;
Ld = p.Ld;
Lq = p.Lq;
J = p.J;
B = p.B;
Rf = p.Rf;
Lf = p.Lf;
Vf = p.Vf;
Mf = p.Mf;
Vd = p.Vd;
Vq = p.Vq;
load = p.load;
idq = x(1);
iqq = x(2);
speed = x(3);
field = x(4);
psi = Mf*field;
vd = Vd;
vq = Vq;
shaft = -load*(t>=0.2);
we = pp*speed;
ed = vd-R*idq+we*Lq*iqq;
eq = vq-R*iqq-we*(Ld*idq+psi);
torque = 1.5*pp*(psi*iqq+(Ld-Lq)*idq*iqq);
rpm = speed*30/pi;
power_out = -1.5*(vd*idq+vq*iqq);
ef = Vf-Rf*field;
det = Ld*Lf-1.5*Mf^2;
dx = [ ...
    (Lf*ed-Mf*ef)/det; ...
    eq/Lq; ...
    (torque+shaft-B*speed)/J; ...
    (Ld*ef-1.5*Mf*ed)/det; ...
];
y = [rpm; torque; idq; iqq];
end
