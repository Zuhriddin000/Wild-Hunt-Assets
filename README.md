# WILD HUNT 3D FACTORY

A free, phone-friendly Blender-to-GLB asset pipeline for the WILD HUNT HTML/Three.js game.

## Current stage

**Stage 5 — All eight wildlife species have rigged animation prototypes**

- Red deer: 20-bone armature; Idle / Walk / Run.
- European roe deer: 20-bone cervid rig; Idle / Walk / Run / Feed.
- Eurasian wild boar: 20-bone quadruped rig; Idle / Walk / Run / Feed.
- Red fox: 20-bone quadruped rig with brush tail; Idle / Walk / Run / Feed.
- Grey wolf: 20-bone quadruped rig; Idle / Walk / Run / Feed.
- Brown bear: 20-bone heavy quadruped rig; Idle / Walk / Run / Feed.
- European hare: 20-bone bounding-gait rig; Idle / Walk / Run / Feed.
- Mallard duck: bird-specific skeleton with articulated wings, neck, head, tail and webbed feet; Idle / Walk / Run / Feed.

GitHub Actions exports all eight GLBs and validates each GLB 2.0 container, skin/armature, skinned mesh nodes, required named clips and actual changing bone-rotation data inside every clip. Walk/run clips must contain multiple moving rotation channels, so empty animation labels cannot pass validation.

These are procedural rig-and-animation prototypes. Structural animation checks pass, but gait quality, foot contact, deformation, model proportions and mobile performance still need visual review inside the supplied Three.js game and on a phone.

## Build

1. Open the Actions tab.
2. Select Build WILD HUNT 3D Assets.
3. Press Run workflow, or let it run after a change to scripts/.
4. Open the completed run.
5. Download the artifact named wild-hunt-animal-pack-stage5-all-eight-animated.

The ZIP contains eight GLBs and manifests.

## Three.js integration

Load each GLB with Three.js GLTFLoader. Each gltf.animations array contains named clips. Use one AnimationMixer per animal instance and select Idle, Walk, Run or Feed from its AI state. Keep world-space movement and steering in the game AI; clips animate the skeleton.

The project also contains a phone-friendly HTML animation test bench and a Stage 5 game integration file generated from the same GLB pack.

## Project structure

- scripts/animal_common.py: shared geometry, materials, remeshing and GLB export.
- scripts/deer_animation.py: red deer skeleton and clips.
- scripts/quadruped_animation.py: shared quadruped rigs for roe, boar, fox, wolf, bear and hare.
- scripts/create_deer.py
- scripts/create_roe_deer.py
- scripts/create_wild_boar.py
- scripts/create_fox.py
- scripts/create_wolf.py
- scripts/create_bear.py
- scripts/create_hare.py
- scripts/create_duck.py
- .github/workflows/build-assets.yml

## Next stages

1. Visually review all eight animation rigs and tune gait timing, foot contact, joint deformation and duck wing motion.
2. Integrate the three remaining species into the Stage 5 game build.
3. Add species-specific AI behavior, calls, tracks, water interaction and mobile LODs.
4. Profile draw calls and memory on target Android hardware.

## License

All procedural generator code is original project code. Check and record licenses for any third-party assets added later.
