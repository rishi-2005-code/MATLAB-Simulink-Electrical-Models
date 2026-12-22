function validate_simulink
% Compile and simulate every delivered diagram, including the exported SLX copies.
root = fileparts(fileparts(mfilename('fullpath')));
addpath(root);
% Run the MATLAB unit tests as part of the existing CI entry point.
unitResults = runtests(fullfile(root,'tests'));
assert(~isempty(unitResults),'No MATLAB regression tests discovered.');
assertSuccess(unitResults);
output = fullfile(root,'slx_export');
paths = export_slx(output);
catalog = model_catalog();
for k = 1:height(catalog)
    cfg = model_catalog(catalog.ID(k));
    name = ['em_' cfg.id];
    published = string(fullfile(root,'slx',cfg.family,[name '.slx']));
    assert(isfile(published),'Missing published SLX for %s.',cfg.id);
    for file = [string(fullfile(root,cfg.model)),paths(k),published]
        load_system(char(file));
        cleanup = onCleanup(@() close_system(name,0));
        simOut = sim(name,'ReturnWorkspaceOutputs','on','SaveFormat','Array', ...
            'SaveTime','on','SaveOutput','on','LimitDataPoints','off');
        t = simOut.get('tout');
        y = simOut.get('yout');
        assert(size(y,1)==numel(t) && size(y,2)==numel(cfg.outputs), ...
            'Unexpected signal dimensions for %s.',cfg.id);
        assert(all(isfinite(y(:))) && abs(t(end)-cfg.stop)<cfg.step/10, ...
            'Incomplete run for %s.',cfg.id);
        if endsWith(file,'.mdl')
            original = y;
            if ismember(string(cfg.id),["im_three_phase","im_capacitor_run","sync_generator"])
                reference = simulate_model(cfg.id);
                sampled = interp1(reference.time_s,reference{:,2:end}, ...
                    min(max(t,reference.time_s(1)),reference.time_s(end)));
                scale = max(1,max(abs(sampled),[],1));
                assert(all(max(abs(sampled-y),[],1)./scale<1e-4), ...
                    'MATLAB and Simulink trajectories differ for %s.',cfg.id);
            end
        else
            assert(isequal(size(y),size(original)) && ...
                max(abs(y(:)-original(:)))<1e-7*(1+max(abs(original(:)))), ...
                'MDL and SLX outputs differ for %s.',cfg.id);
        end
        clear cleanup
    end
    fprintf('Passed %s (%d samples)\n',name,numel(t));
end
buck = simulate_model('buck');
assert(abs(buck.vout(1)-9.6)<1e-9 && abs(buck.vout(end)-10.8)<0.1);
end
