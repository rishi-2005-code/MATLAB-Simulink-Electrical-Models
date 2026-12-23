# Fixed-step integration convergence

For one smooth reference experiment, run the MATLAB integrator with step sizes h, h/2 and h/4 while keeping initial conditions, inputs and final time unchanged. Compare on common timestamps. Compute RMS and maximum absolute differences for each output using its own physical units. For angular position, use a wrapped difference where appropriate.

For smooth nonstiff dynamics integrated with fourth-order Runge–Kutta, the ratio of coarse-to-fine errors may approach 16 before rounding error dominates. Switching events, discontinuities and stiffness can reduce convergence order; do not assume 16 is a universal acceptance threshold.

Record model ID, parameter values, step sizes and output column names. A convergence result verifies numerical consistency, not physical accuracy against a real machine.
