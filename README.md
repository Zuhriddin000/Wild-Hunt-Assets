# WILD HUNT 3D FACTORY

A free, phone-friendly Blender-to-GLB asset pipeline for the WILD HUNT HTML/Three.js game.

## Current stage

**Stage 4 — Five rigged and animated wildlife assets**

- Red deer: armature, weighted meshes, Idle / Walk / Run.
- Eurasian wild boar: quadruped rig, articulated legs, neck, head, ears and tail; Idle / Walk / Run / Feed.
- Red fox: quadruped rig, articulated legs, head, ears and brush tail; Idle / Walk / Run / Feed.
- European roe deer: cervid rig with articulated legs, neck, head, ears and antlers; Idle / Walk / Run / Feed.
- Grey wolf: predator rig with articulated legs, neck, head, ears and tail; Idle / Walk / Run / Feed.

GitHub Actions exports the five GLBs and validates each asset's GLB 2.0 container, armature skin, skinned meshes and required named animation clips before uploading the pack.

These are first procedural rig-and-animation prototypes. The export is structurally checked; visual review of gait, foot contact, joint deformation and model scale inside a GLB viewer and the game is still required. The remaining three species (bear, rabbit and duck) are not rigged yet.

## Run a build

1. Open the Actions tab.
2. Select Build WILD HUNT 3D Assets.
3. Press Run workflow, or let it run after a change to scripts/.
4. Open the completed run.
5. In Artifacts, download wild-hunt-animal-pack-stage4-animated-wildlife.
6. Extract the ZIP; it contains five GLBs and manifests.

## Three.js integration

Load each GLB with Three.js GLTFLoader. Each gltf.animations array contains named clips. Use one AnimationMixer per animal instance and select Idle, Walk, Run or Feed from the animal AI state. Keep world-space movement and steering in the game AI; the clips animate the skeleton.

## Project structure

- scripts/animal_common.py: shared procedural geometry and GLB export.
- scripts/deer_animation.py: red deer skeleton and animation clips.
- scripts/quadruped_animation.py: shared quadruped rig and animation builder.
- scripts/create_deer.py
- scripts/create_wild_boar.py
- scripts/create_fox.py
- scripts/create_roe_deer.py
- scripts/create_wolf.py
- .github/workflows/build-assets.yml

## Next stages

1. Review the five rigs and tune animation timing, foot contact and joint deformation.
2. Add bear, rabbit and duck models with species-specific rigs and clips.
3. Integrate all eight animated models into WILD HUNT's existing AI and movement system.
4. Add species-specific behavior, sounds, tracking and mobile LODs.

## License

All procedural generator code is original project code. Check and record licenses for any third-party assets added later.
