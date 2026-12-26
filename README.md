<div align="center">

# 🛰️ Satellite Crossmatching System

### Satellite Identification Using Orbital Propagation & Astronomical Observations

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Skyfield](https://img.shields.io/badge/Skyfield-Orbital%20Mechanics-6C63FF?style=for-the-badge)
![SGP4](https://img.shields.io/badge/SGP4-Orbit%20Propagation-orange?style=for-the-badge)
![Tkinter](https://img.shields.io/badge/Tkinter-GUI-009688?style=for-the-badge)
![Domain](https://img.shields.io/badge/Domain-Space%20Technology-0B3D91?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Implemented-success?style=for-the-badge)

**Observe • Predict • Crossmatch • Identify**

</div>

---

## 🌌 Project Overview

The **Satellite Crossmatching System** is a Python-based astronomical
application designed to identify satellites by comparing observed
celestial coordinates with predicted satellite positions derived
from Two-Line Element (TLE) orbital data.

The system combines orbital mechanics, SGP4 propagation,
spherical geometry, and Root Mean Square (RMS) error analysis
to determine the most probable satellite corresponding to
three time-stamped astronomical observations.

An interactive graphical user interface allows users to enter
observer information, observation timestamps, and celestial
coordinates, and receive ranked satellite matches.

---

## 🎯 Project Objectives

- Identify satellites from astronomical observation data.
- Predict satellite positions using TLE orbital parameters.
- Reduce computational overhead through candidate shortlisting.
- Compare observed and predicted celestial coordinates.
- Rank satellite candidates using RMS angular error.
- Evaluate match reliability through configurable thresholds.
- Provide an accessible graphical interface for satellite analysis.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🛰️ Satellite Identification | Identifies probable satellites from three observation frames. |
| 🌍 Observer-Based Prediction | Uses observer latitude, longitude, and elevation. |
| 📡 TLE Catalog Processing | Supports named and unnamed satellite TLE records. |
| 🚀 SGP4 Propagation | Predicts satellite positions at specified observation times. |
| 🔍 Candidate Shortlisting | Filters satellites using a 10° angular separation window. |
| 📐 Angular Separation | Calculates spherical distance between celestial coordinates. |
| 📊 RMS Error Analysis | Evaluates matching accuracy across three observations. |
| 🏆 Top 10 Matches | Displays the best satellite candidates ranked by RMS error. |
| 🛡️ Reliability Assessment | Provides configurable RMS confidence thresholds. |
| 🌅 Horizon Detection | Flags satellites below or near the observer's horizon. |
| 🖥️ Interactive GUI | Provides a user-friendly Tkinter desktop application. |
| ⚡ Optimized Processing | Reuses Frame 2 predictions to avoid redundant calculations. |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Satellite Crossmatching System] --> B[Observer Information]
    A --> C[Observation Data]
    A --> D[TLE Satellite Catalog]

    B --> E[Orbital Propagation Engine]
    C --> E
    D --> E

    E --> F[SGP4 Position Prediction]
    F --> G[Frame 2 Candidate Shortlisting]
    G --> H[Frame 1 and Frame 3 Prediction]
    H --> I[Angular Separation Calculation]
    I --> J[RMS Error Analysis]
    J --> K[Satellite Ranking]
    K --> L[Confidence Assessment]
    L --> M[Top 10 Satellite Matches]

    style A fill:#0B3D91,color:#fff
    style E fill:#6C63FF,color:#fff
    style J fill:#E67E22,color:#fff
    style M fill:#198754,color:#fff
```

---

## ⚙️ How It Works

### 1. TLE Catalog Processing

The system loads satellite orbital information from `catalog.tle`.

It supports:

- Three-line records containing satellite names and TLE data.
- Two-line records containing orbital data without satellite names.
- NORAD identifiers for unnamed satellites.

### 2. Observer Configuration

The observer's geographical location is defined using:

- Latitude
- Longitude
- Elevation above sea level
- Observation date and time

The WGS84 geographical model is used to establish the
observer's position.

### 3. Satellite Position Prediction

The Skyfield library and SGP4 orbital propagation model
calculate satellite positions at the specified observation times.

The system computes:

- Right Ascension (RA)
- Declination (Dec)
- Altitude
- Azimuth

### 4. Candidate Shortlisting

Instead of performing three-frame predictions for every
satellite in the catalog, the system initially evaluates
all satellites using the second observation frame.

Satellites within a default angular separation window of
10° are shortlisted for further analysis.

### 5. Multi-Frame Crossmatching

The shortlisted satellites are propagated to the first
and third observation timestamps.

Their predicted coordinates are compared with the observed
coordinates across all three frames.

### 6. RMS Error Calculation

The system calculates the Root Mean Square angular error
for each shortlisted satellite.

A lower RMS error indicates a closer match between the
observed and predicted satellite positions.

### 7. Ranking and Reliability Assessment

Satellite candidates are sorted in ascending order of RMS error.

The application displays the top 10 matches, together with
altitude information, reliability indicators, and horizon warnings.

---

## 📐 Mathematical Foundation

### Angular Separation

The angular distance between two celestial positions is
calculated using the spherical law of cosines.

$$
\theta = \cos^{-1}
\left(
\sin\delta_1\sin\delta_2 +
\cos\delta_1\cos\delta_2\cos(\alpha_1-\alpha_2)
\right)
$$

Where:

| Symbol | Description |
|---|---|
| α₁ | Observed Right Ascension |
| α₂ | Predicted Right Ascension |
| δ₁ | Observed Declination |
| δ₂ | Predicted Declination |
| θ | Angular separation |

### Root Mean Square Error

$$
RMS = \sqrt{\frac{e_1^2+e_2^2+e_3^2}{3}}
$$

Where:

- **e₁** — Angular error for Frame 1
- **e₂** — Angular error for Frame 2
- **e₃** — Angular error for Frame 3

The satellite with the lowest RMS error is considered
the best candidate among the shortlisted satellites.

---

## ⚡ Computational Optimization

A conventional three-frame matching approach requires
approximately three orbital propagations for every satellite.

This system uses a two-stage approach:

1. Evaluate the complete catalog using Frame 2.
2. Evaluate Frames 1 and 3 only for shortlisted satellites.
3. Reuse the previously calculated Frame 2 prediction.

| Approach | Number of Orbital Propagations |
|---|---|
| Conventional Approach | 3N |
| Optimized Approach | N + 2K |

Where:

- **N** = Total number of satellites in the catalog.
- **K** = Number of shortlisted satellite candidates.

When K is significantly smaller than N, this approach
reduces unnecessary orbital propagation calculations.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Skyfield | Astronomical computations |
| SGP4 | Satellite orbital propagation |
| Tkinter | Graphical user interface |
| TLE | Satellite orbital data representation |
| WGS84 | Observer geographical positioning |
| Math | Spherical geometry and RMS calculations |
| Datetime | Observation timestamp processing |
| Git & GitHub | Version control |

---

## 📂 Project Structure

```text
Satellite-Crossmatching-System/
│
├── main.py
│   └── Graphical user interface and result visualization
│
├── crossmatch.py
│   └── Orbital propagation and satellite matching engine
│
├── catalog.tle
│   └── Satellite orbital element catalog
│
└── README.md
    └── Project documentation
```

---

## 🧩 Core Modules

### `main.py` — Application Interface

Responsible for:

- Observer information input
- Observation date and time input
- Three-frame RA/Dec input
- Configurable RMS confidence threshold
- Crossmatching execution
- Ranked result visualization
- Error handling and warning indicators

### `crossmatch.py` — Computational Engine

| Function | Responsibility |
|---|---|
| `load_catalog()` | Parses satellite TLE records. |
| `predict_radec()` | Predicts satellite RA and Dec. |
| `predict_radec_altaz()` | Computes celestial and horizontal coordinates. |
| `angular_separation()` | Calculates spherical angular distance. |
| `shortlist_by_frame2()` | Filters potential satellite candidates. |
| `predict_remaining_frames()` | Predicts positions for Frames 1 and 3. |
| `calculate_rms()` | Calculates multi-frame RMS error. |
| `find_best_match()` | Ranks satellite candidates. |
| `crossmatch()` | Executes the complete matching pipeline. |

### `catalog.tle` — Orbital Database

Contains Two-Line Element records used to represent
satellite orbital parameters for SGP4 propagation.

---

## 🚀 Getting Started

### Prerequisites

- Python 3
- pip package manager
- Tkinter
- Skyfield

### Step 1: Clone the Repository

```bash
git clone https://github.com/Lakshyabhatt/DRDO-Phase-2.git
```

### Step 2: Navigate to the Project Directory

```bash
cd DRDO-Phase-2
```

### Step 3: Install Dependencies

```bash
pip install skyfield
```

Tkinter is generally included with standard Windows Python
installations.

For Ubuntu/Debian systems, if required:

```bash
sudo apt install python3-tk
```

### Step 4: Launch the Application

```bash
python main.py
```

Ensure that `catalog.tle` is present in the working directory.

---

## 🖥️ Application Usage

### Observer Information

| Input | Unit |
|---|---|
| Latitude | Degrees |
| Longitude | Degrees |
| Elevation | Meters |
| Observation Date | YYYY-MM-DD |
| RMS Confidence Threshold | Degrees |

### Observation Frames

Enter three astronomical observations containing:

| Frame | Time | Right Ascension | Declination |
|---|---|---|---|
| Frame 1 | HH:MM:SS | Degrees | Degrees |
| Frame 2 | HH:MM:SS | Degrees | Degrees |
| Frame 3 | HH:MM:SS | Degrees | Degrees |

> **Important:** The current implementation assumes observation
> timestamps are provided in Indian Standard Time (IST) and
> automatically converts them to UTC for orbital propagation.

Click the **Crossmatch** button to execute satellite identification.

---

## 📊 Output and Results

The application provides:

- Total satellites available in the catalog.
- Number of shortlisted satellite candidates.
- Best RMS angular error.
- Match reliability assessment.
- Top 10 ranked satellite matches.
- Satellite names or NORAD identifiers.
- Satellite altitude at the second observation frame.
- Horizon-related warning indicators.

---

## 🌟 Acknowledgements

- Skyfield — Astronomical computation library.
- SGP4 — Satellite orbital propagation model.
- Python — Application development ecosystem.
- WGS84 — Geographical reference system.
- The open-source aerospace and astronomy community.

---

<div align="center">

### 🛰️ Connecting Ground-Based Observations with Orbital Intelligence

**Orbital Mechanics × Astronomical Computing × Space Technology**

⭐ If you find this project interesting, consider starring the repository!

![Made with Python](https://img.shields.io/badge/Made%20with-Python-blue?style=for-the-badge&logo=python)
![Space Technology](https://img.shields.io/badge/Built%20for-Space%20Technology-black?style=for-the-badge)

</div>
