# Generator scripts

Blender scripts run headlessly in GitHub Actions.

- animal_common.py: shared geometry, materials, remeshing and GLB export.
- deer_animation.py: red deer armature and Idle / Walk / Run clips.
- quadruped_animation.py: species configurations, armatures, vertex weights and Idle / Walk / Run / Feed clips.
- create_deer.py: animated red deer.
- create_wild_boar.py: animated Eurasian wild boar.
- create_fox.py: animated red fox.
- create_roe_deer.py: animated European roe deer.
- create_wolf.py: animated grey wolf.

Keep generated output in the repository-level build/ directory. Export GLB v2 for Three.js GLTFLoader. Record rig and clip names in manifests. Keep geometry and materials mobile-conscious.
