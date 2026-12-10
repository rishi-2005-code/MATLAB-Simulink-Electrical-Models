"""Machine families. Currents enter the stator terminals; speeds are mechanical rad/s."""
from spec import Model


def induction(kind):
    names = {
        "im_three_phase": "Three-phase squirrel-cage induction motor",
        "im_wound_rotor": "Three-phase wound-rotor induction motor",
        "im_capacitor_run": "Single-phase permanent-split-capacitor induction motor",
        "im_split_phase": "Single-phase resistance-split induction motor",
        "im_two_capacitor": "Single-phase capacitor-start capacitor-run induction motor",
        "im_single_winding": "Single-phase induction motor with open auxiliary winding",
    }
    single = kind not in ("im_three_phase", "im_wound_rotor")
    p = dict(Vpk=120, Hz=50, pp=2, RsA=2.4 if single else 1.4, RsB=1.4,
             Rr=1.1, Ls=0.126, Lr=0.126, Lm=0.12, J=0.022, B=0.002, fan=0.00012)
    x = dict(psa=0, psb=0, pra=0, prb=0, speed=0)
    s = dict(det="Ls*Lr-Lm^2", ia="(Lr*psa-Lm*pra)/det", ib="(Lr*psb-Lm*prb)/det",
             ira="(Ls*pra-Lm*psa)/det", irb="(Ls*prb-Lm*psb)/det",
             angle="2*pi*Hz*t", va="Vpk*cos(angle)", vb="Vpk*sin(angle)",
             rotorR="Rr", torque="1.5*pp*(psa*ib-psb*ia)", rpm="speed*30/pi",
             slip="1-pp*speed/(2*pi*Hz)")
    note = ("Amplitude-invariant stationary alpha-beta flux model with a balanced supply, "
            "linear magnetic circuit and a quadratic fan load.")
    d = dict(psa="va-RsA*ia", psb="vb-RsB*ib", pra="-rotorR*ira-pp*speed*prb",
             prb="-rotorR*irb+pp*speed*pra", speed="(torque-B*speed-fan*speed*abs(speed))/J")
    if kind == "im_wound_rotor":
        p.update(Rext=2.2, bypass=0.3)
        s["rotorR"] = "Rr+Rext*(t<bypass)"
        note += " External per-phase rotor resistance is bypassed at 0.30 s."
    if single:
        s["torque"] = "pp*(psa*ib-psb*ia)"
        s["va"] = "Vpk*sin(angle)"
        note = ("Orthogonal main (beta) and auxiliary (alpha) windings referred to equal turns; "
                "unequal winding resistances produce phase splitting. Both windings remain connected.")
        if kind in ("im_capacitor_run", "im_two_capacitor"):
            p["Crun"] = 170e-6
            x["vcap"] = 0
            s["va"] = "Vpk*sin(angle)-vcap"
            d["vcap"] = "ia/Crun"
            note += " The auxiliary winding includes a series run capacitor."
            if kind == "im_two_capacitor":
                p.update(Cstart=190e-6, cutout=0.8)
                d["vcap"] = "ia/(Crun+Cstart*(t<cutout))"
                note += " A parallel start capacitor disconnects at 0.8 s with continuous run-capacitor voltage."
        elif kind == "im_single_winding":
            del x["psa"], d["psa"], p["RsA"]
            s["ia"] = "0"
            s["ira"] = "pra/Lr"
            s["torque"] = "pp*Lm*ira*ib"
            del s["va"]
            note = ("An open auxiliary winding imposes zero alpha stator current. From exact rest "
                    "the ideal symmetric machine has zero starting torque. Change the speed integrator "
                    "initial condition to explore operation after a mechanical push.")
        else:
            p["RsA"] = 6
            note += " Use the starting interval for a resistance-start machine with a cutout switch."
    return Model(kind, names[kind], "machines", note, p, x, s, d,
                 ("rpm", "torque", "ia", "ib", "slip"), 2.4 if single else 0.8, 0.0001)


