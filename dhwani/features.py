import numpy as np

import config


def emg_features(signal, fs=config.SAMPLE_HZ, steps=20):
    """Turn a raw EMG take into `steps` numbers: how strongly the muscle was active over time."""
    x = signal.astype(float)
    off = x < 0
    if off.all() or len(x) == 0:
        return np.zeros(steps)
    x[off] = np.median(x[~off])
    x = x - x.mean()
    window = max(1, int(0.05 * fs))
    envelope = np.convolve(np.abs(x), np.ones(window) / window, mode="same")
    return np.array([chunk.mean() for chunk in np.array_split(envelope, steps)])


def lip_features(frames):
    """Not written yet.

    Input:  frames, a numpy array of shape (n_frames, height, width), grayscale video of one take.
    Output: a 1-D numpy array of numbers that describes how the lips moved.
            It must have the same length for every take, whatever n_frames is.
    """
    raise NotImplementedError("lip_features is not written yet: see GUIDE.md, part 5")
