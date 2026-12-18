# MATLAB and Simulink Electrical Models

Fifty runnable electrical-machine and power-converter experiments. Each entry includes a standalone Simulink block diagram, a MATLAB state-equation function, editable parameters, and a reference experiment. The catalog covers 21 machine models and 29 converters. [Browse the catalog](CATALOG.md).

![Reference trajectories for three electrical machines](docs/machine-startup.png)

The curves above are numerical integrations of the example equations. Parameter sets are illustrative and use SI units. Use measured nameplate and equivalent-circuit data when matching a particular machine.

## Start in MATLAB

Download or clone the repository, unzip it if necessary, and make its root folder the MATLAB current folder.

```matlab
model_catalog                            % List experiment IDs
open_model('im_three_phase')             % Open the native Simulink block diagram
simulate_model('im_capacitor_run')       % Plot currents, speed, torque and slip
g = simulate_model('sync_generator');    % Return a table for your own analysis
plot(g.time_s,g.power_out); grid on
xlabel('Time (s)'); ylabel('Exported power (W)');
```

Press **Run** in Simulink and open **Waveforms**. The scope and root output use the column order listed in the catalog. The MATLAB-only runner uses fixed-step fourth-order Runge–Kutta and works independently of Simulink. The MATLAB runner targets R2020a or newer. The Simulink workflow targets R2024b and uses standard Simulink blocks throughout.

## What to try

| Question | Models to open | What to measure |
| --- | --- | --- |
| Why does a single-phase induction motor need a starting mechanism? | `im_single_winding`, `im_capacitor_run`, `im_two_capacitor` | Compare starting torque and acceleration. The two-capacitor example disconnects the extra capacitor at 0.8 s. |
| What does external rotor resistance change? | `im_three_phase`, `im_wound_rotor` | Compare starting phase current and speed before the rotor resistance is bypassed at 0.3 s. |
| How does a generator supply a load? | `sync_generator`, `pm_generator` | Compare positive exported power, negative electromagnetic torque, and governor speed droop. |
| Which DC–DC topologies invert voltage? | `buck_boost`, `cuk`, `sepic`, `zeta` | Inspect signed output voltage before and after the duty step. |
| What does averaging remove? | `buck`, `buck_pwm`, `boost_interleaved` | Zoom into the inductor-current ripple at switching-period resolution. |
| How do different bridges affect an RL load? | `vsi_three`, `vsi_six`, `vsi_npc` | Compare line-to-line voltage levels and phase-current waveforms. |

## Change an experiment

```matlab
c = model_catalog('buck');
disp(c.parameters)
a = simulate_model('buck');
b = simulate_model('buck', struct('delta',0.10));
plot(a.time_s,a.vout,b.time_s,b.vout); grid on
legend('Duty step to 0.45','Duty step to 0.50')
```

In each diagram, edit the named **Constant** blocks to change parameters and the **Integrator** blocks to change initial conditions. The ordinary MATLAB functions live under `matlab/` and take time, state and parameter arguments. Source equations and default operating points are also grouped by physical family in `tools/machines.py` and `tools/converters.py`. Run `python tools/build.py` to regenerate the distributed diagrams, MATLAB functions and catalog after editing those definitions. Parameter overrides in the MATLAB runner retain the published initial states and timestep. Recalculate those for a new steady operating point or a substantially faster circuit.

## Save a reproducible lab experiment

To share a numerical experiment without requiring another reader to reproduce your exact MATLAB session, save the sampled trajectories and the configuration together. For example, compare the default buck converter against a duty-step override:

```matlab
id = 'buck';
cfg = model_catalog(id);
overrides = struct('delta', 0.10);
baseline = simulate_model(id);
modified = simulate_model(id, overrides);
assert(isequal(baseline.time_s, modified.time_s));
writetable(baseline, 'buck_baseline.csv');
writetable(modified, 'buck_modified.csv');
matlab_version = version;
save('buck_experiment.mat', 'id', 'cfg', 'overrides', 'matlab_version');
```

Record the Git commit (`git rev-parse HEAD`), whether MATLAB or Simulink produced the results, and the units and time window used for each reported measurement. Compare signed voltages rather than magnitudes when assessing inverting stages. A finite simulated waveform is not proof that a converter stays within its assumed operating mode or hardware ratings; check these separately before interpreting the results.

## Formats and validation

Open the [native SLX models](slx) directly in Simulink, or use the [model catalog](CATALOG.md) to choose a specific experiment. Both SLX and text-format MDL diagrams are checked in. Each diagram uses Constant, Clock, Fcn, Mux, Goto/From, Integrator and output blocks as applicable. The block names identify the intermediate quantities and equations. To write `.slx` versions into a new directory with MATLAB and Simulink installed, run:

```matlab
paths = export_slx(fullfile(pwd,'slx_export'));
```

The GitHub Actions workflow is configured to export the models, simulate each MDL and SLX, compare their trajectories with the checked-in SLX copies and attach the fresh exports to the successful run. To repeat this locally, start with a fresh `slx_export` location and run `addpath('tests'); validate_simulink`. The separate Python check integrates every default experiment and verifies the diagram connections, nominal converter gains, rectified means, generator sign, motor slip and current conservation.

```bash
python -m pip install numpy
python -m unittest discover -s tests -v
```

## Model scope and conventions

- **Induction machines.** The three-phase models use amplitude-invariant stationary alpha-beta quantities. The single-phase models use orthogonal windings referred to equal turns. The default three-phase supply is 50 Hz with two pole pairs, giving 1500 rpm synchronous speed.
- **Synchronous machines.** Stator currents enter the machine. Positive torque accelerates the rotor, and `power_out` is positive for electrical generation. Wound-field models include reciprocal d-axis/field coupling.
- **DC–DC converters.** The catalog identifies duty-averaged and individual-switching models. Most averaged stages assume continuous conduction. Voltages named `vout` carry their physical polarity. `load_current` in the inverting examples is the positive load-current magnitude.
- **Bridges and AC controllers.** Ideal bridge models omit dead time, semiconductor loss and commutation overlap. The NPC example assumes balanced DC capacitors. Continuous-current SCR examples require operating points that keep current positive.
- **Signals.** Voltage is in V, current in A, flux linkage in Wb-turn, torque in N·m, power in W and time in s. The `rpm` signal is mechanical revolutions per minute. The catalog gives each experiment's full assumptions and signal order.

## Technical references

- [MathWorks — Save models in MDL and SLX formats](https://www.mathworks.com/help/simulink/ug/save-models.html)
- [MathWorks — Simulink Fcn expression block](https://www.mathworks.com/help/simulink/slref/fcn.html)
- [MIT OpenCourseWare — Power Electronics](https://ocw.mit.edu/courses/6-622-power-electronics-spring-2023/)
