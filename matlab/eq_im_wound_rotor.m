function [dx, y] = eq_im_wound_rotor(t, x, p)
% Three-phase wound-rotor induction motor.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
pp = p.pp;
RsA = p.RsA;
RsB = p.RsB;
Rr = p.Rr;
Ls = p.Ls;
Lr = p.Lr;
Lm = p.Lm;
J = p.J;
B = p.B;
fan = p.fan;
Rext = p.Rext;
bypass = p.bypass;
psa = x(1);
psb = x(2);
pra = x(3);
prb = x(4);
speed = x(5);
det = Ls*Lr-Lm^2;
ia = (Lr*psa-Lm*pra)/det;
ib = (Lr*psb-Lm*prb)/det;
ira = (Ls*pra-Lm*psa)/det;
irb = (Ls*prb-Lm*psb)/det;
angle = 2*pi*Hz*t;
va = Vpk*cos(angle);
vb = Vpk*sin(angle);
rotorR = Rr+Rext*(t<bypass);
torque = 1.5*pp*(psa*ib-psb*ia);
rpm = speed*30/pi;
slip = 1-pp*speed/(2*pi*Hz);
dx = [ ...
    va-RsA*ia; ...
    vb-RsB*ib; ...
    -rotorR*ira-pp*speed*prb; ...
    -rotorR*irb+pp*speed*pra; ...
    (torque-B*speed-fan*speed*abs(speed))/J; ...
];
y = [rpm; torque; ia; ib; slip];
end
