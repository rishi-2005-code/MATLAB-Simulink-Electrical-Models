function result = model_catalog(id)
%MODEL_CATALOG List the experiments or return one model's settings and units.
root = fileparts(mfilename('fullpath'));
entries = jsondecode(fileread(fullfile(root,'catalog.json')));
if nargin == 0
    result = table(string({entries.id})', string({entries.title})', ...
        string({entries.family})', 'VariableNames', {'ID','Title','Family'});
    return
end
idx = find(strcmp({entries.id},id), 1);
if isempty(idx)
    error('models:UnknownModel','Unknown model "%s". Run model_catalog to list IDs.',id);
end
result = entries(idx);
end
