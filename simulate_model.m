function data = simulate_model(id, overrides)
%SIMULATE_MODEL Integrate the MATLAB equations and optionally plot each output.
% data = simulate_model('im_three_phase');
% data = simulate_model('buck',struct('Vin',30));
cfg = model_catalog(id);
root = fileparts(mfilename('fullpath'));
addpath(fullfile(root,'matlab'));
p = cfg.parameters;
if nargin > 1
    validateattributes(overrides,{'struct'},{'scalar'});
    keys = fieldnames(overrides);
    for k = 1:numel(keys)
        field = keys{k};
        if ~isfield(p,field)
            error('models:Parameter','Unknown parameter "%s" for %s.',field,cfg.id);
        end
        validateattributes(overrides.(field),{'numeric'},{'real','finite','scalar'});
        p.(field) = overrides.(field);
    end
end
rhs = str2func(['eq_' cfg.id]);
x = double(cfg.initial(:));
count = round(cfg.stop / cfg.step);
t = (0:count)' * cfg.step;
h = cfg.step;
values = zeros(numel(t),numel(cfg.outputs));
for n = 1:numel(t)
    [k1, y] = rhs(t(n),x,p);
    if any(~isfinite(y(:))) || any(~isfinite(k1(:)))
        error('models:NonfiniteTrajectory','Nonfinite trajectory at %.9g s in %s. Check parameters and step size.',t(n),cfg.id);
    end
    values(n,:) = y(:)';
    if n <= count && ~isempty(x)
        k2 = rhs(t(n)+h/2, x+h*k1/2,p);
        k3 = rhs(t(n)+h/2, x+h*k2/2,p);
        k4 = rhs(t(n)+h, x+h*k3,p);
        x = x+h*(k1+2*k2+2*k3+k4)/6;
        if any(~isfinite(x))
            error('models:NonfiniteState','Nonfinite state at %.9g s in %s. Check parameters and step size.',t(n)+h,cfg.id);
        end
    end
end
assert(all(isfinite(values(:))), 'Nonfinite trajectory. Check the parameters and step size.');
data = array2table([t values], 'VariableNames',[{'time_s'}; cfg.outputs(:)]');
if nargout == 0
    figure('Name',cfg.title);
    tiledlayout(numel(cfg.outputs),1,'TileSpacing','compact');
    for k = 1:numel(cfg.outputs)
        nexttile;
        plot(t,values(:,k),'LineWidth',1);
        ylabel(cfg.outputs{k},'Interpreter','none');
        grid on
    end
    xlabel('Time (s)');
end
end
