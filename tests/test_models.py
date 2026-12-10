"""Physics checks and diagram-to-equation parity for every catalog entry."""
import math
import re
import unittest
from functools import cache
import numpy as np
from numeric import ROOT, MODELS, equation, simulate


def read_diagram(text):
    blocks={}
    for record in re.findall(r"^    Block \{\n(.*?)^    \}",text,re.M|re.S):
        fields=dict(re.findall(r'^      (\w+) (.+)$',record,re.M))
        fields={k:v.strip('"') for k,v in fields.items()}
        if fields["BlockType"] == "Mux":
            assert fields["Ports"] == f'[{fields["Inputs"]}, 1]', fields["Name"]
        blocks[fields["Name"]]=fields
    wires={}
    for line in re.findall(r"^    Line \{\n(.*?)^    \}",text,re.M|re.S):
        src=re.search(r'SrcBlock "([^"]+)"',line)[1]
        for target,port in re.findall(r'DstBlock "([^"]+)"\s+DstPort (\d+)',line):
            assert (target,int(port)) not in wires
            wires[target,int(port)]=src
    return blocks,wires


def diagram_outputs(m,t,x):
    text=(ROOT/"models"/m.group/("em_"+m.key+".mdl")).read_text()
    blocks,wires=read_diagram(text)
    writers={b["GotoTag"]:name for name,b in blocks.items() if b["BlockType"]=="Goto"}
    math_env={n:getattr(math,n) for n in ("sin","cos","asin","sqrt","floor")}
    math_env["abs"]=abs

    @cache
    def value(name):
        b=blocks[name]
        kind=b["BlockType"]
        if kind=="Clock": return t
        if kind=="Constant": return float(b["Value"])
        if kind=="From": return value(wires[writers[b["GotoTag"]],1])
        if kind=="Integrator": return x[list(m.states).index(name.removeprefix("Integrate "))]
        if kind=="Mux": return [value(wires[name,i+1]) for i in range(int(b["Inputs"]))]
        if kind=="Fcn":
            inputs=value(wires[name,1])
            if not isinstance(inputs,list):
                inputs=[inputs]
            expr=re.sub(r"u\((\d+)\)",lambda a:f"u[{int(a[1])-1}]",b["Expr"]).replace("^","**")
            return eval(expr,{"__builtins__":{}},dict(math_env,u=inputs))
        raise ValueError(kind)

    for name,b in blocks.items():
        if b["BlockType"] in ("From","Fcn","Mux"):
            value(name)
    assert wires["Measurements",1]==wires["Waveforms",1]
    return ([value(wires["Integrate "+name,1]) for name in m.states],value(wires["Measurements",1]))


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.traces={key:simulate(m) for key,m in MODELS.items()}

    def test_finite_complete_trajectories(self):
        for key,(t,y) in self.traces.items():
            with self.subTest(key=key):
                self.assertAlmostEqual(t[-1],MODELS[key].stop)
                self.assertTrue(all(np.isfinite(a).all() for a in y.values()))

    def test_diagram_ports_match_state_and_output_equations(self):
        rng=np.random.default_rng(305)
        for m in MODELS.values():
            ref=equation(m)
            for t in (0,0.0137,m.stop*0.67):
                with self.subTest(model=m.key,t=t):
                    x=np.array(list(m.states.values()),dtype=float)+rng.uniform(0.03,0.1,len(m.states))
                    actual=diagram_outputs(m,t,x)
                    expected=ref(t,x)
                    for a,e in zip(actual,expected):
                        np.testing.assert_allclose(a,e,rtol=2e-11,atol=1e-9)

    def test_induction_starting_and_normal_slip(self):
        for key in ("im_three_phase","im_wound_rotor","im_capacitor_run","im_two_capacitor"):
            t,y=self.traces[key]
            self.assertGreater(y["rpm"][-1],1300,key)
            self.assertLess(y["rpm"][-1],1500,key)
            np.testing.assert_allclose(y["slip"],1-y["rpm"]/1500)
        np.testing.assert_allclose(self.traces["im_single_winding"][1]["rpm"],0,atol=1e-12)
        a=self.traces["im_three_phase"][1]["ia"]
        b=self.traces["im_wound_rotor"][1]["ia"]
        self.assertGreater(np.max(abs(a[:200]-b[:200])),1)

    def test_generator_sign_and_resistive_power_balance(self):
        for key in ("sync_generator","pm_generator"):
            y=self.traces[key][1]
            np.testing.assert_allclose(y["power_out"],1.5*MODELS[key].params["Rload"]*(
                y["idq"]**2+y["iqq"]**2),rtol=1e-10)
            self.assertGreater(y["power_out"][-1],0)
            self.assertLess(y["torque"][-1],0)

    def test_dc_dc_nominal_equilibria(self):
        gains=dict(buck=0.4,boost=1/0.6,buck_boost=-0.4/0.6,cuk=-0.4/0.6,
                   sepic=0.4/0.6,zeta=0.4/0.6,flyback=0.8*0.4/0.6,forward=0.7*0.4)
        for key,gain in gains.items():
            m=MODELS[key]
            deriv,y=equation(m)(0,list(m.states.values()))
            np.testing.assert_allclose(deriv,0,atol=2e-10,err_msg=key)
            self.assertAlmostEqual(y[0],gain*m.params["Vin"],msg=key)

    def test_rectified_means(self):
        v=100;alpha=math.pi/6
        means=dict(diode_half=v/math.pi,diode_bridge=2*v/math.pi,diode_three=3*math.sqrt(3)*v/math.pi,
                   thyristor_single=2*v*math.cos(alpha)/math.pi,
                   thyristor_three=3*math.sqrt(3)*v*math.cos(alpha)/math.pi,
                   semi_bridge=v*(1+math.cos(alpha))/math.pi)
        for key,expected in means.items():
            t,y=self.traces[key]
            self.assertAlmostEqual(np.mean(y["vout"][:-1]),expected,delta=0.15,msg=key)
            self.assertGreaterEqual(np.min(y["current"]),-1e-10,key)

    def test_signed_power_and_inverter_constraints(self):
        y=self.traces["bidirectional"][1]["load_current"]
        self.assertLess(y[0],0)
        self.assertGreater(y[-1],0)
        y=self.traces["dual_active_bridge"][1]
        self.assertGreater(y["power"][0],0)
        self.assertLess(y["power"][-1],0)
        for k in ("vsi_three","vsi_six","vsi_npc","matrix_converter","bldc_six_step"):
            y=self.traces[k][1]
            np.testing.assert_allclose(y["ia"]+y["ib"]+y["ic"],0,atol=1e-12)
        self.assertEqual(set(np.unique(self.traces["vsi_npc"][1]["vab"])),{-100,-50,0,50,100})
        y=self.traces["pwm_rectifier_dq"][1]
        self.assertLess(abs(y["vbus"][-1]-250),1)

    def test_matrix_transfer_and_ac_regulator_rms(self):
        t,y=self.traces["matrix_converter"]
        a=2*math.pi*30*t
        np.testing.assert_allclose(y["vab"],45*(np.cos(a)-np.cos(a-2*math.pi/3)),atol=1e-10)
        v=self.traces["ac_regulator"][1]["vout"][:-1]
        a=math.pi/3
        expected=100*math.sqrt((math.pi-a+math.sin(2*a)/2)/(2*math.pi))
        self.assertAlmostEqual(np.sqrt(np.mean(v*v)),expected,delta=0.15)
