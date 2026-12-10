function [dx, y] = eq_stepper_two_phase(t, x, p)
% Two-phase PM stepper motor.
% SI parameters, initial state and output order are in catalog.json.
R = p.R;
L = p.L;
V = p.V;
K = p.K;
teeth = p.teeth;
J = p.J;
B = p.B;
Hz = p.Hz;
ia = x(1);
ib = x(2);
angle = x(3);
speed = x(4);
rot = teeth*angle;
va = V*cos(2*pi*Hz*t);
vb = V*sin(2*pi*Hz*t);
torque = K*(-ia*sin(rot)+ib*cos(rot));
position_deg = angle*180/pi;
rpm = speed*30/pi;
dx = [ ...
    (va-R*ia+K*speed*sin(rot))/L; ...
    (vb-R*ib-K*speed*cos(rot))/L; ...
    speed; ...
    (torque-B*speed)/J; ...
];
y = [position_deg; rpm; torque; ia; ib];
end
