 <div align="center">

# 🍔 CAMPUS FUEL

### Pay students for certainty — not convenience.

<img src="https://readme-typing-svg.demolab.com?font=Inter&weight=600&size=20&pause=1000&color=FC8019&center=true&vCenter=true&width=750&lines=A+Demand+Intelligence+Layer+for+Campus+Food.;Coordinate+Intent.+Unlock+Pickup+Windows.;Built+with+Python%2C+Streamlit+%26+Swiggy+MCP.;Making+Campus+Food+Demand+More+Predictable." alt="Campus Fuel animated tagline" />

<br/>

[![Live Demo](https://img.shields.io/badge/🚀_LIVE_DEMO-Visit_Campus_Fuel-FC8019?style=for-the-badge)](https://campus-fuel.streamlit.app/)
[![GitHub](https://img.shields.io/badge/GITHUB-Repository-181717?style=for-the-badge&logo=github)](https://github.com/bitwise-arnesh/campus-fuel)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-Application-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)

<br/>

**A demand-intelligence and coordinated campus pickup platform.**

*Built for Swiggy Food for Thought 2.0*

</div>

---

## 💡 The Problem

Campus food delivery is not always a simple ordering problem.

Late-night access restrictions, hostel curfews, delivery-partner entry rules and fragmented student demand can make food fulfilment difficult.

Students often face a choice between waiting in queues, walking outside campus, relying on limited alternatives or skipping an order.

Meanwhile, restaurants and campus operations have limited visibility into how many students actually intend to order during a particular window.

**What if student demand could be visible before the orders are placed?**

## 🚀 The Solution — Campus Fuel

Campus Fuel introduces a demand-intelligence layer for dependable, authorised campus pickup.

Students register their intent for a published restaurant and pickup window. When the required participation threshold is reached, the window unlocks.

Each student then independently confirms and pays for their own Swiggy order.

**The fundamental principle:**

- No pooled payments.
- No paid orders before unlock.
- Individual student checkout.
- Authorised, staffed pickup points.
- QR/OTP-based handover.

The platform aims to turn fragmented student interest into measurable, coordinated demand.

---

## 📊 Campus Research & Validation

Campus Fuel incorporates primary student research to investigate the underlying problem and test the proposed commitment model.

<details>
<summary><b>📋 View student survey findings (December 2026)</b></summary>

**Survey methodology**

| Parameter | Details |
|:---|:---|
| Responses | 100 |
| Unique email IDs | 100 |
| Collection period | 10–16 December 2026 |
| Research type | Primary student survey |
| Response fields analysed | A–G |

### Key findings

| Finding | Result |
|:---|---:|
| Definitely willing to pre-commit | 30% |
| Maybe willing to pre-commit | 39% |
| Not sure | 16% |
| Prefer ordering on the spot | 15% |
| Experienced recent food-access struggles this week or earlier | 56% |
| Definitely interested in a ₹20 benefit | 41% |
| Maybe interested in a ₹20 benefit | 24% |

### Existing student workarounds

| Workaround | Responses |
|:---|---:|
| Waiting in a queue | 25 |
| Walking outside | 21 |
| Packaged snacks / stalls | 20 |
| Skipping food | 13 |
| Swiggy / Zomato | 10 |
| Tiffin / home food | 7 |
| No issue | 4 |

### What this means

The survey indicates that there is meaningful interest in pre-committing to coordinated food pickup, but willingness is not equivalent to actual paid orders.

The pilot must therefore measure intent-to-paid conversion rather than treating survey responses as guaranteed demand.

</details>

### Why this matters

Campus Fuel is designed around a measurable operational hypothesis:

**Committed student intent may help restaurants plan preparation and campus teams coordinate pickup capacity.**

That hypothesis needs to be validated through real pilot operations.

---

## ⚙️ How Campus Fuel Works

<div align="center">

```mermaid
flowchart TD
    A(["🎓 Student opens Campus Fuel"])
    B["Choose restaurant, items and pickup window"]
    C["Register pickup intent"]
    D["Demand counter accumulates participation"]
    E{"Required threshold N reached?"}
    F["Wait until cutoff"]
    G["🔓 Pickup window unlocks"]
    H["Notify participating students"]
    I["Individual student confirms order"]
    J["Student completes own payment"]
    K["Restaurant prepares and labels order"]
    L["Delivery to authorised staffed desk"]
    M["QR / OTP verification"]
    N(["✅ Pickup completed"])

    A --> B --> C --> D --> E
    E -- No --> F --> D
    E -- Yes --> G --> H --> I
    I --> J --> K --> L --> M --> N

    style A fill:#FC8019,color:#fff,stroke:#FC8019
    style G fill:#198754,color:#fff,stroke:#198754
    style N fill:#198754,color:#fff,stroke:#198754
```

</div>

### The five stages

| Stage | Description |
|:---|:---|
| 01. Choose | Select a restaurant, items, published pickup window and approved campus address. |
| 02. Register Intent | Save a local intent draft. No food order or payment is initiated. |
| 03. Unlock | Once N intents reach the cutoff, the window opens. |
| 04. Confirm & Order | Each student independently approves checkout and places an individual order. |
| 05. Collect | The authorised pickup desk verifies collection through QR/OTP. |

**Important:** N is a threshold of saved intent. It does not automatically place, charge or cancel an order.

### Exception handling

- **Threshold missed:** No special drop or reward activates. Normal ordering remains available.
- **Restaurant closed:** Pause new intents and communicate alternative windows.
- **Unsafe or unstaffed pickup point:** Pause the window until the operational issue is resolved.

---

## ✨ Platform Features

<table>
<tr>
<td width="50%" valign="top">

### 🎓 Student View

- Register pickup intent.
- View participation counters.
- Explore pickup windows.
- Follow the ordering workflow.

</td>
<td width="50%" valign="top">

### 📊 Operations Dashboard

- Monitor pickup windows.
- Control unlock workflows.
- Handle operational failures.
- Review demand and participation.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 📦 Handover Desk

- Dedicated collection interface.
- QR/OTP verification.
- Coordinated pickup workflow.
- Operational handover support.

</td>
<td width="50%" valign="top">

### 🍽️ Group Table — Dineout

- Restaurant discovery.
- Restaurant details.
- Reservation slot discovery.
- Group reservation workflow.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 📈 Economics Model

- Interactive economic assumptions.
- Adjustable model parameters.
- Reward scenarios.
- Unit economics exploration.

</td>
<td width="50%" valign="top">

### 🔌 Swiggy MCP Integration

- Food restaurant discovery.
- Menu retrieval.
- Cart management.
- Payment and order workflows.
- Order tracking.
- Dineout integration.

</td>
</tr>
</table>

---

## 🔌 Swiggy MCP Integration

Campus Fuel integrates with Swiggy's Model Context Protocol (MCP) to explore food-ordering and Dineout workflows.

The application supports two execution modes.

<div align="center">

```mermaid
flowchart TB
    A["Campus Fuel Application"]
    A --> B{"MCP Execution Mode"}

    B --> C["Demo Mode"]
    B --> D["Live Mode"]

    C --> E["Simulated MCP Responses"]
    D --> F["OAuth 2.1 + PKCE"]
    F --> G["Swiggy MCP Server"]

    E --> H["Application Workflows"]
    G --> H

    H --> I["Food Ordering"]
    H --> J["Dineout Reservations"]

    style A fill:#FC8019,color:#fff,stroke:#FC8019
    style C fill:#e8f1ff,color:#222,stroke:#4285F4
    style D fill:#fff0df,color:#222,stroke:#FC8019
```

</div>

### Demo Mode

- Simulated Swiggy responses.
- Demonstration of ordering workflows.
- Simulated Dineout interactions.
- No real transactions or reservations.

### Live Mode

- OAuth 2.1 Authorization Code Flow.
- Dynamic client registration.
- PKCE S256 verification.
- Access-token management.
- Refresh-token support.
- Streamable HTTP MCP communication.

### Food MCP workflow

```text
get_addresses
      ↓
search_restaurants
      ↓
get_restaurant_menu
      ↓
update_food_cart
      ↓
get_food_cart
      ↓
get_payment_options
      ↓
Student approval
      ↓
place_food_order
      ↓
track_food_order
```

### Dineout MCP workflow

```text
search_restaurants_dineout
      ↓
get_restaurant_details
      ↓
get_available_slots
      ↓
book_table
      ↓
get_booking_status
```

Dineout supports group reservations through a guest-count workflow. Paid prebook deals follow a separate cart and UPI payment flow.

**Commerce safeguards:** One restaurant per food cart, a ₹1,000 cart cap, individual student orders and human approval before checkout. Payment confirmation must be verified before treating an order as placed.

---

## 🏗️ System Architecture

The application follows a modular architecture separating presentation, business logic, authentication, MCP communication and persistence.

<div align="center">

```mermaid
flowchart TB
    subgraph UI["PRESENTATION LAYER"]
        A["Home.py"]
        B["Student View"]
        C["Operations Dashboard"]
        D["Handover Desk"]
        E["Group Table"]
        F["Economics"]
    end

    subgraph CORE["APPLICATION CORE"]
        G["Shared UI Components"]
        H["Business Logic"]
        I["MCP Client"]
        J["OAuth Authentication"]
        K["Database Layer"]
    end

    subgraph SERVICES["INTEGRATIONS"]
        L["Swiggy Food MCP"]
        M["Swiggy Dineout MCP"]
        N["OAuth Authorization Server"]
        O["Demo Data"]
    end

    subgraph STORAGE["PERSISTENCE"]
        P[("SQLite Database")]
        Q["Local Authentication Storage"]
    end

    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G

    G --> H
    H --> I
    H --> K
    I --> J
    I --> L
    I --> M
    I --> O
    J --> N
    J --> Q
    K --> P

    style UI fill:#fff4eb,stroke:#FC8019
    style CORE fill:#eef4ff,stroke:#4285F4
    style SERVICES fill:#f5f5f5,stroke:#888
    style STORAGE fill:#eaf7ef,stroke:#198754
```

</div>

---

## 💰 Business Model & Economics

Campus Fuel explores a partner-funded reward model designed to incentivise student commitment without introducing pooled payments.

### Proposed reward structure

| Scenario | Reward |
|:---|---:|
| Base pilot proposal | ₹10 |
| No-sponsor fallback | ₹5 |
| Higher reward sensitivity test | ₹20 |

The base ₹10 reward is proposed to be sponsor-funded. The ₹5 fallback is subject to pilot approval and budget availability.

Reward issuance and Swiggy Cash compatibility require Swiggy approval.

### Illustrative unit economics

The presentation uses the following assumptions:

| Parameter | Value |
|:---|---:|
| Student basket assumption | ₹350 |
| Contribution-margin proxy | 7.7% |
| Contribution per order | ₹26.95 |
| Variable cost per order | ₹5 |
| Illustrative incrementality | 55% |

At 55% incrementality and a partner-funded ₹10 reward:

| Paid orders | Illustrative contribution per drop |
|---:|---:|
| 16 | ₹157 |
| 24 | ₹236 |
| 32 | ₹314 |

These are scenario calculations, not observed results or forecasts. The margin proxy is an assumption, and actual intent-to-paid conversion and incrementality must be measured.

### Why partner funding matters

A restaurant or brand may have an incentive to sponsor a reward in exchange for more predictable preparation demand and a featured campus placement.

However, sponsor willingness has not been established through a binding commitment.

**The pilot must validate partner funding before booking sponsor revenue or launching an unfunded reward programme.**

---

## 🧪 Six-Week Pilot Strategy

The proposed pilot focuses on proving demand, safe handover and partner-funded value.

<div align="center">

```mermaid
flowchart LR
    A["W1<br/>Permission &<br/>Sponsor Test"]
    B["W2<br/>Prototype<br/>Validation"]
    C["W3–6<br/>Eight Live<br/>Pickup Drops"]
    D["Evaluate<br/>Pilot Gates"]
    E["Scale or<br/>Iterate"]

    A --> B --> C --> D --> E

    style A fill:#fff0df,stroke:#FC8019
    style B fill:#e8f1ff,stroke:#4285F4
    style C fill:#e8f5e9,stroke:#198754
    style D fill:#f4f4f4,stroke:#888
    style E fill:#fff0df,stroke:#FC8019
```

</div>

### Pilot phases

| Phase | Activities |
|:---|:---|
| Week 1 | Warden permissions, staffed pickup point and sponsor discussions. |
| Week 2 | Validate MCP ordering, payment and failure recovery. |
| Weeks 3–6 | Eight live drops and sequential threshold experiments. |

### Proposed threshold experiments

- N = 20
- N = 30
- N = 40
- Additional N = 60 paid-desk experiment

### Proposed success metrics

| Metric | Target |
|:---|---:|
| On-time handover | ≥95% |
| 14-day repeat usage | ≥30% |
| Safety | Zero unresolved safety breaches |
| Economics | Positive contribution after rewards and staffing |

These are pilot success criteria, not current achievements.

---

## 🛡️ Safety, Privacy & Operational Guardrails

Campus Fuel is designed around authorised pickup rather than unrestricted delivery access.

- Opt-in student participation.
- Minimum necessary data collection.
- Warden-approved pickup windows.
- Curfew-aware and hostel-specific scheduling.
- Staffed collection points.
- No hostel entry required for delivery partners.
- Sealed and labelled food packages.
- QR/OTP-based collection verification.
- Operational pause mechanisms for safety, food-quality and payment issues.

---

## 🛠️ Technology Stack

| Component | Technology |
|:---|:---|
| Programming Language | Python |
| Application Framework | Streamlit |
| MCP Integration | Model Context Protocol |
| Authentication | OAuth 2.1 + PKCE |
| HTTP Client | HTTPX |
| Database | SQLite |
| Data Processing | Pandas |
| Hosting | Streamlit Community Cloud |
| Version Control | Git & GitHub |

---

## 📂 Project Structure

```text
campus-fuel/
│
├── .streamlit/
│   └── config.toml
│
├── core/
│   ├── __init__.py
│   ├── auth.py                 # OAuth 2.1 + PKCE
│   ├── db.py                   # SQLite operations
│   ├── demo_data.py            # Simulated Swiggy data
│   ├── logic.py                # Business logic
│   ├── mcp_client.py           # MCP integration
│   └── ui.py                   # Shared UI components
│
├── data/
│   └── .gitkeep
│
├── pages/
│   ├── 1_Student_view.py
│   ├── 2_Ops_dashboard.py
│   ├── 3_Handover_desk.py
│   ├── 4_Group_table.py
│   └── 5_Economics.py
│
├── tests/
│   ├── live_client_check.py
│   ├── mock_swiggy_server.py
│   └── test_app.py
│
├── .gitignore
├── config.py
├── Home.py
├── requirements.txt
├── run.bat
├── run.sh
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/bitwise-arnesh/campus-fuel.git

cd campus-fuel
```

### 2. Create a virtual environment

**Windows**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Campus Fuel

```bash
streamlit run Home.py
```

Open the application:

```text
http://localhost:8501
```

---

## 🔐 Authentication & Deployment Security

Campus Fuel uses OAuth 2.1 with PKCE for its Swiggy MCP authentication workflow.

Security considerations:

- Tokens are stored outside version control.
- Authentication files are excluded using `.gitignore`.
- Secrets must never be committed to GitHub.
- OAuth state is validated during callback processing.
- Production deployments require the correct OAuth redirect URI.
- Public multi-user deployments require appropriate per-user token isolation.

**Never commit `data/swiggy_auth.json`, access tokens, refresh tokens or private credentials.**

---

## ☁️ Live Deployment

<div align="center">

<a href="https://campus-fuel.streamlit.app/">

<img src="https://img.shields.io/badge/OPEN_CAMPUS_FUEL-Launch_Application-FC8019?style=for-the-badge&logo=streamlit&logoColor=white" />

</a>

**[campus-fuel.streamlit.app](https://campus-fuel.streamlit.app/)**

</div>

| Configuration | Value |
|:---|:---|
| Hosting | Streamlit Community Cloud |
| Repository | `bitwise-arnesh/campus-fuel` |
| Branch | `main` |
| Entry point | `Home.py` |

---

## 🎯 Project Vision

Campus Fuel explores a repeatable model for coordinated food demand across permissioned campuses.

The initial focus is on solving campus pickup friction through demand visibility, individual ordering, authorised handover and operational coordination.

Potential expansion opportunities include:

1. Late-night campus food access.
2. Examination periods.
3. College festivals and hostel events.
4. Campus-specific restaurant discovery.
5. Group dining through Dineout.

The long-term opportunity is to build a reliable campus demand-intelligence and fulfilment layer that connects students, restaurants, delivery partners and campus operations.

---

## 👨‍💻 Author

<div align="center">

### Arnesh Bera

**Computer Science & Engineering | AI/ML & Backend Development**

[![GitHub](https://img.shields.io/badge/GitHub-bitwise--arnesh-181717?style=for-the-badge&logo=github)](https://github.com/bitwise-arnesh)

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/)

<br/>

**Built for Swiggy Food for Thought 2.0.**

### CAMPUS FUEL 🍔

*Pay students for certainty — not convenience.*

</div>

---

<div align="center">

⭐ **If you find this project interesting, consider starring the repository.**

</div>
