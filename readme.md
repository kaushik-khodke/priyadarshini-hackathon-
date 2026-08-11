# 🏥 MyHealthChain
### *Autonomous Emergency Triage & Real-Time Hospital Command Infrastructure*

> **"Zero-Delay Triage. Intelligent Resource Optimization. Saving Lives in Real Time."**

---

![MyHealthChain Official Banner](./cover.png)

---

## 📌 What is MyHealthChain?

**MyHealthChain** (Stelix) is an enterprise-grade, mission-critical healthcare platform designed to automate emergency room patient triage, predict hospital capacity overload, and orchestrate critical medical resources across regional health networks in real time.

By unifying **4 role-specific portals** (Patient, Doctor, Pharmacist, and Hospital Command Center) with **XGBoost ML triage engines**, **4-Signal time-series capacity forecasting**, **multimodal Gemini strategic AI**, and **decentralized IPFS record storage**, MyHealthChain provides zero-delay emergency response infrastructure.

---

## ⚠️ The Problem

1. **Emergency Overcrowding & Triage Delays:** Traditional ER triage relies on manual human assessment, causing dangerous wait times for critical patients during high-volume surges.
2. **Fragmented Hospital Resource Visibility:** Hospital administrators lack real-time predictive visibility into bed occupancy, ventilator stocks, oxygen supplies, and medical staff loads.
3. **Siloed Patient Records & Delayed Access:** Emergency clinicians often lack immediate access to patient medical histories during critical bedside or ambulance intake.
4. **Uncoordinated Pharmacy Fulfillment:** Prescriptions written in emergency settings frequently face stock-outs or fulfillment delays due to manual inventory systems.

---

## 💡 The Solution

MyHealthChain resolves these challenges through a unified multi-portal ecosystem:
- **Instant ML Triage (XGBoost):** Classifies incoming patient vitals into 5 Emergency Severity Index (ESI) tiers in under 5 milliseconds.
- **Predictive Command Center:** 4-Signal time-series forecasting engine predicts +1h and +4h patient surge volumes to reallocate beds and staffing proactively.
- **Decentralized Record Access (IPFS + QR):** PIN-protected Smart Health Cards grant instant bedside access to encrypted patient medical records.
- **Integrated Pharmacy & Telephony:** Automated prescription routing, Stripe checkout integration, and WhatsApp/Voice AI assistants for patient follow-up.

---

## 🚀 Core Capabilities

| Feature | Description | Tech Stack |
| :--- | :--- | :--- |
| **ESI Triage ML** | Real-time ESI 1–5 priority prediction (RED to BLUE) | XGBoost, Scikit-Learn |
| **Resource Balancer** | Real-time tracking of ICU beds, ventilators, oxygen & blood stocks | Supabase PostgreSQL, WebSockets |
| **Surge Forecasting** | +1h and +4h patient inflow forecasting based on 4-signal algorithm | Custom ML, Pandas, NumPy |
| **Strategic AI Command**| Automated operational bottleneck reports & transfer advice | Google Gemini 2.0 Flash |
| **Decentralized Storage**| Encrypted patient record pinning with time-bound consent locks | Pinata IPFS Network |
| **Omnichannel Access** | WhatsApp shift alerts, PDF health dispatches & Voice AI telephony | Node.js Baileys API, Twilio, ElevenLabs |

---

## 🏛️ System Architecture

```
                  ┌─────────────────────────────────────────┐
                  │          MyHealthChain Ecosystem         │
                  └────────────────────┬────────────────────┘
                                       │
      ┌────────────────┬───────────────┴───────────────┬────────────────┐
      │                │                               │                │
┌─────▼──────┐  ┌──────▼──────┐                 ┌──────▼──────┐  ┌──────▼──────┐
│ 1. Patient │  │  2. Doctor  │                 │3. Pharmacist│  │ 4. Hospital │
│   Portal   │  │   Portal    │                 │   Portal    │  │Command Center│
└─────┬──────┘  └──────┬──────┘                 └──────┬──────┘  └──────┬──────┘
      │                │                               │                │
      └────────────────┼───────────────────────────────┴────────────────┘
                       │
       ┌───────────────┼────────────────┐
┌──────▼──────┐ ┌──────▼──────┐  ┌──────▼──────┐
│  WhatsApp   │ │  Voice AI   │  │Smart Health │
│  Gateway    │ │ (Telephony) │  │ Card (QR)   │
└─────────────┘ └─────────────┘  └─────────────┘
```

---

## 🔄 System Workflow

```
Patient Vitals / Symptoms
        ↓
XGBoost ML Classifier (ESI 1-5 Priority Prediction)
        ↓
Realtime Hospital Emergency Queue (Supabase WebSockets)
        ↓
Doctor Portal (Bedside Scan & Prescription Issue)
        ↓
Pharmacist Portal (Fulfillment & Stripe Checkout)
        ↓
Hospital Command Center (4-Signal Surge Forecasting & Gemini Strategy)
```

---

## 🌐 The Four Portals

1. 🩸 **Patient Portal:** Vitals tracking, Gemini document OCR scanning, prescription management, Stripe checkout, IPFS records, and granular doctor consent controls.
2. 🥼 **Doctor Portal:** Emergency patient queues sorted by urgency score, IPFS medical record decryption, digital prescription authoring, and Smart Health Card QR scanning.
3. 💊 **Pharmacist Portal:** Fulfillment queue, stock management, Pharmacist AI drug interaction checker, and order tracking.
4. 🏥 **Hospital Command Center:** ESI 1-5 emergency queue monitor, ICU/Trauma bed occupancy matrix, ventilator/oxygen/blood stock tracker, 4-Signal ML forecasting, and Gemini Strategic Command reports.

---

## ⚙️ Installation & Setup

### Automated Setup (One Command)
```bash
# On Linux / macOS:
./setup.sh

# On Windows PowerShell:
.\setup.ps1
```

### Manual Setup
```bash
# 1. Backend Setup
cd backend
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Frontend Setup
cd ../frontend
npm install
```

---

## 🏃 Running the Application

```bash
# Start all services:
./start.sh                    # Windows: .\start_all.ps1
```

* **Frontend App:** `http://localhost:5173`
* **FastAPI Backend:** `http://localhost:8000`
* **Interactive API Docs (Swagger):** `http://localhost:8000/docs`
* **System Health Check:** `http://localhost:8000/health`

---

## 🧪 Running Automated Tests

```bash
cd backend
pytest tests/ -v
```

All unit, integration, ML prediction, and fallback degradation tests execute synchronously.

---

## 📑 Documentation Links
* [Detailed Project Summary & Blueprint](file:///d:/hackathon/health%20care%20system/summary.md)
* [Baseline Audit Report](file:///d:/hackathon/health%20care%20system/docs/evaluation/BASELINE_AUDIT.md)
* [Final Evaluation Report](file:///d:/hackathon/health%20care%20system/docs/evaluation/FINAL_EVALUATION.md)
* [Hackathon Evaluation & Demo Walkthrough Guide](file:///d:/hackathon/health%20care%20system/docs/demo/HACKATHON_DEMO.md)
* [Architecture Decision Records (ADRs)](file:///d:/hackathon/health%20care%20system/docs/decisions/)
