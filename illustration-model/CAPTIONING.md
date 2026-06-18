# Captioning Guide for Wandercards LoRA Training

## The core rule

**Caption the subject. Never the style.**

This is the single most important thing to understand before you write a single caption.

The trigger word (`wndrcrdstyle`) is what anchors the style to the LoRA. If you also repeat style-describing phrases in your captions — words like "illustration", "vintage poster", "flat design", "painterly", "travel art" — the model will attach the look to *those words* instead of (or alongside) the trigger. The result: the LoRA only fires when callers happen to use those exact phrases in their prompts, and breaks completely when they don't.

Write captions as though you are describing what you see to someone who cannot see the picture, with zero mention of how it was made or what it looks like artistically.

---

## The caption recipe

```
<trigger>, <subject>, <composition>, <background colour>
```

**Example result:**
```
wndrcrdstyle, Eiffel Tower seen from the Champ de Mars, centred full-height, deep navy blue background
```

Each field:

| Field | What to write | What NOT to write |
|---|---|---|
| `<trigger>` | Always `wndrcrdstyle` (or your chosen token), verbatim, first | Any variation, never skip |
| `<subject>` | The main thing in the image — a landmark, an object, a scene | Style words ("illustration of…", "poster of…") |
| `<composition>` | Where the subject sits and how it is framed | Aesthetic judgements ("beautiful", "artistic") |
| `<background colour>` | The dominant background colour or gradient in plain English | "colourful", "vibrant", "nice" |

---

## Do / Don't examples

### Landmarks

| ✓ Do | ✗ Don't |
|---|---|
| `wndrcrdstyle, Colosseum from the south-east, slightly off-centre, terracotta orange background` | `wndrcrdstyle, illustrated Colosseum, vintage travel poster style, warm tones` |
| `wndrcrdstyle, Big Ben clock tower, full height centred, midnight blue sky` | `wndrcrdstyle, London art print, graphic illustration` |

### Celebrations / occasions

| ✓ Do | ✗ Don't |
|---|---|
| `wndrcrdstyle, bride and groom silhouette facing each other, centred, blush pink background` | `wndrcrdstyle, wedding illustration, romantic poster art, soft tones` |
| `wndrcrdstyle, birthday cake with lit candles, close-up front-on, golden yellow background` | `wndrcrdstyle, celebration artwork, festive graphic style` |

### Objects / details

| ✓ Do | ✗ Don't |
|---|---|
| `wndrcrdstyle, vintage Vespa scooter, three-quarter view, sage green background` | `wndrcrdstyle, retro scooter illustration, flat colour art` |
| `wndrcrdstyle, tropical palm trees on a beach, panoramic crop, coral sunset background` | `wndrcrdstyle, travel art, exotic destination graphic` |

---

## About title text in source images

Your source covers include printed place names, years, and other typography. When writing captions:

- **Ignore the text entirely.** Do not transcribe it. Do not mention that text exists.
- If the text is prominent enough to distort the composition, consider cropping it out of the source image before preparing the dataset.
- The model must never learn to render readable lettering — that causes unpredictable text artefacts at inference time. Typography is added in code by `compositor.py` after generation.

---

## Composition vocabulary cheatsheet

Lean on these neutral, descriptive phrases:

- Position: `centred`, `left-aligned`, `filling the frame`, `small in distance`, `in the foreground`
- Crop: `full height`, `three-quarter view`, `aerial view`, `close-up`, `wide landscape`, `panoramic`
- Background: `flat [colour] background`, `gradient [colour] to [colour]`, `clear [colour] sky`, `solid [colour]`

Keep it concrete and spatial. A future reader (the inference prompt) needs to recreate the composition, not the art direction.

---

## Minimum viable dataset

You need at least **15 captioned images** before training. 30–60 is the practical sweet spot for a style LoRA. More is better, but consistency of captioning matters more than raw count. Ten perfectly captioned images outperform fifty sloppily captioned ones.
