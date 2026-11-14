# Which art model for which job

Field notes from remastering *Heroes Guard: The Journal* for desktop (November 2026): roughly
200 sprites and 25 room paintings pushed through `edit_art`, with OpenAI gpt-image-2.5 and
Black Forest Labs FLUX.3 compared on the same inputs. The short version:

| Job | Use | Why |
|---|---|---|
| Outpainting a scene wider, extending rooms, adding props in the margins | **gpt-image-2.5** with a `mask` | Understands the picture, continues walls, floors and perspective, invents sensible props. FLUX drifts in colour and style here. |
| Re-rendering a whole object at higher resolution (card, icon, button, character layer) | **gpt-image-2.5** | Closest match to ink-outline, flat-colour cartoon styles; native alpha. |
| Anything with lettering (signs, banners, buttons, card captions) | **gpt-image-2.5** | Keeps the words and the typeface. Verify with OCR anyway. |
| Fragments that only make sense with missing context: arrows without the quiver, a gem without its shield, a weapon without its rack, an overlay stamp | **FLUX.3** (`provider: bfl`, `model: flux-3-image`) | gpt "completes" the fragment: it draws the missing context, recentres and resizes the piece, adds banners. FLUX redraws in place. |
| Contact sheets where exact cell placement matters and gpt has already moved things once | **FLUX.3** | Same reason. Treats the sheet literally. |
| Tiny sources (under ~80 px) | Either, after `sprite_prep`-style upscaling; FLUX.3 did well on a 59x28 px blink frame | Both need at least ~900k input pixels (OpenAI) or 256 px (BFL). |
| Soft things: glows, smoke, sparkles, shadows | **FLUX with `cutout: difference`**, or keep the original | gpt tends to harden them; a glow sprite re-rendered and alpha-locked looks wrong. Semi-transparent originals are usually best left alone. |
| Pure black glyph icons on transparent | **gpt-image-2.5** on a white sheet, then `black_to_alpha` | Both providers drop black-on-transparent glyphs; rendering on white fixes it. |

## How to tell gpt has gone wrong

When a re-render is pasted back over the original with an alpha lock (take the model's colour,
keep the original cut-out), a small global shift is normal (2 to 10 px at 1024 px cells). If the
best match sits at the edge of the shift search and the residual score is high (above roughly
200 on a 0-255 RGB scale), the model moved or resized the subject rather than sharpening it.
Do not re-prompt gpt at that point; send the same sheet to FLUX.3.

Other tells: a gpt sheet that gained racks, pedestals, ribbons or ground lines the input did
not have; caption boxes that became wider than the card; props that migrated to the cell centre.

## Prompt habits that helped

- gpt-image: add "no glow, no shadow, match reference colours exactly". It otherwise adds a faint
  halo and warms the palette slightly.
- For style-matching an extension to old, flat art, say so explicitly and pass the original as a
  second reference: "flat cel shading, thick uniform black ink outlines, large simple shapes,
  bright even lighting, no light sources, no texture, no gradients, no painterly rendering".
  Left to itself gpt renders dark, moody, textured and detailed, which reads as a different game.
- Contact sheets: "Reproduce every sprite in exactly the same cell, same position, size,
  orientation and proportions so the sheet can be sliced." Use cells shaped like the sprites
  (card-shaped cells for cards) so the model has no spare room to recompose. Keep 512 px cells
  or larger; 384 px softens line work.
- Layered rigs (a character split into head, chest, arms): composite the layers, re-render the
  composite once, split back by the original layer alphas. Models cannot re-render a disembodied
  arm consistently.
- Composite partial sprites with their context the same way (rack + weapon, shield + gem,
  board + chains), then split. This is the cheap alternative to switching provider.

## Costs seen

- gpt-image-2.5 `quality: high`, 2-4 MP: about 20 to 30 cents a call.
- FLUX.3: about 10 cents a call; `cutout: difference` doubles it.
- A full sprite pass (about 20 sheets) came to roughly $6; each 2560x1440 room about 50 cents
  including a failed variant or two.

## Things neither model should be asked to do

- Semi-transparent overlays (dim plates, fades): the original is already correct.
- Animation strips with many frames in one file: the frame grid gets re-spaced. Slice first.
- Photo-like card art: it is not line art, and "sharpening" it changes the picture.
