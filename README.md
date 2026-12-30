# Sections

Cut through ten objects from any direction. Pick a part to learn its function, or switch to a flat material map to see the limits of a cavity. The same three-dimensional models drive the offline viewer and the film.

[**Watch Sections on fal**](https://v3b.fal.media/files/b/0ab82324/Dphn3vqd8wrLVrWUTBCnW_Sections-Cinema.mp4) · [**Get the offline viewer**](https://github.com/gokayfem/sections/releases/download/v1.0.0/Sections.html) · [**Film, score & gallery downloads**](https://github.com/gokayfem/sections/releases/tag/v1.0.0)

[![Sections film title over an open bearing](docs/title.jpg)](https://github.com/gokayfem/sections/releases/tag/v1.0.0)

## Pause the film and explore the cut

[Download the offline film player](https://github.com/gokayfem/sections/releases/download/v1.0.0/Film-Player.zip) and open Film.html. Pause at any object and choose **Explore this cut**. The viewer opens at that frame’s cutting plane and camera angle. Wide shots are re-centred. The player needs Sections-Cinema.mp4 and Sections.html next to it. The ZIP contains all three files.

## Try a cut

Download the single HTML file or clone this repo and open [Sections.html](Sections.html) from disk in a browser with WebGL 2. No server, package install, keys or account are needed.

1. Choose the oil filter and press **Detail**. A transverse cut exposes the paper folds and the perforated tube.
2. Drag **Offset** or enter a distance in millimetres. Drag the object to orbit independently of the plane. Scroll to zoom. Shift-drag to pan.
3. Click the paper. **Anatomy** identifies it. **Slice map** shows exactly which part occupies the plane. **Evidence** lists the reference, reconstruction and omissions.
4. Choose **Macro** for progressive lighting. After movement stops, Studio accumulates 96 samples. Set lens focus, then save a PNG.

![Ten cutaways in Studio](docs/atlas.jpg)

## How the project works

- [Read the full pipeline](docs/pipeline.md) from engineering and natural-history references through volume modelling, lighting, score, editing, encoding and checks.
- [Inspect the ten model records](docs/objects.md) and their primary sources. No specimen was measured or scanned.
- [Rebuild, export an NRRD or add an object](src/README.md). The starter adds a two-material sleeve in a working copy.
- [Reproduce the film](docs/pipeline.md#render-the-cinema-film) with the released score. The [music request](src/score-request.json) is included for reference. Rebuilding does not call fal.

The original geometry lives in `src/0.glsl` through `src/9.glsl`. A material ID and signed distance estimate describe what occupies each point in millimetres. A half-space cut exposes the inside of those solids. Shaders, icons and evidence records are embedded in the viewer.

**Sections** is the 80-second film with new camera moves and music from ElevenLabs Music v2.5 on fal. **Walkthrough** is a separate 140-second tutorial with an original synthesised score.

## Quick check

```sh
python3 tests/smoke.py
```

This needs only Python 3. It rebuilds in a temporary directory, checks the bundled viewer, adds the starter and validates all 1,920 film poses. GPU, browser and delivery checks are described in the [pipeline](docs/pipeline.md#verification).

## Scope and reuse

The objects are documented reconstructions. Surface finish, microscopic structure and some internal dimensions are artistic or engineering estimates. The point samples cannot certify a part for manufacture. Source and original procedural work use [MIT-0](LICENSE). External references and the ElevenLabs recording are outside that grant. See [music and rights](docs/pipeline.md#music-and-rights).

## Citation

If you use this repository in your work, please cite it using the BibTeX below or the [citation metadata](CITATION.cff). Please also cite any third-party work you use.

Repository maintained by [Gökay Aydoğan](https://www.researchgate.net/profile/Goekay-Aydogan-2) at [fal.ai](https://fal.ai) ([ORCID](https://orcid.org/0000-0002-2343-9433) · [gokay@fal.ai](mailto:gokay@fal.ai)).

<details>
<summary>📚 <i>BibTeX</i></summary>

```bibtex
@misc{aydogan2026sections,
  author       = {Gökay Aydoğan},
  title        = {{Sections}},
  year         = {2026},
  howpublished = {\url{https://github.com/gokayfem/sections}},
  note         = {GitHub repository, fal.ai},
  url          = {https://github.com/gokayfem/sections}
}
```

</details>
