# Sections

Open the root Sections.html directly in a desktop browser with WebGL 2 and hardware acceleration. All shaders, object data and thumbnails are in that file. Only the links under Evidence use the network. Chrome on an M4 Mac was tested. The original assets are editable programs in 0.glsl through 9.glsl. No API keys, photograph inputs, server, CDN or model weights are required.

For the newer 80-second film with the ElevenLabs score, see [the film guide](../docs/pipeline.md#render-the-cinema-film). The native film.py and assemble.py commands below rebuild the earlier 140-second tutorial.

## Explore

- Main cut, Detail and Macro set both the cutting plane and the camera. Macro selects Studio where supported. Click a visible surface to highlight its material and read its function. Click again or press Escape to clear.
- Drag to orbit independently of the plane. Scroll to zoom. Shift-drag or right-drag to pan. Alt-drag to roll. Pinch to zoom on a touch screen.
- Offset, Yaw and Tilt position the plane. Type exact values into the boxes. Zero offset passes through the model origin. Flip keeps the opposite half. Face cut looks along the plane normal. X, Y and Z reset to central cuts with those normals.
- Slice map shows only the material at the plane with a metric scale. Each colour matches a dot in the key. Dark background means empty space. Drag to pan. Live and Studio show perspective views of all the geometry behind the plane.
- Studio uses 96 samples and switches to Live during movement. You can rotate the lights, change exposure, add lens blur and pick a focal depth. Wait for 96/96 before saving a PNG. Large geode views can take a while. Without floating-point render targets the viewer falls back to Live.
- The bearing and driver have a switch to keep the balls or coil whole. Their Macro presets enable this. The screen badge identifies this illustrative cut. Slice map always samples the literal plane.
- Reveal plays from the exterior to the Main cut. Space pauses or restarts. Arrow keys change the object. R restores the main view. Add #7/macro or #8/detail to the file URL to open a preset directly.

## Evidence and limits

These are original procedural reconstructions. No specimen was personally measured, scanned or disassembled. Each object's Evidence tab and records.json identify the references, published facts, chosen dimensions and omissions. The linked documents and catalogues remain with their owners. No third-party drawings, fonts, scans or photographs are redistributed. The root LICENSE covers the original procedural work. The ElevenLabs recording is excluded.

The unit is one millimetre. Each model returns a distance estimate and a material ID at an arbitrary point. Negative distance is solid. Empty regions have no cut fill. Interior layers such as the yarn, glass seal and heartwood use pointwise material partitions within a common solid. Texture, fibre relief, growth bands, vesicle borders and coil striations describe material appearance. They do not each define an independent solid. Shapes and patterns are fixed in 3D as the plane moves.

The positive side of the plane is removed. A clipped solid uses the larger of the object and plane distances. A selectively retained component is unioned back afterwards. Analytic profiles, repetition, deformation and deterministic 3D noise allow arbitrary sections. There are no depth maps or image-to-image transitions.

Live uses approximate ambient occlusion, soft shadows and one reflected scene hit. Studio samples an aperture, area lighting, microtexture, local colour bleed, up to two further reflected hits, and approximate finite-radius tissue scattering. Quartz uses a simplified refractive index of 1.54, absorption and limited internal reflection. Studio uses a hybrid renderer with uncalibrated optical properties. Cut-metal scuffs and edge darkening are finish cues. Background shadows are stylistic. Finite step budgets and pixel footprints can miss extremely thin or grazing details. The section map bypasses ray marching. No mechanical, electrical, thermal or flow performance is implied.

## Rebuild or add a subject

Only Python 3 is needed to rebuild the offline page. Run these commands in a copy of src.

```sh
python3 build.py
python3 starter.py
```

The second command appends a two-material sleeve as object 11, copies a placeholder icon and rebuilds. Open Sections.html#11, or click the last thumbnail. Change both occurrences of 16. in 10.glsl to 17. to thicken the liner while preserving the shared boundary. Run build.py again and reload.

1. Implement model(p) with part(distance, id). The viewer uses the smallest distance. Use consecutive IDs starting at 1. ID 0 means air. Keep up to ten material labels for the supplied checks. A conservative distance estimate is important when deforming or repeating a shape. Partition nested materials or subtract the inner component explicitly. Submit joined or intergrown parts as a single union.
2. Implement surface(p, id, cut). finish takes linear colour, metallic fraction and roughness. h is relief in mm. Keep microtexture in object coordinates. Use separate geometry for important boundaries and gaps.
3. In presets.json set [scale, camera yaw, elevation, roll, zoom, cut yaw, tilt, offset, reveal start]. Angles are degrees. Choose scale so every point fits within 1.25 times scale on each axis and 1.45 times scale in radius. A larger start offset should contain the object.
4. In records.json add the key in ID order, provenance, limitations and a detail pose. The detail array omits scale and reveal start and appends pan X and Y. macro.json extends that detail format with focal depth, aperture, light rotation, exposure and an optional retained ID. Pan, focus depth and aperture use scale units. Use 0 for the retained ID unless you also adapt the switch labels in view.js.
5. Replace the numbered icon, edit chapters.json and rebuild. Add expected dimensional sequences to check.py. To make a movie for additional subjects, extend the moves, chapter count and score in the film scripts.

## Native tools

Use these commands in src on a Mac with Python 3.12, OpenGL 3.3, Chrome and ffmpeg installed.

```sh
python3.12 -m venv ../venv
source ../venv/bin/activate
pip install -r requirements.txt
python build.py
python check.py
python browser.py
python volume.py 7 384 geode.nrrd
python render.py 1024
python photo.py 2400 112
python film.py make
python assemble.py
```

The volume command takes a one-based object number, grid width and filename. It writes gzip NRRD with mm spacing and material labels. Use nearest-neighbour display. The grid step is 2.5 times scale divided by width. Thin features can disappear. The procedural field is the master asset. The other render scripts optionally accept zero-based object indices after their normal arguments. Film typesetting uses macOS system fonts. Scripts create frames and outputs alongside src. Assembly expects all ten plates and clips.

## Checks

checks.json records a 131³ occupancy grid per model, axial transitions and circular tests. 22,480,910 points were sampled. All listed materials appeared. No grid boundary was occupied. No two independently submitted parts had distance estimates below −0.001 mm at the same sample. This test excludes internal unions, intergrown prisms and partitions. A finite grid cannot certify watertightness or interference-free manufacture.

Finer 8192-point profiles test the bearing dimensions, baseball circumference, cable envelope, firing gap, foil walls, coil clearances and selected anatomical sequences. Circular samples across parallel slices check nine balls, 6/10/16 helical strands, eleven fruit compartments, 96 pleat crossings, perforations, inlet ports and speaker mounting holes. A 96³ geode export was decoded and its IDs checked. Catalogue comparisons apply only to documented dimensions. Other checks verify the reconstruction's design intent.

browser.json records 40 Chrome WebGL renders and material readbacks. Additional UI checks exercise picking, numeric offset, plane flip, PNG download, Reveal, deep links and the sleeve extension. Full-resolution crops and time samples were reviewed. Both the local film and the compressed web copy decoded to 4,200 frames. Frame differences were checked over all ten moving sections. The closing Studio image of each chapter is a deliberate three-second hold.
