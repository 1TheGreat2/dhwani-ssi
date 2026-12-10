# Roadmap

## The minimum working system

At its smallest, Dhwani does this, and nothing more:

```
 mouth a word ──► EMG sensor ──┐
                               ├──► numbers ──► model ──► "water" ──► speaker
 mouth a word ──► webcam ──────┘
```

1. **Record.** One person mouths each of 5 words, 10 times each, silently.
   Every take is exactly 2 seconds of EMG and video. (`record.py`: done.)
2. **Describe.** Each take is turned into a fixed-length list of numbers
   that captures how the muscle and the lips moved. (`features.py`: EMG done,
   lips not yet.)
3. **Learn.** A model learns which lists of numbers go with which word.
   (`model.py`, `train.py`: not yet.)
4. **Test honestly.** Hold some takes back, never train on them, and measure
   accuracy only on those. With 5 words, guessing gets 20%. Anything well
   above that is the system working.
5. **Use it live.** Press a key, mouth a word, and the computer says it.
   (`live.py`: done, once 2 and 3 exist.)

That is the whole goal for the first version: **5 words, 1 person, clearly
better than guessing, working live**.

## After the minimum

Ideas for where it goes next.

- **Which sensor matters more?** Try lips only, EMG only, and both. Measure
  each honestly.
- **More words.** 5 is a start. How does accuracy change at 10 or 20?
- **More people.** Does a model trained on one person work on another?
- **Emotion.** The face shows more than the lips. If the computer could tell
  whether the speaker is happy, angry or sad, the spoken voice could change
  to match.
- **Know when it doesn't know.** A wrong word spoken confidently is worse than
  saying nothing.
- **Better hardware.** One EMG channel is very little. More channels, or a
  sensor made for muscles rather than hearts, would see much more.

## Who it is for

People who can't use their voice: after a laryngectomy, a stroke, or with
some motor-neuron diseases. Keep them in mind when you decide what "working"
means.
