"""Ideal power stages. The sign conventions and fidelity are recorded per experiment."""
from math import pi
from spec import Model


def dc_stage(kind):
    names = dict(buck="Buck", boost="Boost", buck_boost="Inverting buck-boost",
                 cuk="Cuk", sepic="SEPIC", zeta="Zeta", flyback="Isolated flyback",
                 forward="Isolated forward", buck_pwm="Synchronous PWM buck",
                 bidirectional="Bidirectional synchronous half-bridge")
    p=dict(Vin=24, D0=0.4, delta=0.05, change=0.02, R=12, L=0.002, C=0.00047)
    s=dict(duty="D0+delta*(t>=change)", gate="duty")
    note="Ideal lossless, continuous-conduction, duty-averaged power stage with a resistive load."
    d0=p["D0"]; vin=p["Vin"]; multiplier=d0/(1-d0)
    x={}; d={}
    if kind in ("buck","forward","buck_pwm","bidirectional"):
        voltage=vin*d0
        drive="Vin"
        if kind=="forward":
            p["turns"]=0.7
            voltage*=p["turns"]
            drive="turns*Vin"
            note+=" Ideal reset winding and transformer; the default duty stays below 0.5."
        if kind=="buck_pwm":
            p["fsw"]=5000
            s["gate"]="(t*fsw-floor(t*fsw))<duty"
            note="Ideal synchronous complementary PWM switches and LC filter. The triangular current ripple is resolved."
        if kind=="bidirectional":
            p.update(Vbus=12, Rbus=0.6, delta=0.25)
            note=("A stiff low-side battery behind a series resistance replaces the passive load. "
                  "The duty step reverses inductor current from discharge to charge.")
            x.update(iL=(voltage-12)/0.6, vo=voltage)
            s["load_current"]="(vo-Vbus)/Rbus"
            del p["R"]
        else:
            x.update(iL=voltage/p["R"],vo=voltage)
            s["load_current"]="vo/R"
        d.update(iL=f"(gate*{drive}-vo)/L",vo="(iL-load_current)/C")
    elif kind in ("boost","buck_boost","flyback"):
        n=0.8 if kind=="flyback" else 1
        voltage=vin/(1-d0) if kind=="boost" else n*vin*multiplier
        x.update(iL=n*voltage/(p["R"]*(1-d0)),vo=voltage)
        s["load_current"]="vo/R"
        if kind=="flyback":
            p["turns"]=n
            d.update(iL="(gate*Vin-(1-gate)*vo/turns)/L",
                     vo="((1-gate)*iL/turns-load_current)/C")
            note+=" Turns ratio is secondary/primary and L is the primary magnetizing inductance."
        else:
            drive="Vin" if kind=="boost" else "gate*Vin"
            d.update(iL=f"({drive}-(1-gate)*vo)/L",vo="((1-gate)*iL-load_current)/C")
    else:
        voltage=vin*multiplier
        p.update(L2=0.003,Cx=0.00033)
        cap={"cuk":vin/(1-d0),"sepic":vin,"zeta":voltage}[kind]
        x.update(iL=multiplier*voltage/p["R"],i2=voltage/p["R"],vx=cap,vo=voltage)
        s["load_current"]="vo/R"
        d.update(vx="((1-gate)*iL-gate*i2)/Cx",vo="(i2-load_current)/C")
        if kind=="cuk":
            d.update(iL="(Vin-(1-gate)*vx)/L",i2="(gate*vx-vo)/L2")
        elif kind=="sepic":
            d.update(iL="(Vin-(1-gate)*(vx+vo))/L",i2="(gate*vx-(1-gate)*vo)/L2",
                     vo="((1-gate)*(iL+i2)-load_current)/C")
        else:
            d.update(iL="(gate*Vin-(1-gate)*vx)/L",i2="(gate*(Vin+vx)-vo)/L2")
    s["vout"]="-vo" if kind in ("cuk","buck_boost") else "vo"
    return Model(kind,names[kind]+" converter","dc_dc",note,p,x,s,d,
                 ("vout","iL","load_current","gate"),0.06,0.000001 if kind=="buck_pwm" else 0.00002)


