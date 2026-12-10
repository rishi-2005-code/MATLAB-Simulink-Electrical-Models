function [dx, y] = eq_dc_compound(t, x, p)
% Cumulative compound DC motor.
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
Kseries = p.Kseries;
Rseries = p.Rseries;
Lseries = p.Lseries;
ia = x(1);
speed = x(2);
field = x(3);
supply = V;
kflux = Kf*field+Kseries*ia;
emf = kflux*speed;
torque = kflux*ia;
rpm = speed*30/pi;
dx = [ ...
    (supply-(Ra+Rseries)*ia-emf)/(La+Lseries); ...
    (torque-B*speed-fan*speed*abs(speed))/J; ...
    (supply-Rf*field)/Lf; ...
];
y = [rpm; torque; ia; emf];
end
