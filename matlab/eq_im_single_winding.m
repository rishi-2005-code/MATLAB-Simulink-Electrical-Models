function [dx, y] = eq_im_single_winding(t, x, p)
% Single-phase induction motor with open auxiliary winding.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
pp = p.pp;
RsB = p.RsB;
Rr = p.Rr;
Ls = p.Ls;
Lr = p.Lr;
Lm = p.Lm;
J = p.J;
B = p.B;
fan = p.fan;
psb = x(1);
pra = x(2);
prb = x(3);
speed = x(4);
det = Ls*Lr-Lm^2;
ia = 0;
ib = (Lr*psb-Lm*prb)/det;
ira = pra/Lr;
irb = (Ls*prb-Lm*psb)/det;
angle = 2*pi*Hz*t;
vb = Vpk*sin(angle);
rotorR = Rr;
torque = pp*Lm*ira*ib;
rpm = speed*30/pi;
slip = 1-pp*speed/(2*pi*Hz);
dx = [ ...
    vb-RsB*ib; ...
    -rotorR*ira-pp*speed*prb; ...
    -rotorR*irb+pp*speed*pra; ...
    (torque-B*speed-fan*speed*abs(speed))/J; ...
];
y = [rpm; torque; ia; ib; slip];
end
