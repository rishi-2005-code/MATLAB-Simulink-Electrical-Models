function [dx, y] = eq_dc_pm(t, x, p)
% Permanent-magnet DC motor.
% SI parameters, initial state and output order are in catalog.json.
V = p.V;
Ra = p.Ra;
La = p.La;
J = p.J;
B = p.B;
fan = p.fan;
Kt = p.Kt;
ia = x(1);
speed = x(2);
supply = V;
kflux = Kt;
emf = kflux*speed;
torque = kflux*ia;
rpm = speed*30/pi;
dx = [ ...
    (supply-Ra*ia-emf)/La; ...
    (torque-B*speed-fan*speed*abs(speed))/J; ...
];
y = [rpm; torque; ia; emf];
end
