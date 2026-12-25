# WILD HUNT 3D FACTORY

A free, phone-friendly asset-generation pipeline for the WILD HUNT HTML/Three.js game.

## Current stage

**Stage 1 — Blender CI pipeline + procedural red deer prototype**

- Generates a first red deer stag mesh with Blender Python.
- Exports the scene as a GLB file for Three.js.
- Checks the GLB header and file size.
- Uploads the build as a GitHub Actions artifact.

The current deer is a procedural prototype to validate the pipeline. It is not yet a production-ready AAA animal and does not include a rig or animations.

## Run a build

1. Open the **Actions** tab.
2. Select **Build WILD HUNT 3D Assets**.
3. Press **Run workflow** and confirm.
4. Open the completed run.
5. In **Artifacts**, download **wild-hunt-red-deer**.
6. Extract the ZIP; it contains:
   - `wild-hunt-red-deer.glb`
   - `manifest.json`

The workflow also runs when files in `scripts/` or the workflow itself are pushed to the default branch.

## Use in Three.js

Load the resulting GLB with Three.js `GLTFLoader`. Keep the model scale in metres; the deer faces the positive X direction and stands on the ground plane at Z = 0.

## Project structure

```
.github/
  workflows/
    build-assets.yml
scripts/
  create_deer.py
build/                 # generated locally in CI; not committed
```

## Planned stages

1. Improve the deer anatomy and surface quality; add a proper skeleton and animations.
2. Create reusable animal-generation tools and additional species.
3. Add optimized LODs and mobile-friendly textures.
4. Integrate the exported GLB assets into WILD HUNT.

## License and assets

The procedural generator in this repository is original project code. Any third-party model, texture, or animation added later must have its license checked and recorded before use.
