# Generator scripts

Blender scripts run headlessly in GitHub Actions.

- animal_common.py: shared procedural geometry, materials and GLB export.
- deer_animation.py: red deer skeleton and Idle / Walk / Run clips.
- quadruped_animation.py: shared rigs and animation builder for roe deer, boar, fox, wolf, bear and hare.
- create_deer.py
- create_roe_deer.py
- create_wild_boar.py
- create_fox.py
- create_wolf.py
- create_bear.py
- create_hare.py
- create_duck.py: independent bird skeleton with wing flap and waddle clips.

The automated asset check reads the actual GLB binary animation accessors and verifies that motion channels change values; it does not rely solely on clip names. Keep generated output in the repository-level build/ directory. Export GLB v2 for Three.js GLTFLoader and keep geometry/mobile draw-call count under review.
