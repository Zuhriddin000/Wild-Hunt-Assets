# Generator scripts

Blender scripts in this directory run in headless mode in GitHub Actions.

## Current generators

- animal_common.py: reusable geometry, remeshing, material and GLB export helpers.
- create_deer.py: first procedural red deer stag prototype.
- create_wild_boar.py: stage 2 Eurasian wild boar with merged anatomy, tusks, ears, dorsal bristles and split hooves.
- create_fox.py: stage 2 red fox with merged anatomy, pointed ears, pale bib, dark socks and brush tail.

## Conventions

- Keep generated output in the repository-level build/ directory.
- Export GLB v2 assets for Three.js GLTFLoader.
- Keep geometry and materials mobile-conscious; avoid heavy particle fur.
- Record generator version and limitations in each manifest.
- Do not add third-party assets until their licenses are verified.
