# Which optical cues survive the camera move?

- Waves and banks [C-OPTICS-001]. A coarse mesh cannot reliably carry short
  wavelengths. Preserve the silhouette in geometry and move fine detail into
  shading. Damping amplitudes near a fixed bank avoids gaps but suppresses
  surf. Use a separate disturbance treatment where waves break.
- Reflection [C-OPTICS-002]. A smooth dielectric interface reflects more near
  grazing. A deliberately quiet reflection may be appropriate over a target.
  Check whether the renderer already applies Fresnel before adding a custom pass.
- Transmission [C-OPTICS-003] [C-OPTICS-004]. Refraction masks limit visible
  foreground leaks. They cannot restore hidden information. A thickness map
  models a different effect, the variation in optical path through the volume.
  Compare a thin wall and a thick base before changing the whole asset tint.
- Interaction [C-OPTICS-005]. Drive the visible waterline and the motion of
  floating objects from compatible samples. Check whether foam clings to
  geometry when the viewpoint changes.

## Open tests

In a fixed inlet route, compare a constant blue fill, an angle-sensitive
reflection and a version with synchronized buoy motion. Count visible
waterline separations, target acquisition errors and frame cost at both
ends of the route. Ask about material identity and appeal separately.
No browser timing or player preference is established.
