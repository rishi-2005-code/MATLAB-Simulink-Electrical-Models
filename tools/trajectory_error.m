function result = trajectory_error(reference, candidate)
%TRAJECTORY_ERROR Compare aligned numeric trajectory columns.
% Inputs must share identical timestamps; align them before calling.
% Returns per-column RMS and maximum absolute error in input units.
if ~isnumeric(reference) || ~isnumeric(candidate) || ...
        ~isreal(reference) || ~isreal(candidate) || ...
        isempty(reference) || ~isequal(size(reference),size(candidate)) || ...
        ~ismatrix(reference) || any(~isfinite(reference(:))) || ...
        any(~isfinite(candidate(:)))
    error('trajectory_error:InvalidInput','Finite, real, equally sized matrices required.');
end
delta = double(candidate)-double(reference);
result.rms = sqrt(mean(delta.^2,1));
result.max_abs = max(abs(delta),[],1);
end
