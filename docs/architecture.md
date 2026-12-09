# Architecture

CoMap-Fusion v1.0 (E011 RC1) is the existing frozen RadioFusion engine under its new name.

```mermaid
flowchart TD
 T[Training logs only] --> RM[Radio fingerprint database]
 T --> NM[Learned walkability map]
 T --> MM[Magnetic sequence map]
 S[Wi-Fi BLE GNSS STEP AHRS MAGN PRES] --> P[0.5 s timeline and trailing sensor windows]
 P --> A{Accepted absolute fix?}
 RM --> W[WKNN candidates]
 P --> W
 W --> A
 A -->|Yes| F[Inverse-variance fusion and floor vote]
 NM --> C[Confidence-weighted nearest-node correction]
 F --> C
 A -->|No, after initial fix| D[Calibrated PDR and pressure floor estimate]
 NM --> D
 D --> M[Magnetic DTW correction]
 MM --> M
 C --> O[Position floor mode and map confidence at 2 Hz]
 M --> O
 A -->|No initial fix| U[Uninitialized]
```

## Sensor inputs

| Sensor | Active role |
|---|---|
| Wi-Fi | Primary WKNN radio fingerprint |
| BLE | Secondary WKNN fingerprint |
| GNSS | Accepted absolute position |
| STEP | Step-triggered fallback displacement |
| AHRS | Fallback orientation |
| MAGN | Fallback magnetic sequence matching |
| PRES | Relative floor changes during fallback |
| ACCE, GYRO, MAGU, GNSR | Extracted supporting features; not independent updates in the frozen engine |
| Sound, light | Not used in v1.0 |

Wi-Fi uses Euclidean WKNN, BLE uses cosine WKNN. Five-second trailing RSSI windows and 2 Hz output. Up to 15 neighbors for floor scores; position uses the selected floor among the nearest five neighbors. GNSS accepted for reported accuracy strictly between 0 and 100 m.

## Mathematical formulation

For sensor i, availability a_i is 0 or 1 and variance v_i is estimated from fingerprint neighbor spread or reported GNSS accuracy.

```math
w_i = \frac{a_i/v_i}{\sum_j a_j/v_j},\qquad \hat{p}_{radio}=\sum_i w_i p_i
```

The floor vote uses radio floor probabilities weighted by inverse variance. If only GNSS is accepted, the previous floor is retained.

Normal map correction uses the nearest same-floor navigation node p_map at distance d in metres. N counts radio training samples within 3 m of that node.

```math
C_{map}=(0.25+0.75\min(N/8,1))\exp(-d^2/8)
```

```math
\hat{p}=\hat{p}_{radio}+0.35 C_{map}\,\mathbf{1}_{d<5}(p_{map}-\hat{p}_{radio})
```

Fallback uses the last accepted fix, steps, prior-radio heading/stride calibration, 0.4 hPa per floor, soft nearest-node correction and banded DTW every 4 s. The magnetic sequence spans 12 s with four observations spaced 4 s apart.

```math
p_k=p_{k-1}+L_k n_k[\sin(\theta_k),\cos(\theta_k)]^T
```

No strict graph-edge constraint. No independent EKF, UKF, particle filter or deep learning baseline implementations are included. Map confidence is heuristic, not probability coverage. See the [actual source](../src/comap_fusion.py) for exact parameters and gating.
