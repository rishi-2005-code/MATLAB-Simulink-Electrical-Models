function [dx, y] = eq_bldc_six_step(t, x, p)
% Brushless DC motor with six-step inverter.
% SI parameters, initial state and output order are in catalog.json.
Vdc = p.Vdc;
R = p.R;
L = p.L;
Ke = p.Ke;
pp = p.pp;
J = p.J;
B = p.B;
ia = x(1);
ib = x(2);
angle = x(3);
speed = x(4);
ic = -ia-ib;
tria = 6/pi*asin(sin(pp*angle+0+pi/6));
fa = (abs(tria+1)-abs(tria-1))/2;
va = 0.5*Vdc*(2*(fa>=0)-1)-Ke*speed*fa;
trib = 6/pi*asin(sin(pp*angle+-2*pi/3+pi/6));
fb = (abs(trib+1)-abs(trib-1))/2;
vb = 0.5*Vdc*(2*(fb>=0)-1)-Ke*speed*fb;
tric = 6/pi*asin(sin(pp*angle+2*pi/3+pi/6));
fc = (abs(tric+1)-abs(tric-1))/2;
vc = 0.5*Vdc*(2*(fc>=0)-1)-Ke*speed*fc;
neutral = (va+vb+vc)/3;
torque = Ke*(fa*ia+fb*ib+fc*ic);
rpm = speed*30/pi;
dx = [ ...
    (va-neutral-R*ia)/L; ...
    (vb-neutral-R*ib)/L; ...
    speed; ...
    (torque-B*speed)/J; ...
];
y = [rpm; torque; ia; ib; ic];
end
