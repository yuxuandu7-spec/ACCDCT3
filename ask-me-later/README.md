# Ask Me Later

An English three-coin divination experiment inspired by Squidward’s dry, impatient personality. Write a question, hold the cast button, and release it. Three virtual coins represent the present, an obstacle, and a possible direction. The last coin sets an opening or delay; the complete cast, question, day, and hold duration influence the sampling seed. The generated reading appears on a receipt.

## Training and runtime

The first experiment used the class minGPT code and 520 dialogue excerpts collected from Wikiquote. Its full checkpoint is `model/model.pt`.

The current model starts from `mlx-community/Qwen3-8B-4bit`. A fresh rank-8 LoRA adapter was trained locally on 20 original character-inspired coin readings, with four held-out validation examples. Training ran for 60 updates, batch size 1, learning rate 1e-5, adapting the final eight layers. These are original examples, not copied show dialogue. The exact examples and instruction are in `train_coin_voice.py`; generated datasets are in `data/coin-voice/`.

The trained adapter is active at 0.03 times its saved scale because its full influence degraded coherence. Runtime prompting adds six original voice examples and relevance instructions. The character voice therefore comes from fine-tuning and prompting together, and is still imperfect. `coin_oracle.py` contains the current generation path. Earlier experimental code is retained as process material.

## Published weights

- `model/coin-voice-adapter/model.pt`: genuine learned LoRA tensors exported as float32 PyTorch tensors, not the entire base model.
- `model/coin-voice-adapter/adapters.safetensors` and `adapter_config.json`: matching MLX adapter.
- `model/coin-voice-adapter/training.json`: actual run details and dataset hash.
- `model/coin-voice-adapter/runtime.json`: inference calibration.
- `model/model.pt`: earlier full classroom minGPT checkpoint.

The current adapter requires the matching Qwen3-8B base model, downloaded separately from https://huggingface.co/mlx-community/Qwen3-8B-4bit. Base license: Apache 2.0. Classroom code attribution is retained in `vendor/NOTICE.md`.

## Run locally

Use an Apple Silicon Mac and install `requirements.txt` in a Python environment. Set `ASK_BASE_MODEL_MLX` to the downloaded base directory, then run `python server.py 8771` and open http://127.0.0.1:8771/. The model loads on the first reading. No external inference API or key is used.

To reproduce the latest training, set the base directory in `train_coin_voice.py` and run `python train_coin_voice.py`. The script trains a fresh adapter and exports the learned tensors to `.pt`.

## Documentation and media

GitHub Pages serves the documentation edition: images, the user’s actual screen recording, all nine saved development records, and downloadable weights. It does not run live inference. The local page supports live readings; `?view=docs` previews the published edition. This submission does not require a paid model hosting service.

`assets/coin-demo.mp4` is the supplied recording converted for web playback, with its audio retained. The three `coin-*.png` screenshots were supplied separately and show another reading. Historical development records preserve their original outputs and are not presented as newly generated readings or invented participants.
