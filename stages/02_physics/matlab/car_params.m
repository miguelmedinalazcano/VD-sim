function p = car_params(name)
%CAR_PARAMS  Load a car preset from _config/cars/<name>.json and add derived quantities.
%   p = car_params('f1')   % or 'fs', 'gt3'
%
%   The JSON presets are the single source of truth, shared with the Python
%   port. Units SI, ISO 8855 axes.

if nargin < 1, name = 'f1'; end
here = fileparts(mfilename('fullpath'));          % stages/02_physics/matlab
root = fileparts(fileparts(fileparts(here)));      % repo root
raw  = jsondecode(fileread(fullfile(root, '_config', 'cars', [name '.json'])));

p = raw;
if isfield(p, 'x_meta')                            % jsondecode renames "_meta"
    p.name = p.x_meta.name;
    p = rmfield(p, 'x_meta');
end

% ── Derived ──────────────────────────────────────────────────────
p.g          = 9.81;                               % [m/s²]
p.a          = p.L*(1 - p.wf);                     % CoG → front axle [m]
p.b          = p.L*p.wf;                           % CoG → rear axle  [m]
p.msp        = 0.90*p.m;                           % sprung mass [kg]
p.Fzf_static = p.m*p.g*p.wf/2;                     % static Fz per front wheel [N]
p.Fzr_static = p.m*p.g*(1 - p.wf)/2;               % static Fz per rear wheel  [N]
p.hRC_avg    = p.wf*p.hRC_f + (1 - p.wf)*p.hRC_r;  % roll-axis height at CoG [m]
p.h_roll_arm = p.h_sprung - p.hRC_avg;             % roll moment arm [m]
end
