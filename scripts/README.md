# Generator scripts

Blender scripts in this directory run in headless mode in GitHub Actions.

## Current generator

- `create_deer.py`: creates a first procedural red deer stag prototype and exports it as GLB.

## Conventions

- Keep generated output in the repository-level `build/` directory.
- Export mobile-ready GLB assets.
- Record generator version and limitations in the manifest.
- Do not add third-party assets until their licenses are verified.
