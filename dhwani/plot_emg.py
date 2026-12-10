import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation

import config
from emg_reader import EMGReader

SECONDS = 3


def main():
    emg = EMGReader()
    size = SECONDS * config.SAMPLE_HZ
    history = np.zeros(size)
    figure, axis = plt.subplots(figsize=(10, 4))
    (line,) = axis.plot(np.linspace(-SECONDS, 0, size), history)
    axis.set_ylim(0, 1023)
    axis.set_xlabel("seconds")
    axis.set_ylabel("ADC value (0-1023)")
    title = axis.set_title("")

    def update(_):
        nonlocal history
        new = emg.take()
        if len(new):
            history = np.concatenate([history, new])[-size:]
        line.set_ydata(history)
        off = (history[-config.SAMPLE_HZ // 2 :] < 0).any()
        title.set_text("ELECTRODE OFF" if off else "signal")
        title.set_color("red" if off else "black")
        return line, title

    animation = FuncAnimation(figure, update, interval=50, cache_frame_data=False)
    plt.show()
    del animation
    emg.close()


if __name__ == "__main__":
    main()
