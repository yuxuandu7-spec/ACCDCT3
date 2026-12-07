# Ask Me Later

An English divination experiment with the attitude of a reluctant clerk. Write a question, hold the desk bell, and release it. The model reads the actual question and generates a short reply. The receipt and impatient voice take their cue from Squidward.

## Current version

Version 2 uses **Qwen/Qwen3-4B**, fine-tuned locally on 60 original English question-and-answer pairs in `data/style-qa.json`. These are newly written examples of practical advice with dry humor, not copied show dialogue. LoRA trains the query and value projection adapters with rank 8 for one epoch. The full system and user question are passed into the chat template. The bell duration affects the random seed, not the subject of the answer. Answers are generated locally without an external AI API or prerecorded fortune lookup.

`model/dialogue-adapter/model.pt` contains the actual trained adapter state dictionary. It requires the separately downloaded Qwen base model. The same adapter is provided as safetensors for PEFT loading. `training.json` records the actual run, loss, dataset hash, and base model identity. Base model license: Apache 2.0; obtain its license and weights from https://huggingface.co/Qwen/Qwen3-4B.

The first iteration used the classroom minGPT repository and 520 deduplicated Squidward excerpts from Wikiquote. It learned fragments of the voice but could not answer questions coherently. That checkpoint remains in `model/model.pt`, with its configuration and source manifest. `oracle_character.py` preserves that earlier inference code; the live page uses `oracle.py` and the new dialogue adapter. This revision is a change of model architecture, not an improvement to minGPT's original weights.

## Run locally

Install `requirements.txt` in a Python environment. Download the Qwen base model using Hugging Face's `snapshot_download`, then set `ASK_BASE_MODEL` to its local directory and run:

```sh
python server.py 8771
```

Open http://127.0.0.1:8771/. On this workspace the default base path points to `work/ask-me-later/base-qwen3` at the workspace root. Apple GPU inference requires MPS access; CPU inference works more slowly. No keys are required.

The Python inference server must remain running. GitHub Pages alone cannot execute PyTorch; static hosting is insufficient for live readings.

## Reproduce training

```sh
python train_dialogue.py --base /absolute/path/to/base-model --epochs 1
```

The training examples and the system instruction are included. `train.py` and `vendor/mingpt` preserve the first classroom-code experiment. Source collection files relate to that first experiment, not to the new original question-answer dataset.

## Interface and records

The ritual is to ask a question, hold and release the desk bell, and receive a paper-style ticket. Save a reaction and belief rating; later, add what happened. The browser stores actual user actions in localStorage under `ask-me-later-readings`. Three selected actual development readings are also included in `data/development-readings.json` so a fresh browser can see the documented results. Local entries and archived entries are deduplicated by question and original output; archive-only entries are read-only. Later local tests are not automatically written back into that file, so refresh the archive before publishing. Dates are kept internally, but visible records use Test 1, Test 2, and so on. Existing entries are retained; their older generated text is not rewritten as if it came from the new model.

The working documentation page contains the project explanation and ritual, not assignment instructions. The page does not claim that the selected development readings satisfy the five-day requirement. Classmate sessions, readings received from peers, and later confirmations still need actual records. Planning templates and fictional examples are kept outside this deliverable.
