# CineJot Astra Studio

[简体中文](README.md) · **v1.4.0-rc.1** · A video production skill for Codex, with an offline motion editor and five editable short films.

[**Try the offline kit · 4.2 MB**](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/downloads/CineJot-Start-v1.4.0-rc.1.zip) · [Get just the skill · 113 KB](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/downloads/CineJot-Astra-Studio-v1.4.0-rc.1.zip) · [Download all projects](https://github.com/yej712144-cmyk/cinejot-astra-studio/archive/refs/heads/main.zip)

<a href="https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/30s.mp4">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="CineJot-Examples-Vol02/stills/reel.jpg">
    <img src="docs/preview.gif" width="100%" alt="Five excerpts from a miniature railway, an illustrated cat story, a botanical app, a sound-driven particle animation and a simulated tennis replay.">
  </picture>
</a>

[Download the 30-second reel with sound](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/30s.mp4)

## Make a title in your browser

Extract the offline kit and open `CineJot-Start/index.html`. No server, Python or Blender is required for this preview. The interface and detailed production guides are in Chinese.

1. Choose a chapter in the reel, then scroll to the title editor.
2. Type a title and choose **潮汐** (tide), **杂志** (magazine) or **远山** (mountains). Scrub through the three-second animation.
3. Save a PNG with **保存当前帧** or export a reusable preset with **保存参数 JSON**.
4. Open **动效工作台** and select **导入参数** to load the preset. The full editor includes 24 components. Browser recordings are silent previews.

## Install in Codex

The offline kit includes the full skill. Copy the `cinejot-astra-studio` folder to either the project's `.agents/skills/` or your personal `~/.agents/skills/` directory. On Windows, the personal location is `%USERPROFILE%\.agents\skills\`. Back up any previous copy outside the skill directory.

Check that the entry point is `.agents/skills/cinejot-astra-studio/SKILL.md`. Reopen the project and try this prompt without any media files.

```text
Use $cinejot-astra-studio to plan a six-second vertical film at 24 fps.
Show a paper lamp being folded, opened and switched on in three shots.
Start the final shot at four seconds. Match the switch sound to the light.
Return a storyboard CSV and audio cue CSV. Check timing and stop before rendering.
```

Compare the [storyboard](cinejot-astra-studio/examples/storyboard.csv) and [cue sheet](cinejot-astra-studio/examples/audio-cues.csv). The switch and the light should coincide at 4 seconds.

## Explore the five projects

Extract the [full repository](https://github.com/yej712144-cmyk/cinejot-astra-studio/archive/refs/heads/main.zip) and open `CineJot-Examples-Vol02/index.html` to watch the full edits. Each includes a clean picture track, original audio, shot timings, source code and a render configuration.

| Film | Duration | Starting point |
| --- | --- | --- |
| [Bay 07](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/01-bay/v01/final.mp4) | 10 s | Edit the [fictional coastal station in Blender](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/01-bay/Bay07.blend) |
| [Catch a Star](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/02-flight/v01/final.mp4) | 12 s | Adjust the [cat's pose and gaze](CineJot-Examples-Vol02/code/flight.py) |
| [Field Notes](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/03-note/v01/final.mp4) | 9 s | Retime a [concept app interaction](CineJot-Examples-Vol02/code/note.py) |
| [Phase Garden](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/04-pulse/v01/final.mp4) | 12 s | Map a new WAV to [particle motion](CineJot-Examples-Vol02/code/pulse.py) |
| [Inside the Line](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/05-court/v01/final.mp4) | 10 s | Compare two views of the [simulated bounce](CineJot-Examples-Vol02/05-court/trajectory.csv) |

The six [skill modules](cinejot-astra-studio/SKILL.md) cover shot analysis, motion design, tracking, animation, audio and editorial review. Rendering dependencies vary by task. See [local tools](cinejot-astra-studio/references/tool-selection.md), [validation notes](docs/checks.md) and [checksums](downloads/SHA256SUMS.txt).

No open-source license has been specified.
