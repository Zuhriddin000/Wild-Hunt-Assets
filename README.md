# WILD HUNT 3D FACTORY

A free, phone-friendly asset-generation pipeline for the WILD HUNT HTML/Three.js game.

## Current stage

**Stage 4 — First rigged and animated animal**

- Red deer: procedural geometry with an armature, weighted mesh parts and three animation clips: idle, walk and run.
- Eurasian wild boar: procedural static model with fused anatomy, tusks, ears, dorsal bristles and cloven hooves.
- Red fox: static model with pointed ears, pale bib, dark legs and brush tail.
- European roe deer: static model with compact cervid proportions, forked antlers and pale rump patch.
- Grey wolf: static model with predator anatomy, long muzzle, upright ears, neck ruff and bushy tail.

GitHub Actions generates GLB files and verifies the deer contains a skin/armature plus at least three animation clips before uploading the five-animal pack.

The deer animations are a first procedural prototype. Their gait and foot contact still need visual review inside a GLB viewer and in the game. The other four species are not rigged yet.

## Run a build

1. Open the Actions tab.
2. Select Build WILD HUNT 3D Assets.
3. Press Run workflow, or let the workflow run after a change to scripts/.
4. Open the completed run.
5. In Artifacts, download wild-hunt-animal-pack-stage4-animated-deer.
6. Extract the ZIP; it contains five GLB files and manifests.

## Three.js integration

Load the deer GLB with Three.js GLTFLoader. Read its animations array and drive the selected clip with AnimationMixer and AnimationAction. Root movement remains controlled by the game AI; animation clips animate the deer skeleton.

## Project structure

- scripts/animal_common.py
- scripts/deer_animation.py
- scripts/create_deer.py
- scripts/create_wild_boar.py
- scripts/create_fox.py
- scripts/create_roe_deer.py
- scripts/create_wolf.py
- .github/workflows/build-assets.yml

## Next stages

1. Validate deer idle/walk/run visually and tune the leg cycles and foot contact.
2. Rig and animate roe deer, fox, boar and wolf.
3. Create the bear, rabbit and duck.
4. Add animal state machines, terrain-aware navigation, sounds, tracks and mobile LODs.
5. Integrate the system into the WILD HUNT game.

## License

All procedural generator code is original project code. Check and record licenses for any third-party assets added later.
