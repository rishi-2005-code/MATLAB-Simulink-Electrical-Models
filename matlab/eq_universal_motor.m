function [dx, y] = eq_universal_motor(t, x, p)
% AC universal motor.
% SI parameters, initial state and output order are in catalog.json.
V = p.V;
Ra = p.Ra;
La = p.La;
J = p.J;
B = p.B;
fan = p.fan;
Kseries = p.Kseries;
Rseries = p.Rseries;
Lseries = p.Lseries;
Hz = p.Hz;
ia = x(1);
speed = x(2);
supply = V*sqrt(2)*sin(2*pi*Hz*t);
kflux = Kseries*ia;
emf = kflux*speed;
torque = kflux*ia;
rpm = speed*30/pi;
dx = [ ...
    (supply-(Ra+Rseries)*ia-emf)/(La+Lseries); ...
    (torque-B*speed-fan*speed*abs(speed))/J; ...
];
y = [rpm; torque; ia; emf];
end
