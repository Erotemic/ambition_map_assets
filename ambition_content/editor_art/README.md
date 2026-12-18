# Editor art

This directory holds the pictures that the LDtk editor shows: each room's
look and an atlas of entity pictures. The worlds refer to them as
`../editor_art/...`.

The pictures are previews. They are not tracked. To make them, run
`scripts/regen/editor_pictures.sh` in the game repository. Run it again after
art or scenery cards change.

Only this file is tracked. It keeps the directory present in every checkout,
because `game/ambition_content/assets/editor_art` in the game repository is a
link to it.
