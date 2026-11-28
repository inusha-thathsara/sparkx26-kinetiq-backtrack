# KinetiQ — AI Biomechanics, Session Load & Verified Athlete Passport

**SparkX '26 Inter-University Ideathon and Prototype Challenge**  
**Team:** BackTrack | **Institution:** University of Moratuwa (Faculty of Information Technology)

---

## Project Summary
Collegiate and grassroots track-and-field athletes in Sri Lanka train and compete without access to $5,000–$50,000+ biomechanics labs or structured load-monitoring systems. **KinetiQ** is a web-driven, mobile-first sports analytics platform for track athletics (100m–1500m) that pairs:
1. **Track Vision & Biomechanics Engine (*Form Check*):** 10–15 second smartphone side-view video evaluations using MediaPipe Pose (33 landmarks), OpenCV, and SciPy Savitzky-Golay filtering.
2. **Session Load & Injury-Risk Engine (*Load Guard*):** `<60-second` coach-logged squad sessions computing rolling 7d:28d ACWR (`> 1.5` risk threshold) fused with 14-day decayed gait flags.
3. **AI Coaching & Scouting Language Service:** Google Gemini API translating deterministic kinematic flags into concise corrective cues and scouting summaries.
4. **Verified Track Athlete Passport:** 3-tier PB verification (`Self-Reported → Coach-Verified → Organizer-Verified`) protected by a 2-layer privacy boundary.

---

## Team Information
- **Malawige Inusha Thathsara Gunasekarra** (Team Leader) — `inusha.thathsara@gmail.com`
- **Amanda Ariyawansa** — `amanda.uni.92@gmail.com`

---

## Repository Structure
```text
├── README.md
├── .env.example
├── docs/
│   └── submission_1/
│       ├── SparkX26submission_1_BackTrack.pdf   # Round 01 Proposal (5 pages)
│       └── proposal.html                        # Source HTML used to render PDF
├── evidence/
│   ├── published_evidence_and_citations.md      # Sports science & local athletics citations
│   └── primary_interview_guide.md               # Primary user interview & tally kit
└── simulations/
    ├── acwr_load_guard_sim.py                   # 42-day ACWR + gait-flag fusion simulation
    ├── acwr_readiness_chart.png                 # Generated ACWR readiness trajectory chart
    ├── acwr_simulation_results.csv              # Daily simulated squad load & ACWR dataset
    ├── acwr_summary.json                        # Peak ACWR & alert day counts
    ├── biomechanics_form_sim.py                 # 60fps Fresh vs. Fatigued sprint kinematics sim
    ├── biomechanics_form_chart.png              # Generated smoothing & kinematic comparison chart
    └── biomechanics_summary.json                # Extracted kinematic metrics & gait flags
```

---

## Setup & Run Instructions (Simulations)
Requires Python 3.10+ with `numpy`, `scipy`, `pandas`, and `matplotlib`:

```bash
pip install numpy scipy pandas matplotlib
python simulations/acwr_load_guard_sim.py
python simulations/biomechanics_form_sim.py
```

---

## Known Limitations (Round 01 Stage)
- Round 01 focuses on problem evidence, solution framing, and deterministic simulation validation.
- Full web application (`Next.js` + `FastAPI`) and live `MediaPipe Pose` video upload pipeline are scoped for Round 04 Prototype.
- 2D sagittal-plane smartphone kinematics assume perpendicular lateral framing and 60 fps capture to minimize motion blur.

---

## Credits & AI Disclosure
- **Open-Source Libraries & APIs:** Google MediaPipe Pose Landmarker, OpenCV, SciPy, NumPy, Pandas, Matplotlib, Next.js, FastAPI, Google Gemini API.
- **AI Tool Disclosure:** AI coding/writing assistants were used to help structure the proposal layout, format citations, and scaffold simulation scripts. All problem framing, domain logic, and architectural decisions were authored and verified by Team BackTrack.
