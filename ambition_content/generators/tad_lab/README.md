# Dr. Tad Small's laboratory

Rooms of the Pirate-Ninja dimension (`pirates_and_ninjas.ldtk`), past the
Bamboo Pass. The art is the sprite tools' `targets/props/tad_lab_props.py`, and
the robot is `targets/characters/tad_large.py`.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/tad_lab/make_specs.py --apply

- `tad_crag`: the crag at the end of the Bamboo Pass. The front of the
  laboratory is his face. A person can climb it: the moustache, the strap of the
  goggles, the top of the dome. Meet Zorlack below the rocks. The vent on
  the dome goes to the loft.
- `tad_laboratory`: the laboratory. The low road is his floor; the high road goes
  over the coils to the hangar's gantry. Keep the short bridge and its
  switch above the range of the watch. Leave the shelves accessible
  from the floor so Scout can get back up after a fall.
- `tad_hangar`: Tad Large stands in its cradle, switched off. Tad is on the gantry
  at the height of its head, with the remote control. The scrap chute goes back
  out to the crag, so the three rooms are a loop.

The two edge exits between the laboratory and the hangar are level in the world.
Keep the floor clear for the fight. The resident and the boss use the same
box in the cradle. Only the resident has the dormant pose. The launch
scene activates the boss. Keep the two exits and the chute in the door
lock table. All three must stay shut during the fight. At takeoff,
the remote becomes a breakable prop on the east gantry. Leave room to
strike it from the left. Keep a route up the steps for a body with only the
basic jump.
