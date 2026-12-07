# EyeWise: A Nudge Theory-Based Approach to Enhancing Blink Behavior in Computer Users

Official implementation and evaluation scripts accompanying the **IPSJ DPSWS 2024** paper:

> **EyeWise: A Nudge Theory-Based Approach to Enhancing Blink Behavior in Computer Users**  
> Muhammad Furqan Rasyid, Tomokazu Matsui, Yuki Matsuda, Hirohiko Suwa, and Keiichi Yasumoto  
> *Nara Institute of Science and Technology (NAIST) / RIKEN AIP / Okayama University*

---

## Overview

Prolonged computer use often reduces blink frequency and contributes to digital eye strain. **EyeWise** is a real-time, webcam-based blink monitoring and nudging system built with OpenCV, dlib, and Tkinter.

Drawing on **nudge theory** from behavioral economics, EyeWise combines:
1. **Decoy-Based Reminder Interval Selection:**  
   In the settings menu, users choose among three blink reminder intervals:
   - `1 minute (Recommended)`
   - `2 minutes`
   - `3 minutes (Not Recommended)` *(decoy option designed to make more frequent reminder intervals more appealing without restricting user choice)*
2. **Non-Intrusive Corner Visual Feedback:**  
   Two color bars appear in the corner of the monitor based on real-time blink tracking:
   - **Green bar:** increases with healthy blinking behavior.
   - **Red bar:** increases when more frequent blinking is needed.

---

## Repository Structure

```text
EyeWise/
├── src/                        # Core runnable EyeWise applications
│   ├── eyewise_baseline_blink.py         # Baseline System (System A): EAR blink detection without nudges
│   ├── eyewise_corner_nudge.py # EyeWise System (System B): decoy intervals + corner feedback bars
│   └── eyewise_full.py              # Full GUI prototype with interval settings & optional Firebase sync
├── assets/                     # Icons, logo, and QR code images
├── evaluation/                 # EAR parameter tuning, annotation, and confusion matrix scripts
├── analysis/                   # Statistical analysis scripts (Friedman & Wilcoxon Signed-Rank tests)
├── references/                 # Publication & poster references
│   ├── EyeWise_DPSWS2024.pdf       # IPSJ DPSWS 2024 paper
│   └── EyeWise_DPSWS2024_Poster.jpg # IPSJ DPSWS 2024 poster
├── requirements.txt
├── .env.example
├── .gitignore
└── LICENSE
```

### Core Applications (`src/`)
- `src/eyewise_baseline_blink.py` — **Baseline System (System A):** Real-time Eye Aspect Ratio (EAR) blink detection (`EYE_AR_THRESH = 0.21`, `EYE_AR_CONSEC_FRAMES = 6`) without nudges.
- `src/eyewise_corner_nudge.py` — **EyeWise System (System B, Corner Feedback):** Blink detection with nudge-based interval selection and corner visual feedback bars.
- `src/eyewise_full.py` — **EyeWise Full Prototype:** Full GUI workflow with interval settings, corner bar animation, and optional Firebase Realtime Database logging.

### Evaluation & Analysis (`evaluation/`, `analysis/`)
- `evaluation/` — EAR parameter evaluation, blink annotation utilities, and confusion matrix scripts.
- `analysis/` — Statistical analysis scripts (`friedman_test.py`, `wilcoxon_signed_rank_test.py`) used for experiment evaluation.

### Reference Paper & Poster (`references/`)
- [`references/EyeWise_DPSWS2024.pdf`](references/EyeWise_DPSWS2024.pdf) — Full text of the IPSJ DPSWS 2024 paper.
- [`references/EyeWise_DPSWS2024_Poster.jpg`](references/EyeWise_DPSWS2024_Poster.jpg) — Conference poster summarizing the system architecture and results.

![EyeWise DPSWS 2024 Poster](references/EyeWise_DPSWS2024_Poster.jpg)

---

## Preliminary Evaluation Summary (DPSWS 2024)

- **Participants:** 11 laboratory participants (average age: 25.7 years).
- **Protocol:** Counterbalanced 3-minute sessions comparing Baseline (System A) and EyeWise (System B) against a standard reference rate of 15 blinks per minute.
- **Usability (SUS):** Average System Usability Scale score of **78.86** (above the 68.0 benchmark).
- **Blink Rate Comparison:** Wilcoxon Signed-Rank Test showed no statistically significant difference in blink counts between the baseline and EyeWise (`Statistic = 28.0000`, `p = 0.7002 > 0.05`), motivating future refinements to reminder timing, visibility, and adaptive feedback mechanisms.

---

## Setup & Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Download the Facial Landmark Model
EyeWise uses dlib's 68-point facial landmark predictor (`shape_predictor_68_face_landmarks.dat`), which is excluded from Git due to file size. Download and extract it into the project root:
- Official dlib model: `http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2`

```bash
wget http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
bzip2 -d shape_predictor_68_face_landmarks.dat.bz2
```

### 3. (Optional) Firebase Configuration
By default, `eyewise_corner_nudge.py` and `eyewise_full.py` run with an **in-memory local fallback** if no Firebase credentials are configured. To enable Firebase Realtime Database logging:
1. Copy `.env.example` to `.env` (or export the environment variables).
2. Set `EYEWISE_FIREBASE_CRED` to your Firebase Admin SDK JSON path and `EYEWISE_FIREBASE_DB_URL` to your Realtime Database URL.

### 4. Run
```bash
python src/eyewise_baseline_blink.py
# or
python src/eyewise_corner_nudge.py
# or
python src/eyewise_full.py
```

---

## Citation

If you use this codebase in your research, please cite:

```bibtex
@inproceedings{rasyid2024eyewise,
  title={EyeWise: A Nudge Theory-Based Approach to Enhancing Blink Behavior in Computer Users},
  author={Rasyid, Muhammad Furqan and Matsui, Tomokazu and Matsuda, Yuki and Suwa, Hirohiko and Yasumoto, Keiichi},
  booktitle={Proceedings of IPSJ DPSWS 2024},
  year={2024}
}
```

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
