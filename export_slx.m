function paths = export_slx(destination)
%EXPORT_SLX Save a native SLX copy of each bundled diagram in a new folder.
if nargin == 0
    destination = fullfile(pwd,'slx_export');
end
if isfolder(destination) || isfile(destination)
    error('models:Destination','Choose a new export folder.');
end
mkdir(destination);
[ok, info] = fileattrib(destination);
assert(ok,'Unable to resolve export path.');
destination = info.Name;
root = fileparts(mfilename('fullpath'));
catalog = model_catalog();
paths = strings(height(catalog),1);
for k = 1:height(catalog)
    cfg = model_catalog(catalog.ID(k));
    name = ['em_' cfg.id];
    if bdIsLoaded(name)
        error('models:OpenModel','Close %s before exporting the catalog.',name);
    end
    load_system(fullfile(root,cfg.model));
    cleanup = onCleanup(@() close_system(name,0));
    paths(k) = fullfile(destination,[name '.slx']);
    save_system(name,char(paths(k)));
    clear cleanup
end
end
