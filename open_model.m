function open_model(id)
%OPEN_MODEL Open the standalone Simulink diagram for an experiment.
cfg = model_catalog(id);
root = fileparts(mfilename('fullpath'));
open_system(fullfile(root,cfg.model));
end
