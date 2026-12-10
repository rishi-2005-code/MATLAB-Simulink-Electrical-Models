function [dx, y] = eq_switched_reluctance(t, x, p)
% Three-phase 6/4 switched reluctance motor.
% SI parameters, initial state and output order are in catalog.json.
R = p.R;
V = p.V;
L0 = p.L0;
Lamp = p.Lamp;
Nr = p.Nr;
J = p.J;
B = p.B;
ia = x(1);
ib = x(2);
ic = x(3);
angle = x(4);
speed = x(5);
anga = Nr*angle+0;
La = L0-Lamp*cos(anga);
slopea = Nr*Lamp*sin(anga);
angb = Nr*angle+-2*pi/3;
Lb = L0-Lamp*cos(angb);
slopeb = Nr*Lamp*sin(angb);
angc = Nr*angle+2*pi/3;
Lc = L0-Lamp*cos(angc);
slopec = Nr*Lamp*sin(angc);
torque = 0.5*(ia^2*slopea+ib^2*slopeb+ic^2*slopec);
rpm = speed*30/pi;
dx = [ ...
    (V*(slopea>0)-R*ia-ia*speed*slopea)/La; ...
    (V*(slopeb>0)-R*ib-ib*speed*slopeb)/Lb; ...
    (V*(slopec>0)-R*ic-ic*speed*slopec)/Lc; ...
    speed; ...
    (torque-B*speed)/J; ...
];
y = [rpm; torque; ia; ib; ic];
end
