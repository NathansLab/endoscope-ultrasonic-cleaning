# Ultrasonic self-cleaning for endoscope optics

A one-week team prototype from the project week *Applied Surgineering* at TUM.

During laparoscopic surgery, blood, smoke and condensation settle on the tip of the endoscope. Today the surgeon
pulls the scope out, wipes it and puts it back in, sometimes many times per operation. The idea here is to clean
the window **in place**. A small piezo ring sits behind a thin window at the tip. Driven at its resonance
(around 140 kHz), the ring makes the window vibrate and atomize droplets on it, the way ultrasonic cleaners
clear camera covers on cars.

| | |
|---|---|
| <img src="images/prototype_setup.jpg" alt="Driver board, transformer and piezo holder"> | <img src="images/piezo_holder.jpg" alt="Printed piezo holder"> |

## What we built in one week

- **Piezo holder.** A 3D-printed clear holder (Formlabs Form 4) for a PZT-8 ring of 10 × 5 × 2 mm with a window
  in front, sized to fit a 5 mm endoscope.
- **Driver.** An STM32 Nucleo-G474RE with an X-NUCLEO-IHM08M1 power board as a full bridge, plus a hand-wound
  ferrite step-up transformer.
- **Firmware** in Rust (Embassy). It sweeps 100–200 kHz to find the resonance, then drives bursts at that
  frequency.

<p align="center"><img src="images/concept_clip_on.png" width="60%" alt="Clip-on concept: piezo ring and window on the tip of an endoscope"></p>

## Result

**Proof of concept.** The window vibrates, but not yet strongly enough to remove dirt reliably. The prototype is
already small. Integrating the ring into the tip of a real endoscope looks feasible, because it only needs
two extra wires next to the image sensor.

<p align="center"><img src="images/concept_integrated.png" width="60%" alt="Integrated concept: piezo ring inside the endoscope tip"></p>

## Ideas beyond cleaning

**Traveling wave.** If the ring is split into segments that are driven with a phase shift, a wave runs around
the window and pushes droplets off to the side.

| | |
|---|---|
| <img src="images/idea_segmented_ring.png" alt="Ring split into four segments"> | <img src="images/idea_traveling_wave.gif" alt="Traveling wave around the ring"> |

**Self-check.** The same transducer can sense. A droplet on the window shifts the resonance, and the camera
image gets blurry. Either signal can trigger a cleaning burst automatically.

<p align="center"><img src="images/idea_self_check.png" width="80%" alt="Dirt detected by camera image or resonance shift triggers cleaning"></p>

**Cleaning and imaging.** With the tip on tissue, a second, higher-frequency mode could send pulses into the
tissue and listen for echoes, like a tiny ultrasound probe on the camera.

| | |
|---|---|
| <img src="images/idea_mode_cleaning.png" alt="Cleaning mode"> | <img src="images/idea_mode_imaging.png" alt="Imaging mode with echoes from a tissue layer"> |

**Therapy.** Focused ultrasound can also heat or destroy tissue on purpose (HIFU, thermal ablation,
histotripsy), for example a small lesion below the surface.

<p align="center"><img src="images/idea_focused_ultrasound.png" width="60%" alt="Focused ultrasound on a lesion below the surface"></p>

**Localization.** In robotic or hybrid surgery, an ultrasonic beacon on an instrument tip could be located by
time of flight, so the robot knows where to point the camera.

<p align="center"><img src="images/idea_localization.png" width="60%" alt="Instrument with ultrasonic beacon located by time of flight"></p>

**Working together.** The scope could receive from an external probe on the skin, and several tips with
transducers could form an array that locates structures such as vessels.

| | |
|---|---|
| <img src="images/idea_external_probe.png" alt="Endoscope tip inside and ultrasound probe outside the abdomen"> | <img src="images/idea_array.png" alt="Several tips locating a vessel together"> |

## Repository

| Folder | Contents |
|---|---|
| [cad/prototype_holder](cad/prototype_holder) | STEP and STL of the printed holder as built |
| [cad/concept](cad/concept) | parametric CadQuery model of the clip-on concept in a 10 mm trocar |
| [firmware/piezo-driver](firmware/piezo-driver) | Rust firmware for the Nucleo-G474RE and IHM08M1 |

Comments in the code are in German.

**Related work:** Yu et al., *In situ endoscope decontamination via ultrasonic vibration enhancement*, SSRN
preprint, [doi:10.2139/ssrn.7239585](https://doi.org/10.2139/ssrn.7239585).

This is a student prototype, not a medical device. It was never used on patients.