def dual_active_bridge():
    p=dict(V1=48, Vref=24, turns=2, fsw=20000, Llk=0.00012, C=0.001, R=0.6, phi=0.32)
    s=dict(phase="phi*(1-2*(t>=0.025))",
           transfer="turns*V1*phase*(1-abs(phase)/pi)/(2*pi*fsw*Llk)",
           power="transfer*vo", battery="(vo-Vref)/R")
    return Model("dual_active_bridge","Dual-active-bridge isolated converter","dc_dc",
                 "Single-phase-shift averaged bridge power law. The secondary DC link is connected to a "
                 "Thevenin battery; positive transfer current charges the DC link. turns=Nprimary/Nsecondary.",
                 p,dict(vo=24),s,dict(vo="(transfer-battery)/C"),("vo","transfer","power","phase"),0.06,0.00002)


def ac_waveforms():
    return dict(theta="2*pi*Hz*t", va="Vpk*sin(theta)", vb="Vpk*sin(theta-2*pi/3)",
                vc="Vpk*sin(theta+2*pi/3)", hiab="(va+vb+abs(va-vb))/2", loab="(va+vb-abs(va-vb))/2",
                high="(hiab+vc+abs(hiab-vc))/2", low="(loab+vc-abs(loab-vc))/2")


def rectifier(kind):
    names=dict(diode_half="Single-phase half-wave diode rectifier",diode_bridge="Single-phase diode bridge",
               diode_three="Three-phase six-pulse diode bridge",thyristor_single="Single-phase full SCR bridge",
               thyristor_three="Three-phase six-pulse full SCR bridge",semi_bridge="Single-phase semi-controlled bridge")
    controlled=kind in ("thyristor_single","thyristor_three","semi_bridge")
    p=dict(Vpk=100,Hz=50,R=12)
    if kind=="diode_three":
        s=ac_waveforms()
        s["vout"]="high-low"
    else:
        s=dict(theta="2*pi*Hz*t",va="Vpk*sin(theta)")
    if controlled:
        p["alpha"]=pi/6
        if kind=="thyristor_single":
            s["vout"]="va*(2*(sin(theta-alpha)>=0)-1)"
        elif kind=="thyristor_three":
            s["sector"]="theta-alpha+pi/6"
            s["vout"]="sqrt(3)*Vpk*cos(sector-floor(sector/(pi/3))*(pi/3)-pi/6+alpha)"
        else:
            s["phase"]="theta-pi*floor(theta/pi)"
            s["vout"]="abs(va)*(phase>=alpha)"
    elif kind=="diode_half":
        s["vout"]="(va+abs(va))/2"
    elif kind=="diode_bridge":
        s["vout"]="abs(va)"
    if kind in ("thyristor_single","thyristor_three"):
        p["L"]=0.20
        x=dict(current=5); rates=dict(current="(vout-R*current)/L")
        note="Ideal continuous-current RL bridge with a fixed firing delay and instantaneous commutation."
    else:
        s["current"]="vout/R";x={};rates={}
        note="Ideal devices with a resistive load; no filter capacitor or source impedance."
    return Model(kind,names[kind],"ac_dc",note,p,x,s,rates,("vout","current"),0.08,0.00002)


