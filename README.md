# Usman Khan, portfolio

A baggage carousel with one suitcase for every place I have lived. Each one opens into a miniature world. After that come the hackathons, the jobs, and a desk whose monitor plays my projects.

Astro renders the whole page as static HTML. One script, `src/scripts/world.ts`, adds the 3D with plain three.js. Without WebGL 2, without JavaScript, or with reduced motion turned on, the same page shows still images.

## Run it

Needs Node 22.12+ and pnpm.

```sh
pnpm install
pnpm dev
pnpm typecheck
pnpm build && pnpm test
node scripts/check-links.mjs   # external links, after a build
```

## Change the words

Everything on the page lives in `src/data/site.ts`: places, hackathons, jobs, the startup, projects, the smaller projects and the toolkit. Project order there is the order on the monitor.

## Change the 3D

The models are Python, built and lit in Blender 5.2 and baked into one texture per scene, so the browser does no lighting.

```sh
blender -b -P blender/cases.py -- jazan out preview   # quick render to look at
blender -b -P blender/cases.py -- jazan out bake      # mughalsarai, tripoli, delhi, jazan, saarbruecken, empty, blank
blender -b -P blender/room.py -- out bake             # the desk
node scripts/pack-world.mjs out                       # compress into public/world
blender -b -P blender/fixes.py -- leadlane out        # work objects: cyvalent, personalclientcare, leadlane, monkeymind
node scripts/pack-work.mjs out                        # clips and stills into public/work, needs ffmpeg
```

Nodes named `pop_*` grow out of the case when it opens. Nodes named `anim_*` are moved by `wander()` in `world.ts`. The desk has a second texture holding only the monitor's light, which the site tints with the average colour of whatever is playing.

## Footage

`public/media` holds silent 720p cuts of the real product films from the Moneo, CT3 Code, Alongra, Baremetal Inference and Fieldnote repositories. The LeanInference screen is drawn live from its published results.
