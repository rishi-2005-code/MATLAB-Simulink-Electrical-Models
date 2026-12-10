function [dx, y] = eq_matrix_converter(t, x, p)
% Three-to-three direct matrix converter.
% SI parameters, initial state and output order are in catalog.json.
Vpk = p.Vpk;
Hz = p.Hz;
R = p.R;
m = p.m;
Fout = p.Fout;
L = p.L;
ia = x(1);
ib = x(2);
theta = 2*pi*Hz*t;
outangle = 2*pi*Fout*t;
sourcea = Vpk*cos(theta+0);
sourceb = Vpk*cos(theta+-2*pi/3);
sourcec = Vpk*cos(theta+2*pi/3);
daa = (1+2*m*cos(outangle+0)*cos(theta+0))/3;
dab = (1+2*m*cos(outangle+0)*cos(theta+-2*pi/3))/3;
dac = (1+2*m*cos(outangle+0)*cos(theta+2*pi/3))/3;
va = daa*sourcea+dab*sourceb+dac*sourcec;
dba = (1+2*m*cos(outangle+-2*pi/3)*cos(theta+0))/3;
dbb = (1+2*m*cos(outangle+-2*pi/3)*cos(theta+-2*pi/3))/3;
dbc = (1+2*m*cos(outangle+-2*pi/3)*cos(theta+2*pi/3))/3;
vb = dba*sourcea+dbb*sourceb+dbc*sourcec;
dca = (1+2*m*cos(outangle+2*pi/3)*cos(theta+0))/3;
dcb = (1+2*m*cos(outangle+2*pi/3)*cos(theta+-2*pi/3))/3;
dcc = (1+2*m*cos(outangle+2*pi/3)*cos(theta+2*pi/3))/3;
vc = dca*sourcea+dcb*sourceb+dcc*sourcec;
vab = va-vb;
ic = -ia-ib;
dx = [ ...
    (va-R*ia)/L; ...
    (vb-R*ib)/L; ...
];
y = [vab; ia; ib; ic];
end
