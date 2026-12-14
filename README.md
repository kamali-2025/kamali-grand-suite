# Kamali Grand Suite

Created by Dr. Alireza Kamali Dehkordi.

A two-stage scientific visualization combining cosmic history with biological evolution:

1. **Cosmos Genesis (`cosmos_genesis.py` + `cosmic_disk.py`)**: Real-time Pygame and NumPy simulation from the Big Bang through galactic formation, a tilted protoplanetary dust disk, rotating 3D Earth, and the orbiting 3D Moon with synthesized audio.
2. **Bio-Evolution (`bioevolution/KamaliUnifiedEvolution.pyw`)**: Launches right after Genesis finishes (or when you press `Enter`) to run 3D protein folding and macro-evolution.

## Run

```bat
pip install -r requirements.txt
python -u kamali_grand_suite.py
```

## Controls (Stage 1: Cosmos Genesis)

- `SPACE`: Pause or resume
- `LEFT` / `RIGHT`: Jump between cosmic eras
- `M`: Mute or unmute synthesized audio
- `R`: Replay from the Big Bang
- `ENTER`: Skip straight into Stage 2 (Bio-Evolution)

## Record Video

```bat
python -u record_cosmos.py
```

Exports `cosmos_genesis.mp4` (`1080x780`, `60 fps`, H.264 with stereo AAC audio).
