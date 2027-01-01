# IFFS - Android Football Game

IFFS is an original Android football game project.

## Player prototype
Run `assets/player/generate_player.py` in Blender 3.6+ to create a stylized footballer with an armature and three animation actions:
- `IFFS_Idle`
- `IFFS_Run`
- `IFFS_Kick`

The generator creates a blockout rig using bone-parented body parts. It is suitable for early gameplay prototyping, not yet a smooth deforming production character.

## Export
After generating the scene, save it as a Blender file and export the player and armature as glTF 2.0. Enable animation export.
