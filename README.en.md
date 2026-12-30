# COS 场景重构系统 · CosFusion

[中文](README.md) · [Skill](skills/cosfusion/SKILL.md) · [Walkthrough](skills/cosfusion/references/examples.md) · [Plate conventions](skills/cosfusion/references/plates.md)

Start with a portrait and flat images or build a set in Blender. The three portrait examples show the artist's work. The crystal and lantern examples below show what the included scripts can reproduce.

## Compositing with 2D assets only

| Before · Flat layers | After · Integrated lighting |
| :---: | :---: |
| ![Portrait in front of a giant mechanical figure with the person's face pixelated](assets/thunder/before.webp) | ![Violet light on the hair and palms, with the person's face pixelated](assets/thunder/after.webp) |

The mechanical figure and the person stay in place. In the second pass, the glowing core lights the hair, arcs of electricity illuminate both palms and shadows anchor the feet to the rocks.

Try this prompt with your own draft.

> $cosfusion Review my 2D composite. Keep the composition, person and costume intact. Use only the existing flat assets. Identify three places where the layers look disconnected. For each, explain the light source, where the light should land and which Photoshop layer to adjust. Give advice only.

## Start with a layered Photoshop document

Try [building a scene from flat assets](skills/cosfusion/references/flat-order.md), [matching a person to the scene](skills/cosfusion/references/match-person.md) or [repairing seams and shadows](skills/cosfusion/references/patches.md). These guides are in Chinese.

Select an isolated person layer in a layered RGB document. In desktop Photoshop, choose File → Scripts → Browse and run [prepare_portrait.jsx](skills/cosfusion/scripts/prepare_portrait.jsx). It creates an unsaved duplicate with two shadow layers, two clipped Curves with black masks, and three clipped paint layers. The initial appearance should stay the same. You decide where to paint and which areas to protect. See [setup and limits](skills/cosfusion/references/portrait-stack.md). The examples above predate this helper.

## Robin · From a convention portrait to a starlit stage

<table>
<tr><th width="27%">01 · Original photo</th><th width="73%">06 · Final composite</th></tr>
<tr><td width="27%"><img src="assets/robin/01-photo.jpg" alt="Robin balancing on one foot at a convention"></td><td width="73%"><img src="assets/robin/06-final.jpg" alt="Robin with wings and flowing hair on a starlit stage"></td></tr>
</table>

Only one foot touches the floor. The toe and heel of that shoe determine the platform height. A wider frame makes room for the raised microphone, wings and skirt. A contact shadow and a reflection anchor the shoe to the stage.

<details>
<summary>See the four intermediate steps in Blender and Photoshop</summary>

| 02 · Block out the Blender set | 03 · Assemble the stage plates |
| :---: | :---: |
| ![Platform, railing and overlapping frames](assets/robin/02-stage.jpg) | ![Stage with skyline, stars, musical staff and lighting](assets/robin/03-set.jpg) |
| **04 · Align the portrait and microphone** | **05 · Layer the wings, hair and skirt** |
| ![The shoe rests on the platform](assets/robin/04-portrait.jpg) | ![Hair flows behind the arm and across the waist](assets/robin/05-costume.jpg) |

Compare the waist in steps 04 and 05. A strand comes around the waist ornament while the rest of the hair passes behind the arm. Local shadows separate the layers.

</details>

This earlier project includes a manual lighting and color pass. The open-source preview has yet to be tested on this project.

> $cosfusion Review my convention portrait. Preserve the pose. Identify the supporting foot and key light, then plan a wide stage, camera, Blender plates and Photoshop layer order. Give advice only.

## Moonlit water · Two passes on the same portrait

| Without the skill · First pass | With the skill · Second pass |
| :---: | :---: |
| ![First composite with face pixelated](assets/moonlight/before.jpg) | ![Second composite with moonlit hair and a ripple below the toes, face pixelated](assets/moonlight/after.jpg) |

Follow the moonlight along the hair, the warm reflection from the petals on the palm and the light where the toes meet the water.

<details>
<summary>Compare close-ups of the hair, water and hand</summary>

| Without the skill | With the skill |
| :---: | :---: |
| ![First pass details with face pixelated](assets/moonlight/details-before.jpg) | ![Second pass details with face pixelated](assets/moonlight/details-after.jpg) |

