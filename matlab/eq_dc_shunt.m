function [dx, y] = eq_dc_shunt(t, x, p)
% Shunt-wound DC motor.
% SI parameters, initial state and output order are in catalog.json.
V = p.V;
Ra = p.Ra;
La = p.La;
J = p.J;
B = p.B;
fan = p.fan;
Rf = p.Rf;
Lf = p.Lf;
Kf = p.Kf;
ia = x(1);
speed = x(2);
field = x(3);
supply = V;
kflux = Kf*field;
emf = kflux*speed;
torque = kflux*ia;
rpm = speed*30/pi;
dx = [ ...
    (supply-Ra*ia-emf)/La; ...
    (torque-B*speed-fan*speed*abs(speed))/J; ...
    (supply-Rf*field)/Lf; ...
];
y = [rpm; torque; ia; emf];
end