def inverter(kind):
    names=dict(vsi_half="Single-phase PWM half-bridge inverter",vsi_full="Single-phase unipolar H-bridge inverter",
               vsi_three="Three-phase sinusoidal PWM inverter",vsi_six="Three-phase six-step inverter",
               vsi_npc="Three-level neutral-point-clamped PWM inverter")
    p=dict(Vdc=100,Hz=50,fsw=2000,m=0.8,R=8,L=0.012)
    s=dict(theta="2*pi*Hz*t", frac="fsw*t-floor(fsw*t)", carrier="4*abs(frac-0.5)-1")
    three=kind in ("vsi_three","vsi_six","vsi_npc")
    for phase,shift in (("a","0"),("b","-2*pi/3"),("c","2*pi/3")) if three else (("a","0"),):
        ref="ref"+phase
        s[ref]=f"m*sin(theta+{shift})"
        level=f"(2*({ref}>=carrier)-1)"
        if kind=="vsi_npc":
            level=f"(1.0*({ref}>=(carrier+1)/2)+1.0*({ref}>=(carrier-1)/2)-1)"
        if kind=="vsi_six":
            level=f"(2*({ref}>=0)-1)"
        s["pole"+phase]=f"0.5*Vdc*{level}"
    if three:
        s.update(neutral="(polea+poleb+polec)/3",vout="polea-neutral",vab="polea-poleb",ic="-ia-ib")
        x=dict(ia=0,ib=0);d=dict(ia="(vout-R*ia)/L",ib="(poleb-neutral-R*ib)/L")
        outputs=("vab","vout","ia","ib","ic")
    else:
        s["vout"]="polea" if kind=="vsi_half" else "polea-0.5*Vdc*(2*(-refa>=carrier)-1)"
        x=dict(ia=0);d=dict(ia="(vout-R*ia)/L");outputs=("vout","ia")
    note="Ideal switching-function bridge feeding an RL load. No dead time or switching loss."
    if kind=="vsi_npc":
        note+=" Level-shifted carriers produce three pole levels with an ideally balanced split DC link."
    return Model(kind,names[kind],"dc_ac",note,p,x,s,d,outputs,0.06,0.0000025)


def ac_controller(kind):
    names=dict(ac_regulator="Single-phase AC voltage controller",ac_chopper="PWM AC buck chopper",
               cycloconverter="Single-phase step-down cycloconverter",
               matrix_converter="Three-to-three direct matrix converter")
    p=dict(Vpk=100,Hz=50,R=10)
    s=dict(theta="2*pi*Hz*t",vin="Vpk*sin(theta)")
    if kind=="ac_regulator":
        p["alpha"]=pi/3
        s.update(phase="theta-pi*floor(theta/pi)",vout="vin*(phase>=alpha)")
        note="Antiparallel ideal SCRs with firing-angle control and a resistive load."
    elif kind=="ac_chopper":
        p.update(fsw=2000,duty=0.65)
        s.update(gate="(fsw*t-floor(fsw*t))<duty",vout="vin*gate")
        note="Ideal bidirectional AC switch, fixed duty PWM and a resistive load."
    elif kind=="cycloconverter":
        p["division"]=5
        s["vout"]="abs(vin)*(2*(sin(theta/division)>=0)-1)"
        note="Two ideal bridge groups select positive or negative input half-waves at a 5:1 frequency reduction, with a resistive load."
    else:
        p.update(m=0.45, Fout=30,L=0.02)
        s=dict(theta="2*pi*Hz*t",outangle="2*pi*Fout*t")
        for phase,shift in (("a","0"),("b","-2*pi/3"),("c","2*pi/3")):
            s["source"+phase]=f"Vpk*cos(theta+{shift})"
        for dest,shift in (("a","0"),("b","-2*pi/3"),("c","2*pi/3")):
            for src,ishift in (("a","0"),("b","-2*pi/3"),("c","2*pi/3")):
                s["d"+dest+src]=f"(1+2*m*cos(outangle+{shift})*cos(theta+{ishift}))/3"
            s["v"+dest]="+".join("d"+dest+src+"*source"+src for src in "abc")
        s.update(vab="va-vb",ic="-ia-ib")
        return Model(kind,names[kind],"ac_ac","Ideal averaged direct duty-matrix modulation with a balanced "
                     "three-phase RL load. Set 0 <= m <= 0.5 for nonnegative connection duties.",p,
                     dict(ia=0,ib=0),s,dict(ia="(va-R*ia)/L",ib="(vb-R*ib)/L"),
                     ("vab","ia","ib","ic"),0.10,0.00002)
    s["current"]="vout/R"
    return Model(kind,names[kind],"ac_ac",note,p,{},s,{},("vin","vout","current"),
                 0.10,0.0000025 if kind=="ac_chopper" else 0.00002)


