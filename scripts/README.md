# Generator scripts

Blender scripts in this directory run in headless mode in GitHub Actions.

## Current generators

- animal_common.py: reusable geometry, remeshing, material and GLB export helpers.
- create_deer.py: procedural red deer.
- create_wild_boar.py: Eurasian wild boar with merged anatomy, tusks, ears and dorsal bristles.
- create_fox.py: red fox with merged anatomy, pointed ears, pale bib, dark socks and brush tail.
- create_roe_deer.py: European roe deer with compact body, forked antlers, long ears and pale rump patch.
- create_wolf.py: grey wolf with predator anatomy, long muzzle, upright ears, neck ruff and bushy tail.

## Conventions

- Keep generated output in the repository-level build/ directory.
- Export GLB v2 assets for Three.js GLTFLoader.
- Keep geometry and materials mobile-conscious; avoid heavy particle fur.
- Record generator version and limitations in each manifest.
- Do not add third-party assets until their licenses are verified.
