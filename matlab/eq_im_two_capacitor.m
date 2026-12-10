function [dx, y] = eq_im_two_capacitor(t, x, p)
% Single-phase capacitor-start capacitor-run induction motor.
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
Crun = p.Crun;
Cstart = p.Cstart;
cutout = p.cutout;
psa = x(1);
psb = x(2);
pra = x(3);
prb = x(4);
speed = x(5);
vcap = x(6);
det = Ls*Lr-Lm^2;
ia = (Lr*psa-Lm*pra)/det;
ib = (Lr*psb-Lm*prb)/det;
ira = (Ls*pra-Lm*psa)/det;
irb = (Ls*prb-Lm*psb)/det;
angle = 2*pi*Hz*t;
va = Vpk*sin(angle)-vcap;
vb = Vpk*sin(angle);
rotorR = Rr;
torque = pp*(psa*ib-psb*ia);
rpm = speed*30/pi;
slip = 1-pp*speed/(2*pi*Hz);
dx = [ ...
    va-RsA*ia; ...
    vb-RsB*ib; ...
    -rotorR*ira-pp*speed*prb; ...
    -rotorR*irb+pp*speed*pra; ...
    (torque-B*speed-fan*speed*abs(speed))/J; ...
    ia/(Crun+Cstart*(t<cutout)); ...
];
y = [rpm; torque; ia; ib; slip];
end
