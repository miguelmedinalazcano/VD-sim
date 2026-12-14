# Model equations (as implemented)

Source of truth for `vehicle_7dof.m`, `vd7dof.py` and the C++ port. ISO 8855, SI.

## Aerodynamics
q = ½·ρ·vx² · F_drag = q·CdA · DF = q·ClA · DF_f = aerobal·DF · DF_r = (1−aerobal)·DF

## Longitudinal (lumped at the CoG)
F_cap = min(Pmax / vx, μ_long·(2·Fzr_static + DF_r))
F_drive = throttle·F_cap · F_brake = brake·μ_long·(m·g + DF)
ax_est = (F_drive − F_brake − F_drag)/m  (used for load transfer only)
ay_est = vx·r  (steady centripetal, used for load transfer only)

## Vertical loads (five contributions)
ΔFz_long = m·ax·h_cg / L (to the rear when ax > 0)
ΔFz_lat,f = m·wf·ay·hRC_f/tf + Kphi_f·phi/tf · ΔFz_lat,r = m·(1−wf)·ay·hRC_r/tr + Kphi_r·phi/tr
ΔFz_heave = −Kheave·z/4 · ΔFz_pitch,f = −Ktheta·theta/(2L) · ΔFz_pitch,r = +Ktheta·theta/(2L)
Fz_FL,FR = Fzf_static − ΔFz_long/2 + DF_f/2 + ΔFz_heave + ΔFz_pitch,f ∓ ΔFz_lat,f  (rear analogous, + ΔFz_long/2)
Each clamped at ≥ 0.

## Tyres (pure lateral Magic Formula)
α_f = atan((vy + a·r)/vx) − δ · α_r = atan((vy − b·r)/vx)
Fy = −D·Fz·sin(C·atan(Bα − E(Bα − atan Bα)))  per wheel, summed per axle.

## Rigid body
m(vx_dot − vy·r) = F_drive − F_brake − F_drag − Fyf·sin δ
m(vy_dot + vx·r) = Fyf·cos δ + Fyr
Iz·r_dot = a·Fyf·cos δ − b·Fyr
Ix·phi_ddot = msp·ay·h_roll_arm − (Kphi_f + Kphi_r)·phi − Cphi·phi_dot
Iy·theta_ddot = msp·ax_est·h_cg − Ktheta·theta − Ctheta·theta_dot
msp·z_ddot = −DF − Kheave·z − Cheave·z_dot

## Global pose
X_dot = vx·cos ψ − vy·sin ψ · Y_dot = vx·sin ψ + vy·cos ψ · ψ_dot = r

## Known limitations (roadmap)
No longitudinal tyre slip or friction ellipse (M2). Longitudinal force lumped at the CoG,
no left/right torque split. Load transfer uses ax_est and vx·r to avoid an algebraic loop.

References: Milliken & Milliken, *Race Car Vehicle Dynamics*; Pacejka, *Tire and Vehicle Dynamics*.