def dc(kind):
    names = dict(dc_pm="Permanent-magnet DC motor", dc_separate="Separately excited DC motor",
                 dc_shunt="Shunt-wound DC motor", dc_series="Series-wound DC motor",
                 dc_compound="Cumulative compound DC motor", universal_motor="AC universal motor")
    shunt = kind in ("dc_shunt", "dc_separate", "dc_compound")
    series = kind in ("dc_series", "dc_compound", "universal_motor")
    p = dict(V=48, Ra=1.6, La=0.028, J=0.012, B=0.004, fan=0.00008)
    x = dict(ia=0, speed=0)
    s = dict(supply="V")
    d = {}
    if shunt:
        p.update(Rf=48, Lf=2.5, Kf=0.42)
        x["field"] = 0
        if kind == "dc_separate":
            p["Vfield"] = 40
        d["field"] = ("(Vfield-Rf*field)/Lf" if kind == "dc_separate" else "(supply-Rf*field)/Lf")
    if series:
        p.update(Kseries=0.035, Rseries=0.32, Lseries=0.012)
    if kind == "universal_motor":
        p.update(Hz=50)
        s["supply"] = "V*sqrt(2)*sin(2*pi*Hz*t)"
    if kind == "dc_pm":
        p["Kt"] = 0.42
    flux = [expr for flag, expr in ((shunt, "Kf*field"), (series, "Kseries*ia"),
                                     (kind == "dc_pm", "Kt")) if flag]
    s.update(kflux="+".join(flux), emf="kflux*speed", torque="kflux*ia", rpm="speed*30/pi")
    d["ia"] = ("(supply-(Ra+Rseries)*ia-emf)/(La+Lseries)" if series else "(supply-Ra*ia-emf)/La")
    d["speed"] = "(torque-B*speed-fan*speed*abs(speed))/J"
    return Model(kind, names[kind], "machines",
                 "Armature KVL and shaft dynamics with a quadratic load. Field flux is linear; "
                 "brush drops, saturation and iron losses are omitted.", p, x, s, d,
                 ("rpm", "torque", "ia", "emf"), 0.8, 0.0002)


def synchronous(kind):
    names = dict(pmsm_surface="Surface permanent-magnet synchronous motor",
                 pmsm_interior="Interior permanent-magnet synchronous motor",
                 syn_reluctance="Synchronous reluctance motor",
                 sync_wound_motor="Wound-field synchronous motor",
                 sync_generator="Wound-field synchronous generator",
                 pm_generator="Permanent-magnet synchronous generator")
    gen = kind in ("sync_generator", "pm_generator")
    field = kind in ("sync_generator", "sync_wound_motor")
    p = dict(pp=2, R=0.7, Ld=0.032, Lq=0.032, J=0.025, B=0.003)
    x = dict(idq=0, iqq=0, speed=157.08 if gen else 0)
    s = {}
    d = {}
    if field:
        p.update(Rf=4, Lf=0.6, Vf=8, Mf=0.09)
        x["field"] = 2 if gen else 0
        s["psi"] = "Mf*field"
        # Symmetric energy coupling for amplitude-invariant dq stator currents.
        # Solve the coupled d-axis and field winding differential equations.
    else:
        p["PmFlux"] = 0 if kind == "syn_reluctance" else 0.17
        s["psi"] = "PmFlux"
    if kind == "pmsm_interior":
        p.update(Ld=0.018, Lq=0.036)
    if kind == "syn_reluctance":
        p.update(Ld=0.055, Lq=0.012)
    if gen:
        p.update(Rload=8, governor=1.5, reference=157.08)
        s.update(vd="-Rload*idq", vq="-Rload*iqq", shaft="governor*(reference-speed)")
        note = ("Islanded three-phase generator feeding a balanced resistive load. A proportional "
                "prime-mover governor holds speed with droop; exported electrical power is positive.")
    else:
        p.update(Vd=6 if kind=="syn_reluctance" else 0, Vq=24, load=0.5)
        s.update(vd="Vd", vq="Vq", shaft="-load*(t>=0.2)")
        note = ("Ideal rotor-angle-oriented voltage supply in dq; a shaft load steps at 0.2 s. "
                "This experiment assumes rotor position is available.")
    s.update(we="pp*speed", ed="vd-R*idq+we*Lq*iqq", eq="vq-R*iqq-we*(Ld*idq+psi)",
             torque="1.5*pp*(psi*iqq+(Ld-Lq)*idq*iqq)", rpm="speed*30/pi",
             power_out="-1.5*(vd*idq+vq*iqq)")
    if field:
        s.update(ef="Vf-Rf*field", det="Ld*Lf-1.5*Mf^2")
        d.update(idq="(Lf*ed-Mf*ef)/det", field="(Ld*ef-1.5*Mf*ed)/det")
    else:
        d["idq"] = "ed/Ld"
    d.update(iqq="eq/Lq", speed="(torque+shaft-B*speed)/J")
    return Model(kind, names[kind], "machines", note, p, x, s, d,
                 ("rpm", "torque", "idq", "iqq", "power_out") if gen else ("rpm","torque","idq","iqq"),
                 0.8, 0.0001)