def interleaved_boost():
    p=dict(Vin=24,D=0.4,fsw=5000,L=0.002,C=0.00047,R=12)
    s=dict(tick="fsw*t", ga="(tick-floor(tick))<D", gb="(tick+0.5-floor(tick+0.5))<D",
           input_current="ia+ib")
    x=dict(ia=40/(12*1.2),ib=40/(12*1.2),vo=40)
    d=dict(ia="(Vin-(1-ga)*vo)/L", ib="(Vin-(1-gb)*vo)/L",
           vo="((1-ga)*ia+(1-gb)*ib-vo/R)/C")
    return Model("boost_interleaved","Two-phase interleaved synchronous boost","dc_dc",
                 "Two ideal synchronous switching legs are offset by half a switching period. "
                 "Compare the summed input-current ripple against either branch.",p,x,s,d,
                 ("vo","input_current","ia","ib"),0.008,0.000001)


def resonant_inverter():
    p=dict(Vdc=48,fsw=1000,R=6,L=0.004,C=0.0000063)
    s=dict(vbridge="Vdc*(2*(sin(2*pi*fsw*t)>=0)-1)",load_voltage="R*current")
    d=dict(current="(vbridge-R*current-vcap)/L",vcap="current/C")
    return Model("series_resonant","Full-bridge series resonant inverter","dc_ac",
                 "A bipolar bridge drives a series RLC tank near its natural frequency. "
                 "Observe capacitor voltage magnification and the filtered load current.",p,
                 dict(current=0,vcap=0),s,d,("vbridge","load_voltage","current","vcap"),0.014,0.000001)


def active_rectifier():
    p=dict(Vpk=100,Hz=50,L=0.005,R=0.25,C=0.001,Vref=250,Rload=120,Kv=0.12,Ki=4)
    s=dict(we="2*pi*Hz", iref="Vref^2/(1.5*Vpk*Rload)+Kv*(Vref-vbus)",
           vd="Vpk-R*idq+we*L*iqq-Ki*(iref-idq)", vq="-R*iqq-we*L*idq+Ki*iqq",
           ac_power="1.5*(vd*idq+vq*iqq)")
    d=dict(idq="(Vpk-R*idq+we*L*iqq-vd)/L", iqq="(-R*iqq-we*L*idq-vq)/L",
           vbus="(ac_power/vbus-vbus/Rload)/C")
    return Model("pwm_rectifier_dq","Three-phase active PWM rectifier in dq","ac_dc",
                 "Averaged lossless bridge, grid-voltage-aligned frame and decoupled current control. "
                 "The DC bus is precharged; use operating points within the modulation range.",p,
                 dict(idq=0,iqq=0,vbus=240),s,d,("vbus","idq","iqq","ac_power"),0.15,0.00002)


def models():
    return ([dc_stage(k) for k in ("buck","boost","buck_boost","cuk","sepic","zeta","flyback","forward","buck_pwm","bidirectional")]
            + [dual_active_bridge(),interleaved_boost(),resonant_inverter(),active_rectifier()]
            + [rectifier(k) for k in ("diode_half","diode_bridge","diode_three","thyristor_single","thyristor_three","semi_bridge")]
            + [inverter(k) for k in ("vsi_half","vsi_full","vsi_three","vsi_six","vsi_npc")]
            + [ac_controller(k) for k in ("ac_regulator","ac_chopper","cycloconverter","matrix_converter")])
