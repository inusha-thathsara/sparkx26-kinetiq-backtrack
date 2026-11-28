# KinetiQ — Published Evidence, Citations & Supporting Data

Prepared for **SparkX '26 Round 01 Proposal (Team BackTrack)**  
Aligned with the **Credibility of Supporting Data (8 pts)** and **Relevance & Impact (25 pts)** rubric criteria.

---

## 1. Acute-to-Chronic Workload Ratio (ACWR > 1.5) & Overuse Injury Risk

- **Core Finding:** Rapid spikes in training load—specifically when the rolling 7-day **Acute Workload** exceeds 1.5× the 28-day **Chronic Workload** ($\text{ACWR} > 1.5$)—substantially elevate soft-tissue injury risk in the subsequent week (roughly 2× relative risk in cohort studies). Conversely, maintaining ACWR in the **"sweet spot" (0.8–1.3)** minimizes injury risk, while building a high chronic workload acts as a protective buffer.
- **Key Citations:**
  1. **Gabbett, T. J. (2016).** *"The training—injury prevention paradox: should athletes be training smarter and harder?"* *British Journal of Sports Medicine (BJSM)*, 50(5), 273–280.  
     - Establishes the ACWR framework, the `0.8–1.3` optimal load window, and the `> 1.5` danger zone.
  2. **Hulin, B. T., Gabbett, T. J., Lawson, D. W., Caputi, P., & Sampson, J. A. (2016).** *"The acute:chronic workload ratio predicts injury: high chronic workload may decrease injury risk in elite rugby league players."* *British Journal of Sports Medicine (BJSM)*, 50(4), 231–236.  
     - Empirical validation showing ACWR spikes approaching/exceeding `1.5` predict elevated subsequent-week injury rates.

---

## 2. Collegiate Track & Field Injury Epidemiology

- **Core Finding:** In collegiate track and field, lower-extremity soft-tissue and overuse injuries dominate time-loss diagnoses:
  - **Hamstring Strains:** The single most common injury in collegiate and elite sprinters, accounting for **25% to >33%** of all sprint injuries (and ~15%–30% of time-loss diagnoses), with high recurrence rates and longer time-loss on reinjury.
  - **Achilles Tendinopathy:** Major cumulative-load overuse burden among sprinters and hurdlers due to stiff synthetic/tartan track surfaces, starting-block work, and plyometrics.
  - **Medial Tibial Stress Syndrome (MTSS / Shin Splints):** One of the top entry-level overuse complaints during conditioning phases and abrupt training volume transitions.
  - **Primary Risk Factors:** Sudden spikes in running velocity/volume and incomplete rehabilitation from prior lower-extremity injury.
- **Key Sources:**
  - NCAA Injury Surveillance Program (ISP) track-and-field epidemiology studies (hip/thigh most frequently injured region in sprinters; high recurrence burden).
  - Peer-reviewed sprint & track-and-field injury epidemiology reviews indexed via PubMed / NIH (`PMC` / `MDPI` sports injury cohorts).

---

## 3. Athlete Self-Report Measures (ASRM) & Reporting Fatigue

- **Core Finding:** While subjective athlete self-reports are sensitive to training load, **longitudinal adherence declines sharply over time** due to **survey fatigue** and **perceived burden-to-value imbalance**—leading to drop-off or "pencil-whipping" (mindlessly selecting identical scores). Compliance is significantly higher when burden is kept **under 60 seconds** and when coaches actively review and act on the data ("closed-loop" feedback).
- **Design Implication for KinetiQ:** Justifies **Session Load Guard's** coach-logged `<60-second` squad workflow (zero daily athlete data-entry burden) paired with visible coach feedback.
- **Key Citations:**
  - **Saw, A. E., Main, L. C., & Gastin, P. B. (2015/2016).** *Monitoring the athlete training response: subjective self-reported measures trump commonly used objective measures* & ASRM implementation factors (*BJSM* / *Sports Medicine*).
  - **Duignan, C., et al. (2020).** Research on athlete self-report measure adherence, survey fatigue, and organizational buy-in in team sports.

---

## 4. Technical Validity of 2D Smartphone Pose Estimation (MediaPipe Pose)

- **Core Finding:** Markerless 2D/pseudo-3D pose estimation (MediaPipe Pose, 33 landmarks) demonstrates **good-to-excellent reliability** for spatiotemporal parameters (step frequency, stride time, stance time: **ICC = 0.75–0.90** against 3D optical systems like Vicon/OptiTrack) and sagittal-plane joint angles within **$\le 5^\circ\text{–}8^\circ$** under proper lateral framing.
- **Known Limitations & KinetiQ Mitigations:**
  - *30 fps motion blur & high-velocity lag:* KinetiQ recommends **60 fps** capture (standard on modern smartphones) and applies **SciPy Savitzky-Golay / Butterworth smoothing** to reduce landmark jitter.
  - *Perspective skew:* KinetiQ provides an **in-app lateral framing overlay** to keep the camera perpendicular to the sprint lane.
  - *Absolute depth absence:* KinetiQ focuses on **angle-based kinematics** (shin angle, knee drive, trunk lean, relative overstriding) and temporal **stride cadence** rather than uncalibrated absolute distances.

---

## 5. Sri Lankan Track & Field Context (Relevance & Reach)

- **Sri Lanka University Games (SLUG):**
  - Premier triennial inter-university multi-sport championship organized under the **UGC** and **Sri Lanka University Sports Association (SLUSA)**.
  - Encompasses **14–16 state universities** across Sri Lanka (including University of Moratuwa, University of Colombo, University of Sri Jayewardenepura, University of Peradeniya, University of Kelaniya, University of Ruhuna, University of Jaffna, Eastern University, Rajarata, Wayamba, Sabaragamuwa, Uva Wellassa, South Eastern, Vavuniya, etc.), drawing **hundreds to thousands of student-athletes** through internal/regional qualifiers.
- **Fragmented Results Ecosystem:**
  - Domestic results are scattered across **Sri Lanka Athletics (`sriathletics.lk`)** PDFs, **Ceylon Athletics (`ceylonathletics.com`)** downloadable result books, Run Results heat sheets, and individual host-university portals (e.g., EUSL, USJ) for SLUG—confirming the lack of a unified, verified longitudinal digital athlete portfolio.

---

## 6. Cost & Cloud Feasibility Benchmarks

- **Lab Optical Motion Capture & Force Plates:** $5,000–$50,000+ (Vicon/OptiTrack + force plates), inaccessible to Sri Lankan university/school squads.
- **Enterprise AMS / GPS Pods:** Catapult / GPS pod systems typically cost $3,000–$15,000+/yr per squad.
- **KinetiQ Baseline Pilot (< $120/month):**
  - Compressed 10–15s 60fps clips (~15–25 MB each) with a **30-day raw video lifecycle** keep cloud object storage minimal (~$5–$10/mo for 50–100 active athletes).
  - Lightweight CPU-based MediaPipe Pose + FastAPI + PostgreSQL + Gemini API structured-prompt calls fit comfortably within **<$120/month** for a multi-university pilot.
