"""Rebuild the README waveform figure from the reference experiments."""
import sys
from pathlib import Path
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from numeric import MODELS, simulate


def main():
    fig, axes=plt.subplots(1,3,figsize=(12,3.4),layout="constrained")
    examples=[("im_three_phase","rpm","Three-phase induction motor","Rotor speed (rpm)"),
              ("im_two_capacitor","rpm","Single-phase induction motor","Rotor speed (rpm)"),
              ("sync_generator","power_out","Synchronous generator","Exported power (W)")]
    for ax,(key,column,title,label) in zip(axes,examples):
        t,y=simulate(MODELS[key])
        ax.plot(t,y[column],lw=1.6,color="#175a82")
        ax.set(title=title,xlabel="Time (s)",ylabel=label,xlim=(0,t[-1]))
        ax.grid(alpha=0.23)
        ax.spines[["top","right"]].set_visible(False)
        if key=="im_two_capacitor":
            ax.axvline(0.8,linestyle="--",color="#973e15",lw=1.1,label="Start capacitor removed")
            ax.legend(loc="lower right",frameon=False,fontsize=8)
    (ROOT/"docs").mkdir(exist_ok=True)
    fig.savefig(ROOT/"docs"/"machine-startup.png",dpi=155)
    plt.close(fig)


if __name__=="__main__":
    main()
