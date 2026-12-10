"""Regenerate the standalone Simulink diagrams, MATLAB functions and catalog."""
import json
import re
from collections import defaultdict
from pathlib import Path
import converters
import machines

ROOT = Path(__file__).resolve().parents[1]
TOKEN = re.compile(r"\b[A-Za-z][A-Za-z0-9_]*\b")
FUNCTIONS = {"sin","cos","sqrt","abs","floor","asin","pi"}


def names_in(expr):
    return list(dict.fromkeys(n for n in TOKEN.findall(expr) if n not in FUNCTIONS))


def literal(n):
    return repr(n)


class Diagram:
    def __init__(self):
        self.blocks = []
        self.lines = defaultdict(list)

    def block(self, kind, name, x, y, w=100, h=24, **properties):
        self.blocks.append((kind, name, [x,y,x+w,y+h], properties))
        return name

    def wire(self, source, dest, port=1):
        self.lines[source].append((dest, port))

    def tagged(self, block, tag, x, y):
        self.wire(block, self.block("Goto", "Write "+tag, x,y, GotoTag=tag))

    def inputs(self, refs, name, x, y):
        ports = [self.block("From", f"{name} read {s}", x,y+i*30, GotoTag=s)
                 for i,s in enumerate(refs)]
        if len(ports)==1:
            return ports[0]
        mux = self.block("Mux",name+" inputs",x+130,y,5,max(24,len(ports)*30-6),Inputs=str(len(ports)))
        for i,port in enumerate(ports, 1):
            self.wire(port,mux,i)
        return mux

    def formula(self, name, expr, x, y):
        refs = names_in(expr)
        translated = TOKEN.sub(lambda m: (f"u({refs.index(m[0])+1})" if m[0] in refs else
                                            literal(3.141592653589793) if m[0]=="pi" else m[0]), expr)
        height = max(1,len(refs))*30
        center = y+height//2-12
        if refs:
            source=self.inputs(refs,name,x,y)
            blk=self.block("Fcn",name,x+161,center,114,24,Expr=translated)
            self.wire(source,blk)
        else:
            blk=self.block("Constant",name,x+161,center,114,24,Value=translated)
        return blk, center, y+height+26

    def text(self, model):
        name="em_"+model.key
        text = ["Model {", f'  Name "{name}"',"  Version 3.00",'  Solver "ode4"',
                f'  FixedStep "{literal(model.step)}"', f'  StopTime "{literal(model.stop)}"',
                '  SaveTime on','  TimeSaveName "tout"','  SaveOutput on',
                '  OutputSaveName "yout"','  SaveFormat "Matrix"','  LimitMaxRows off',
                '  System {',f'    Name "{name}"','    Location [30, 70, 1420, 830]']
        for kind,block,pos,props in self.blocks:
            text.extend(["    Block {",f"      BlockType {kind}",f'      Name "{block}"',
                         f"      Position {pos}"])
            if kind == "Mux":
                # The MDL loader allocates dynamic ports before restoring signal lines.
                text.append(f'      Ports [{props["Inputs"]}, 1]')
            for key,value in props.items():
                text.append(f'      {key} "{value}"')
            text.append("    }")
        for src,dests in self.lines.items():
            text.extend(["    Line {",f'      SrcBlock "{src}"',"      SrcPort 1"])
            for dest,port in dests:
                prefix="      "
                if len(dests)>1:
                    text.append("      Branch {")
                    prefix="        "
                text.extend([f'{prefix}DstBlock "{dest}"',f"{prefix}DstPort {port}"])
                if len(dests)>1:
                    text.append("      }")
            text.append("    }")
        return "\n".join(text+["  }","}",""])


def diagram(m):
    g=Diagram()
    uses=set(m.outputs)
    for expr in [*m.signals.values(),*m.rates.values()]:
        uses.update(names_in(expr))
    y=40
    for tag,value in [("t",None),*m.params.items()]:
        if tag not in uses:
            continue
        if tag=="t":
            b=g.block("Clock","Simulation time",30,y)
        else:
            b=g.block("Constant",tag,30,y,Value=literal(value))
        g.tagged(b,tag,160,y)
        y+=52
    y=40
    for tag,expr in m.signals.items():
        if tag in uses:
            blk,cy,y=g.formula("Calc "+tag,expr,310,y)
            g.tagged(blk,tag,620,cy)
    y=40
    for tag,initial in m.states.items():
        blk,cy,y=g.formula("Rate "+tag,m.rates[tag],775,y)
        state=g.block("Integrator","Integrate "+tag,1065,cy,65,28,InitialCondition=literal(initial))
        g.wire(blk,state)
        g.tagged(state,tag,1160,cy)
    vector=g.inputs(m.outputs,"Measurements",1340,40)
    g.wire(vector,g.block("Scope","Waveforms",1510,36,65,36))
    g.wire(vector,g.block("Outport","Measurements",1510,122,75,22,Port="1"))
    assert len({r[1] for r in g.blocks})==len(g.blocks)
    return g.text(m)


def matlab(m):
    fname="eq_"+m.key
    lines=[f"function [dx, y] = {fname}(t, x, p)",f"% {m.title}.",
           "% SI parameters, initial state and output order are in catalog.json."]
    lines.extend(f"{k} = p.{k};" for k in m.params)
    lines.extend(f"{k} = x({i});" for i,k in enumerate(m.states,1))
    lines.extend(f"{s} = {expr};" for s,expr in m.signals.items())
    if m.states:
        lines.append("dx = [ ...")
        lines.extend("    "+m.rates[k]+"; ..." for k in m.states)
        lines.append("];")
    else:
        lines.append("dx = zeros(0,1);")
    lines.extend(["y = ["+"; ".join(m.outputs)+"];","end",""])
    return "\n".join(lines)


def build():
    index=[]
    rows=["# Model catalog","","All quantities use SI units unless an output name indicates rpm or degrees.","",
          "| Model (MDL) | SLX | Family | Outputs in scope order | Experiment |","| --- | --- | --- | --- | --- |"]
    for m in machines.models()+converters.models():
        known={"t",*m.params,*m.states}
        assert set(m.rates)==set(m.states),m.key
        for name,expr in m.signals.items():
            assert name not in known and set(names_in(expr))<=known,(m.key,name,expr)
            known.add(name)
        for expr in m.rates.values():
            assert set(names_in(expr))<=known,(m.key,expr)
        assert set(m.outputs)<=known
        model_path=f"models/{m.group}/em_{m.key}.mdl"
        (ROOT/model_path).parent.mkdir(parents=True,exist_ok=True)
        (ROOT/model_path).write_text(diagram(m),encoding="utf-8")
        (ROOT/"matlab"/f"eq_{m.key}.m").write_text(matlab(m),encoding="utf-8")
        entry=dict(id=m.key,title=m.title,family=m.group,model=model_path,
                   parameters=m.params,states=list(m.states),initial=list(m.states.values()),
                   outputs=m.outputs,stop=m.stop,step=m.step,assumptions=m.note)
        index.append(entry)
        rows.append(f"| [{m.title}]({model_path}) | [SLX](slx/{m.group}/em_{m.key}.slx) | {m.group} | {', '.join(m.outputs)} | {m.note} |")
    (ROOT/"catalog.json").write_text(json.dumps(index,indent=2)+"\n")
    (ROOT/"CATALOG.md").write_text("\n".join(rows)+"\n")


if __name__=="__main__":
    build()
