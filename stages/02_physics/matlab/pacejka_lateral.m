function Fy = pacejka_lateral(alpha, Fz, p)
%PACEJKA_LATERAL  Pure-lateral Magic Formula tyre force.
%   Fy = pacejka_lateral(alpha, Fz, p)
%
%   alpha : slip angle [rad]      (SAE sign convention)
%   Fz    : vertical load [N]     (>= 0)
%   p     : parameter struct with fields B, C, D, E
%   Fy    : lateral force [N]     (NEGATIVE for alpha > 0, SAE)
%
%   Magic Formula:  Fy = -D·Fz · sin( C·atan( B·α − E·(B·α − atan(B·α)) ) )
%   Peak μ = D. Cornering stiffness Cα = B·C·D·Fz at α→0.

Ba = p.B .* alpha;
Fy = -p.D .* Fz .* sin( p.C .* atan( Ba - p.E .* (Ba - atan(Ba)) ) );
end
