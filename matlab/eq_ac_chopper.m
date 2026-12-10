function [dx, y] = eq_ac_chopper(t, x, p)
% PWM AC buck chopper.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
R = p.R;
fsw = p.fsw;
duty = p.duty;
theta = 2*pi*Hz*t;
vin = Vpk*sin(theta);
gate = (fsw*t-floor(fsw*t))<duty;
vout = vin*gate;
current = vout/R;
dx = zeros(0,1);
y = [vin; vout; current];
end
