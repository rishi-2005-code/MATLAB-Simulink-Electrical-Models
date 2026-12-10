"""Run the scalar SI equations at published steps, without a MATLAB installation."""
import math
import sys
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import machines
import converters

MODELS={m.key:m for m in machines.models()+converters.models()}


def equation(m, parameters=None):
    # Inputs are repository-owned scalar model definitions.
    env={k:getattr(math,k) for k in ("sin","cos","sqrt","pi","asin","floor")}
    p=dict(m.params,**(parameters or {}))
    env.update(p)
    lines=["def evaluate(t,x):"]
    for i,key in enumerate(m.states):
        lines.append(f"    {key} = x[{i}]")
    for key,expr in m.signals.items():
        lines.append(f"    {key} = "+expr.replace("^","**"))
    rates=[m.rates[k].replace("^","**") for k in m.states]
    lines.append("    return ["+", ".join(rates)+"], ["+", ".join(m.outputs)+"]")
    exec("\n".join(lines),env)
    return env["evaluate"]


def simulate(m):
    fn=equation(m)
    x=np.array(list(m.states.values()),dtype=float)
    h=m.step
    t=np.arange(round(m.stop/h)+1)*h
    y=np.empty((len(t),len(m.outputs)))
    for i,now in enumerate(t):
        k1,y[i]=fn(now,x)
        if x.size and i+1<len(t):
            a=np.asarray(k1)
            b=np.asarray(fn(now+h/2,x+h*a/2)[0])
            c=np.asarray(fn(now+h/2,x+h*b/2)[0])
            d=np.asarray(fn(now+h,x+h*c)[0])
            x+=h*(a+2*b+2*c+d)/6
    return t,dict(zip(m.outputs,y.T))
