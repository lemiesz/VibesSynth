# VibesSynth

VibesSynth is a synthesizer experiment focused on exploring sound generation through code. This project serves as a playground for learning about audio synthesis, implementing various oscillator types, and visualizing audio output.

## Purpose

The primary goal of this project is to "vibecode" a synthesizer - prioritizing exploration and fun over creating a professional-grade instrument. It is designed to help understand:
- How different pieces of a synthesizer work together to generate audio.
- The mathematical foundations of different oscillator sounds.
- Real-time audio processing and visualization in Python.

**Note:** This is an educational side project and is not intended for general-purpose music production.

## Features

### Advanced Oscillators
Explore a variety of oscillator types, each with unique sonic characteristics:
- **Sine**: Pure tone, the fundamental building block.
- **Square**: Rich in odd harmonics, classic "videogame" sound.
- **Morphing**: Linearly interpolates between Sine and Square waves.
- **Waveshaping**: Uses non-linear saturation (`tanh`) to distort a Sine wave into a Square-like shape.
- **Harmonic**: Additive synthesis building a wave by stacking odd harmonics.
- **Even Harmonic**: Additive synthesis building a wave by stacking even harmonics.
- **Fibonacci**: Additive synthesis using the Fibonacci sequence (1, 2, 3, 5, 8...) for harmonic indices, creating unique, inharmonic timbres.

### Audio Engine
- **ADSR Envelope**: Attack, Decay, Sustain, and Release controls to shape the amplitude of each note.
- **Polyphonic**: Capable of playing multiple notes simultaneously.
- **Real-time Control**: Change oscillator types and morph parameters on the fly.

### Visualization
- **Spectrum Analyzer**: Visualizes the frequency content of the audio signal in real-time.
- **Oscilloscope**: Displays the waveform shape as it is being played.

### Interface
- **Virtual Keyboard**: Clickable piano keys for input.
- **Computer Keyboard Support**: Play notes using your computer keyboard (mapped to `A`, `S`, `D`... for white keys and `W`, `E`... for black keys).
- **Synth Controls**: Intuitive UI for adjusting ADSR envelopes, selecting oscillator types, and controlling morph parameters.

## Getting Started

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    (Requires `numpy`, `sounddevice`, `PyQt6`, `scipy`)

2.  **Run the Synth**:
    ```bash
    python -m vibessynth
    ```

3.  **Play**: Use your mouse or keyboard to play notes and experiment with different oscillator settings!

## Development

To run the test suite:
```bash
python -m pytest
```
