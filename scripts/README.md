# Generator scripts

Blender scripts run headlessly in GitHub Actions.

- animal_common.py: shared mesh, material, remeshing and GLB export helpers.
- deer_animation.py: armature, vertex weights and Idle/Walk/Run NLA animation clips for the red deer.
- create_deer.py: generates and exports the animated red deer.
- create_wild_boar.py: static procedural Eurasian wild boar.
- create_fox.py: static procedural red fox.
- create_roe_deer.py: static procedural European roe deer.
- create_wolf.py: static procedural grey wolf.

Keep generated output in build/. Use GLB v2 for Three.js GLTFLoader. Keep geometry mobile-conscious and record animation/rig status in each manifest.
