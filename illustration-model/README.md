# Wandercards Illustration Model

Custom LoRA pipeline that makes every generated cover look like it came from the same hand. Four steps: prepare, caption, train, serve.

---

## Prerequisites

```bash
pip install pillow
pip install fal-client           # serving only
```

For training, install [Ostris ai-toolkit](https://github.com/ostris/ai-toolkit) on your rented GPU instance:

```bash
git clone https://github.com/ostris/ai-toolkit
cd ai-toolkit && pip install -r requirements.txt
```

---

## Step 1 — Prepare the dataset

Drop your source illustrations into `dataset_raw/`, then run:

```bash
python prepare_dataset.py
```

Options:
```
--trigger WORD    Trigger token (default: wndrcrdstyle)
--size 1024       Longest side in pixels (default: 1024)
--src dataset_raw
--dst dataset_prepared
```

Output: resized PNGs + caption stub `.txt` files in `dataset_prepared/`.

---

## Step 1.5 — Write captions

**Read `CAPTIONING.md` before touching any caption file.**

Open each `.txt` in `dataset_prepared/` and fill in the subject, composition, and background colour. The trigger word is already there — do not remove it.

---

## Step 2 — Train the LoRA

1. Rent an RTX 4090 instance on [RunPod](https://runpod.io), [Lambda](https://lambdalabs.com), or [Vast.ai](https://vast.ai). ~$1–2/hour.
2. Clone ai-toolkit and this repo onto the instance.
3. Run training:

```bash
python run.py train_config.yaml
```

4. Download `output/wandercards_style/*.safetensors` when done.
5. **Tear down the GPU immediately.** Training is a one-time job.

---

## Step 3 — Upload and configure serving

1. Upload the `.safetensors` to fal.ai: [fal.ai/dashboard](https://fal.ai/dashboard) → Storage.
2. Copy `.env.example` to `.env` and set `FAL_KEY` and `LORA_URL`.
3. Load env vars in your app (`python-dotenv` or your platform's secret manager).

---

## Step 4 — Generate covers in your app

```python
from dotenv import load_dotenv
load_dotenv()

from serving.client import generate_illustration
from serving.compositor import compose_cover

illustration = generate_illustration(
    subject="Eiffel Tower seen from the Champ de Mars",
    detail="anniversary trip",
)

cover = compose_cover(
    illustration=illustration,
    title="Paris",
    year="2024",
    detail="Our Anniversary",
)

cover.save("cover.png")
```

No style parameter. No model parameter. The style is the model.

---

## Architecture

```
dataset_raw/          → source illustrations (gitignored)
dataset_prepared/     → resized PNGs + caption stubs (gitignored)
prepare_dataset.py    → Step 1
CAPTIONING.md         → Step 1.5 (human task)
train_config.yaml     → Step 2 (runs on rented GPU, once)
serving/
  client.py           → Step 3 (calls fal.ai, returns illustration)
  compositor.py       → Step 4 (overlays title/year/detail)
.env.example          → required secrets (names only)
```

Billing:
- Training: rented GPU, billed by the hour, one-time only.
- Serving: fal.ai, billed per generation ($0.012/megapixel as of June 2026), no standing server.