</details>

Both passes used the same PSD. The artist used a personal version of the skill for the second pass. The open-source preview has yet to be tested on that project. All faces are pixelated.

## What CosFusion does

A Chinese-language agent skill for integrating cosplay portraits into a scene using flat Photoshop assets or Blender plates. Match the set to the pose and lighting of a real photograph, render independent plates, and assemble an editable Photoshop document.

## Install

Choose **Code → Download ZIP** on GitHub and extract the archive. Copy the whole `skills/cosfusion` folder into your project's `.agents/skills/` directory. For the standalone archive, copy its top-level `cosfusion` folder. Check that `.agents/skills/cosfusion/SKILL.md` exists. Start a new session in the project and try this prompt with a photo.

> $cosfusion Plan a night railway platform around this portrait. Keep the face and costume unchanged. Show how the hand, railing and scarf should overlap. Give advice only.

Agent access, costs and permissions depend on the host. The seven helper scripts run locally without a model account or API key. Host applications and third-party assets are separate.

The [Chinese troubleshooting guide](skills/cosfusion/SKILL.md) covers flat composites, hair and fabric, matching the camera, materials, practical lighting, movable layers, atmospheric effects, and local Photoshop corrections. Facial retouching is optional and should be requested explicitly.

For a local comparison, export aligned, opaque 8-bit sRGB PNG previews before and after an edit. With Python 3.10+ and Pillow, run `python scripts/compare_regions.py a.png b.png --box 0 0 20 20` from the Skill directory. The box uses left, top, width and height in pixels. Repeat `--box` to check an area that should stay unchanged. [Reading the results](skills/cosfusion/references/proof.md).

## What stays when a lamp goes out?

![A working lamp, the unlit fixture and the room after removal](assets/demo/states.jpg)

Watch the cool sphere and the faint image of the fixture on the tiles. The [three-state lighting study](skills/cosfusion/references/switches.md) renders these views using Cycles. From the Skill directory, run `blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/lamp_study.py -- --out ../lamp-test01` with a fresh output folder. This separate example was tested in Blender 4.5.0.

For aligned straight-alpha 8-bit RGBA PNG previews, `python scripts/compare_cutouts.py approved.png revision.png` reports coverage and RGB differences separately. Add `--sheet edge-proof.png` only to create a new visual comparison. See [edge checks](skills/cosfusion/references/matte.md) for the optional protection mask, crop and tolerance.

## Run the sample independently

| Subject group visible | Subject group hidden |
| :---: | :---: |
| ![A crystal and a small ring floating above the plinth](assets/demo/visible.jpg) | ![The large ring, plinth and foreground remain behind the hidden subject](assets/demo/hidden.jpg) |

These views come from the included demo assembled in Photoshop. Hide the group named “03 主体与投影” to remove the crystal and its small ring. The plinth, large background ring and foreground arcs should stay in place.

In a writable copy, open a terminal in the directory containing SKILL.md. Make sure the output directory does not exist. Run the following command with Blender on your PATH.

~~~sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/render_stack.py -- --demo --out ../cf-demo01
~~~

The new folder contains a procedural scene, four 16-bit PNG plates and a manifest. With Python 3.10+ and Pillow, optionally run `python scripts/check_stack.py ../cf-demo01`. In desktop Photoshop choose File → Scripts → Browse, run [assemble.jsx](skills/cosfusion/scripts/assemble.jsx) and select the output folder. Save the new document as a layered PSD. Hide the subject group to reveal the background behind the crystal.

The sample was tested on Windows with Blender 5.3.0 and Photoshop 27.2.0. Test other versions on a copy. For your own sets, prepare a trusted Cycles scene using the documented collection names. Independent renders omit interactions such as reflections and shadows between plates. Keep a combined reference for comparison. Portrait extraction, set design and final retouching require separate work.

## License

The original scripts and documentation are distributed under [GPL-3.0-or-later](LICENSE). Check permissions for any additional assets you use and review metadata before sharing outputs.

The examples in `assets/robin/`, `assets/thunder/` and `assets/moonlight/` are for display only and are excluded from the GPL grant. Their respective rights holders retain all rights. Obtain permission before reusing the images.
