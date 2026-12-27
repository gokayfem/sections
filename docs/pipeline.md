# From a reference section to a scored film

![Cut through a filter and its supporting tube](filter.jpg)

## Decide what is knowable

A drawing can establish a component arrangement without establishing all its dimensions. For the open 6205 bearing, [NSK](https://www.nsk.com/eu-en/engineering/products/bearings/ball-bearings/deep-groove-ball-bearings/single-row-deep-groove-ball-bearings/6205-apn.html) specifies the 25 mm bore, 52 mm outside diameter, 15 mm width and nine 7.938 mm balls. The groove clearance and cage profile are model choices. For the geode, the [UNB specimen record](https://unbgeology.lib.unb.ca/specimens/unb-2017-0128) establishes the order of mineral zones and the hollow. Individual crystal positions are synthetic.

[Objects and references](objects.md) gives this distinction for each model. Machine-readable records in [records.json](../src/records.json) drive the Evidence tab. No third-party scan, factory CAD, texture atlas or extracted product image is embedded.

## Define material volumes

Each shader implements two functions. `model(p)` submits signed distance estimates and integer part IDs using `part(d, id)`. `surface(p, id, cut)` describes optical appearance. Both use the same coordinates in millimetres. The viewer normalises coordinates by a per-object length only for camera and ray calculations.

A negative distance indicates a point inside a solid. The minimum across components forms their union. Shared envelopes can also partition material IDs internally, as in a yarn layer or a ceramic insulator with a conductive core. The second-smallest submitted distance is available to flag overlaps. That test cannot see overlaps inside a precombined component.

For plane normal **n** of unit length and signed offset **b**, the retained half is **n · p ≤ b**. The clipped distance is the maximum of the original distance and **n · p − b**. The original material ID colours a newly exposed face. Chambers stay open. The camera can move without changing the section. The bearing and speaker optionally union one uncut part back in. The film labels these exceptions. Slice map always samples the original field directly on the plane.

**Example.** The filter folds a radial profile into 48 pleats. On a transverse cut there are two paper crossings per pleat at the test radius. Its perforated support and springs are separate solids. The wide shot moves an oblique plane through the can. The close-up changes the section angle to show the bypass spring inside the tube.

![Filter exterior, transverse cut and the material map at the same depth](sections.jpg)

The central tube is continuous at Y = +7 mm. The holes visible in the middle view lie farther down the tube. [Rebuild this figure](../src/field_figure.py) with the same shaders used by the viewer.

## Render the viewer

`build.py` embeds object shaders, shared helpers, thumbnails, camera poses and anatomy records into one HTML page. WebGL 2 compiles the selected model with the requested lighting program. A seeded integer hash produces the same repeatable noise volume in JavaScript and Python. No image synthesis is used for the film frames.

- **Live** marches camera rays through the distance field, estimates normals and soft shadows and traces a reflected hit on glossy parts. A click reads an ID using the same camera.
- **Studio** accumulates aperture, shadow and reflection samples in a floating-point buffer. Local colour bleed, short-range light scattering and quartz refraction are approximations. Offline macro plates use 112 samples per pixel.
- **Slice map** takes one point sample per pixel on an orthographic plane, bypassing the ray marcher. The scale bar is in millimetres.
- **NRRD export** samples a regular grid and writes uint8 IDs with the grid origin and mm spacing. Use nearest-neighbour display. Wall thicknesses below the grid spacing can vanish.

## Music and rights

The instrumental **Inner Works** was generated through fal using [ElevenLabs Music v2.5](https://fal.ai/models/elevenlabs/music/v2.5). The exact [request](../src/score-request.json) sets `force_instrumental`, `music_length_ms = 80000` and `output_format = pcm_48000`. The prompt calls for a four-note motif, felt piano, mallet pulses, bass and a harmonic lift. The recording is a single stereo mix.

Fal returned an 80-second stereo WAV at 48,000 Hz with 16-bit PCM samples. Its integrated level measured −15.2 LUFS with a −1.0 dB true peak. No gain change, resampling, extra compression or time stretch was applied to the master audio. The standalone FLAC and the ALAC stream in the MOV preserve the PCM samples.

Use the FLAC from the release for this edit. Another generation is a new paid request and can produce a different track or tempo. The code license does not grant reuse rights to the ElevenLabs recording. Its use is subject to the applicable provider and account terms. No account identifiers, private job handles or upload credentials are required to render.

## Cut to the score

[Pulse analysis](../tests/pulse.py) tracks rises in spectral energy and checks recurring peaks at 0.625, 1.25 and 2.5 seconds. At 96 BPM and 24 fps, one beat lasts **15 frames**. Four beats last **60 frames**. The [sequence](../src/cinema/sequence.py) describes 128 beats in 22 shots with frame-exact cuts. The score plays continuously.

| Start | Subject | Close-up starts |
| ---: | --- | ---: |
| 0 s | Opening bearing | — |
| 5 s | Ball bearing | 10 s |
| 12.5 s | Baseball | 16.875 s |
| 20 s | Power conductor | 23.75 s |
| 26.25 s | Pine billet | 30 s |
| 32.5 s | Sandwich panel | 35.625 s |
| 37.5 s | Oil filter | 41.875 s |
| 45 s | Spark plug | 48.125 s |
| 50 s | Ruby grapefruit | 55 s |
| 57.5 s | Loudspeaker | 61.875 s |
| 65 s | Amethyst geode | 70 s |
| 75 s | Closing credit | — |

Within each shot the plane, camera, lighting and focus move independently. Interpolation controls those parameters. Every subframe evaluates geometry and materials in 3D. Macro shots use their own camera and sometimes a different plane. The opening and closing titles are typeset in Pillow.

## Render the cinema film

This renderer is separate from the viewer's Studio integrator. It trades stochastic lighting for stable highlights as the camera moves. The delivered film is SDR with a 3840 × 1608 active image, about 2.39:1. There are no baked-in letterbox bars.

1. [movie.py](../src/movie.py) builds an OpenGL 3.3 program for each subject. Its [cinema shader](../src/cinema/shade.glsl) uses the original field and material, metric bump gradients, a rotating set of area lights, soft occlusion, short reflection paths and a simplified absorption and refraction model for quartz.
2. Four staggered pixel positions and shutter times are evaluated per output frame. Positions are stratified in both axes. The shutter window spans 48% of a frame. The accumulated linear colour and camera-space depth go into a half-float framebuffer.
3. [The grade](../src/cinema/grade.glsl) uses a 16-tap disc over a filtered image pyramid to approximate defocus. It applies subtle highlight bloom, optical falloff and a filmic shoulder. Titles are composited afterwards to stay sharp. Depth blur can bleed across silhouettes. Thin walls and repeated windings can alias when viewed at reduced size.
4. [The packing shader](../src/cinema/pack.glsl) converts RGB to video-range BT.709 YUV with half-resolution chroma and dithering. P010 words stream directly to FFmpeg. VideoToolbox encodes HEVC Main 10 at a target of 38 Mbps. FFmpeg muxes the score as ALAC. The 10-bit container does not imply HDR.
5. [deliver.py](../src/deliver.py) makes a 1920 × 804 H.264 MP4 using a Lanczos reduction, CRF 16 with a rate cap, stereo AAC targeted at 320 kbps and fast-start metadata.

![Amethyst tips seen through the cinema lens](quartz.jpg)

The released master uses macOS system fonts and the Apple VideoToolbox HEVC encoder. Install Python 3.12, FFmpeg with VideoToolbox and libx264, and Chrome for the browser test. Run from the repository root with the released Inner-Works.flac in the current directory.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r src/requirements.txt
python tests/pulse.py Inner-Works.flac
python src/movie.py frames/preview --width 960 --still
python src/movie.py test.mp4 --width 1280 --only 11 12
python src/movie.py Sections-Cinema.mov --width 3840 --samples 4 --music Inner-Works.flac
python src/deliver.py Sections-Cinema.mov Sections-Cinema.mp4
python tests/film_check.py Sections-Cinema.mov Sections-Cinema.mp4 Inner-Works.flac
```

The `--only` option uses zero-based shot indices and produces a silent test. Start with a small preview. The final command decodes both files and reports checksums. Image and encoder bytes may vary with GPU, software version and fonts.

## Open a film frame in 3D

[The player builder](../src/player.py) evaluates the same pose function at each shutter centre and embeds a table in [Film.html](../Film.html). The player uses the presentation timestamp of each decoded video frame when the browser supports it. The fallback uses playback time. A link passes a bounded set of numeric values to the viewer in a URL fragment. No server or cross-window messaging is involved.

The Chrome player test seeks to all 22 shots and checks 1,800 pose addresses. The viewer restores the plane normal, millimetre offset, retained part, camera angles and zoom. It recentres the opening and wide shots to remove the space reserved for type. Macro shots retain their pan. The film and WebGL viewer use different lighting and defocus algorithms. The transfer matches the section and angle, with framing dependent on window size. Credits have no associated cut.

```sh
python src/player.py
python tests/player_check.py Film.html
```

## Verification

Run the following from the repository root. Only the first two commands are needed to build and check the HTML. After editing the source, copy the rebuilt src/Sections.html to the root before running the smoke check.

```sh
python3 src/build.py
python3 tests/smoke.py
python src/check.py
python src/browser.py
```

- [Volume probes](../src/checks.json). Ten 131³ grids contain 22,480,910 points. Every listed ID appeared, the outer grid boundary was empty, and no independently submitted pair had both distance estimates below −0.001 mm at a sample. Circular and axial sequences at 8,192 points per profile check finer details. These finite samples cannot prove contact tolerances or validate a precombined union.
- [Browser report](../src/browser.json). The actual embedded shaders are compiled in Chrome. The test counts rendered pixels and visible IDs across 40 combinations, then exercises picking, exact offsets, flip, reveal, PNG export, deep links and a newly added model.
- [Film report](film-check.json). The decoder checks format, sample rate, frame count, per-shot contrast and frame differences. Measurements use reduced-size luminance frames after full decoding. The audio test compares the lossless master stream to the score byte for byte after decoding to 16-bit PCM. Loudness and true peak are measured separately for both versions. These checks do not guarantee every frame is free of visual defects.
- [Source guide](../src/README.md). Includes the volume exporter, starter and the earlier walkthrough renderer. The earlier walkthrough uses a separate procedural score.

## Extend the work

In a working copy run `python src/starter.py`, then open the generated `src/Sections.html#11`. The new shader is a hollow sleeve. Move the shared radius of its two walls together to preserve their boundary. Add an independent dimension or transition test to `check.py`. The cinema edit is authored for ten subjects. To film an additional one, also add a cue, caption, camera moves and matching audio duration, then update timing assertions.
