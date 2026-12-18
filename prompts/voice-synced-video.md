# Voice-synced video prompt

Use this contract when dialogue or narration is recorded outside Flow. Read `core/flow-voice-sync.md` first; the duration and the `MOUTH TIMELINE` line come from `scripts/voice_timing.py`, never from estimation.

## Fill order

1. `DURATION`: the segment's `duration` from `plan.json`
2. style line: the format specialist's line, unchanged (stick figures: `formats/flow-stick-animation.md`)
3. cast line: every visible character, with handle and identity marks
4. beats: one per second; a character is "talking" in every beat their window overlaps
5. `MOUTH TIMELINE`: copied unchanged from `mouth-timelines.md`
6. `FINAL FRAME`, then the `AUDIO` block below

## Contract

```example
NO TEXT IN THE IMAGE: do not render words, letters, numbers, speech bubbles,
captions, logos, or watermarks.

DURATION: [N] seconds exactly.
REFERENCES TO ATTACH: @CharacterA, @CharacterB, @Location
LOCATION: @Location

STYLE: [format style line, unchanged]
CAST: @CharacterA [identity marks]. @CharacterB [identity marks].
No other characters appear.
SET: @Location [fixed layout, ground line, props].
CAMERA: [locked medium or wide; one move at most].

0-1s: [action]; @CharacterA mouth closed; @CharacterB mouth closed.
1-2s: @CharacterA talking, small head bob, facing @CharacterB; @CharacterB listens with a closed flat-line mouth.
[... one line per second to N ...]

MOUTH TIMELINE: [copied from the planner]

FINAL FRAME: [exact final state, including every mouth state].

AUDIO: No speech, no singing, no music. Only very soft room tone.
Generated audio is replaced in post by the external voice track.
```

## Rules

- Never write the spoken words into the video prompt. Flow would try to speak them.
- Talk windows decide the beats, not the other way round.
- If a beat and the `MOUTH TIMELINE` disagree, the `MOUTH TIMELINE` wins; fix the beat.
- Validate with `--segment-length` set to the planned duration. On Omni segments that use mixed lengths, validate each segment with its own length.