def bldc():
    p = dict(Vdc=24, R=0.9, L=0.004, Ke=0.065, pp=4, J=0.003, B=0.001)
    x = dict(ia=0, ib=0, angle=0, speed=0)
    s = dict(ic="-ia-ib")
    for phase, shift in (("a","0"),("b","-2*pi/3"),("c","2*pi/3")):
        # Clipping a triangular wave produces 120-degree flat tops.
        s["tri"+phase] = f"6/pi*asin(sin(pp*angle+{shift}+pi/6))"
        q = "tri"+phase
        s["f"+phase] = f"(abs({q}+1)-abs({q}-1))/2"
        s["v"+phase] = f"0.5*Vdc*(2*(f{phase}>=0)-1)-Ke*speed*f{phase}"
    s.update(neutral="(va+vb+vc)/3", torque="Ke*(fa*ia+fb*ib+fc*ic)", rpm="speed*30/pi")
    d = dict(ia="(va-neutral-R*ia)/L", ib="(vb-neutral-R*ib)/L", angle="speed",
             speed="(torque-B*speed)/J")
    return Model("bldc_six_step", "Brushless DC motor with six-step inverter", "machines",
                 "Star-connected phases with trapezoidal back EMF and ideal 180-degree six-step pole voltages.",
                 p,x,s,d,("rpm","torque","ia","ib","ic"),0.3,0.000025)


def stepper():
    p=dict(R=3,L=0.012,V=4,K=0.10,teeth=50,J=0.00015,B=0.004,Hz=3)
    x=dict(ia=0,ib=0,angle=0,speed=0)
    s=dict(rot="teeth*angle", va="V*cos(2*pi*Hz*t)", vb="V*sin(2*pi*Hz*t)",
           torque="K*(-ia*sin(rot)+ib*cos(rot))", position_deg="angle*180/pi", rpm="speed*30/pi")
    d=dict(ia="(va-R*ia+K*speed*sin(rot))/L",ib="(vb-R*ib-K*speed*cos(rot))/L",
           angle="speed",speed="(torque-B*speed)/J")
    return Model("stepper_two_phase","Two-phase PM stepper motor","machines",
                 "Two sinusoidally excited phases with 50 electrical cycles per mechanical turn. "
                 "Observe tracking error during the microstepping voltage sequence.",p,x,s,d,
                 ("position_deg","rpm","torque","ia","ib"),0.6,0.0001)


def switched_reluctance():
    p=dict(R=2,V=12,L0=0.025,Lamp=0.012,Nr=4,J=0.005,B=0.003)
    x=dict(ia=0,ib=0,ic=0,angle=0,speed=0)
    s={}
    d={}
    for phase,shift in (("a","0"),("b","-2*pi/3"),("c","2*pi/3")):
        s["ang"+phase]=f"Nr*angle+{shift}"
        s["L"+phase]=f"L0-Lamp*cos(ang{phase})"
        s["slope"+phase]=f"Nr*Lamp*sin(ang{phase})"
        d["i"+phase]=f"(V*(slope{phase}>0)-R*i{phase}-i{phase}*speed*slope{phase})/L{phase}"
    s.update(torque="0.5*(ia^2*slopea+ib^2*slopeb+ic^2*slopec)",rpm="speed*30/pi")
    d.update(angle="speed",speed="(torque-B*speed)/J")
    return Model("switched_reluctance","Three-phase 6/4 switched reluctance motor","machines",
                 "Position-dependent phase inductance and co-energy torque. Ideal voltage excitation "
                 "in rising-inductance intervals, with zero-voltage freewheel after turn-off.",
                 p,x,s,d,("rpm","torque","ia","ib","ic"),0.5,0.0001)


def models():
    return ([induction(k) for k in ("im_three_phase","im_wound_rotor","im_capacitor_run","im_split_phase","im_two_capacitor","im_single_winding")]
            + [dc(k) for k in ("dc_pm","dc_separate","dc_shunt","dc_series","dc_compound","universal_motor")]
            + [synchronous(k) for k in ("pmsm_surface","pmsm_interior","syn_reluctance","sync_wound_motor","sync_generator","pm_generator")]
            + [bldc(),stepper(),switched_reluctance()])
