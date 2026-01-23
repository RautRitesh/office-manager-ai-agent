# 🏢 OfficeOps: The Autonomous AI Office Manager

![License](https://img.shields.io/badge/license-MIT-blue) ![Status](https://img.shields.io/badge/status-Hackathon_MVP-success) ![Stack](https://img.shields.io/badge/tech-Django_|_LangGraph_|_Circle_USDC-purple)

> **Build the next generation of agentic commerce.**
> OfficeOps is a fully autonomous AI agent that manages physical inventory of offices or organization, negotiates with vendors, detects payment scams (Bait & Switch), and executes on-chain settlements using Circle USDC.

---

## 🏆 Hackathon Track Alignment

We are submitting primarily for:

### 🤖 **Best Trustless AI Agent**
* **Why:** We built a trust-minimized agent that doesn't just "spend money"—it **audits** requests. It incorporates **Identity** (Vendor Reputation), **Policies** (Financial Config/Weekly Budgets), and **Guardrails** (Bait-and-Switch protection before signing transactions).

### 🛒 **Best Autonomous Commerce Application**
* **Why:** A complete "Buyer AI" application. It scans a database of inventory (simulating IoT sensors), autonomously sources quotes, selects the best vendor based on price/reputation, and settles value on-chain without human intervention.

---

## 🚀 Key Features

### 1. 🧠 Agentic Decision Making (LangGraph)
Unlike simple scripts, OfficeOps uses a state-machine architecture (Scanner → Sourcer → Executor). It maintains context across steps, allowing it to:
* **Reason** about vendor reputation vs. price.
* **Reject** quotes that exceed defined budgets.
* **Retry** or skip cycles if no valid vendors are found.

### 2. 🛡️ "Trustless" Invoice Auditing
The killer feature. Before sending any USDC, the agent performs a **Cryptographic Audit**:
1. **Quote Phase:** Agent locks in a price quote from a vendor.
2. **Invoice Phase:** Before payment, it requests the final invoice.
3. **Audit:** It compares the `Final Invoice` vs. `Initial Quote`.
   * *Scenario:* If a vendor tries a **"Bait & Switch"** (increasing price by > $0.05), the agent **BLOCKS** the transaction, **BLACKLISTS** the vendor, and raises a dispute.

### 3. 💳 Circle Programmable Wallets & USDC
* **Native Settlement:** All payments are executed on-chain using USDC.
* **Security:** Entity Secrets are encrypted locally using RSA-OAEP before being transmitted to Circle's API.
* **Resilience:** Handles `402 Payment Required` logic and Circle API errors (e.g., "Insufficient Funds") gracefully, logging them for the user.

### 4. 💰 Financial Guardrails (Treasury Logic)
A human admin sets the rules, and the AI obeys:
* **Max Transaction Limit:** "Never spend more than $50 in one go."
* **Weekly Budget:** "Stop purchasing if we hit $500/week."
* **Emergency Stop:** Master "Agent Active" switch in the dashboard.

---

## 🏗️ Architecture

The system is built on **Django** (backend/UI) and **LangGraph** (Agent Logic).
```mermaid
graph TD
    A[Start] --> B(🔍 Scanner Node)
    B -->|Low Stock Found| C(🧠 Sourcer Node)
    B -->|Inventory OK| Z[End]
    
    C -->|Fetch Quotes| D{LLM Decision}
    D -->|Select Vendor| E(🧾 Executor Node)
    D -->|No Valid Quotes| Z
    
    E --> F{Invoice Audit}
    F -->|Mismatch Detected| G[🛑 BLOCK & BLACKLIST]
    F -->|Verified| H[💸 Pay via Circle USDC]
    
    H --> I[Update Inventory & Log Tx]
    I --> Z
    G --> Z
```

---

## 🛠️ Technology Stack

* **Settlement Layer:** Circle Programmable Wallets (USDC)
* **Agent Framework:** LangChain / LangGraph
* **Reasoning Engine:** Groq (Llama 3 / Mixtral) [Swappable for Gemini]
* **Backend:** Django 6.0 (Python)
* **Database:** SQLite (Inventory & Transaction Ledger)
* **Frontend:** TailwindCSS + FontAwesome

---

## 💻 Installation & Setup

### Prerequisites
* Python 3.10+
* Circle Developer Account (API Key & Entity Secret)
* Groq API Key

### 1. Clone the Repository
```bash
git clone https://github.com/rautritesh/office-manager-ai-agent.git
cd office-manager-ai-agent
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
Create a `.env` file in the root directory:
```ini
# Circle Payment Infrastructure
CIRCLE_API_KEY=your_circle_api_key
CIRCLE_ENTITY_SECRET=your_hex_entity_secret
CIRCLE_WALLET_ID=your_wallet_id
USDC_TOKEN_ID=your_usdc_token_id

# AI Model
GROQ_API_KEY=your_groq_api_key

# Django Security
SECRET_KEY=django-insecure-key
DEBUG=True
```

### 4. Run Migrations & Start Server
```bash
python manage.py migrate
python manage.py runserver
```

### 5. Start the AI Agent (Daemon Mode)
Open a new terminal to run the autonomous loop:
```bash
python manage.py start_daemon
```

---

## 🖥️ Usage Guide

### The Dashboard (`http://127.0.0.1:8000`)
1. **Inventory Status:** View live stock levels. Manually adjust "Reorder Thresholds" to trigger the agent.
2. **Financial Config:** Set your Weekly Budget and Max Transaction Limit.
3. **Live Feed:** Watch the agent "Think", "Shop", and "Pay" in real-time.
4. **Disputes:** Click on any `DISPUTED` transaction to see why the agent blocked it (e.g., "Price Mismatch! Quoted: $2.50, Invoiced: $12.00").

### Simulation Tools
* **Trigger Restock:** Manually lower an item's quantity in the dashboard to `< Threshold`. The agent will wake up within 60 seconds (daemon loop) and buy more.
* **Simulate Scam:** The tool `fetch_vendor_invoice` has a random 10% chance to simulate a price hike. Watch the dashboard to see the Agent catch it!

---

## 🔮 Future Roadmap

* **Multi-Chain Support:** Use Circle Cross-Chain Transfer Protocol (CCTP) to source cheapest USDC liquidity.
* **Physical Proof:** Integrate Gemini Vision to analyze photos of delivered goods before releasing escrow.
* **DAO Governance:** Allow a group of humans to vote on the "Weekly Budget" on-chain.
* **Enhanced Identity Layer:** Implement on-chain vendor reputation scoring using attestations and historical transaction data.
* **Real-time IoT Integration:** Connect physical sensors (weight scales, RFID readers) for automatic inventory tracking.
* **Multi-Vendor Auctions:** Enable reverse auctions where vendors compete in real-time for procurement contracts.

---

## 🎯 Why OfficeOps Stands Out

### Trustless by Design
This isn't just automation—it's **adversarial automation**. OfficeOps assumes vendors might be malicious and protects itself accordingly. The agent doesn't trust; it verifies.

### Real Business Value
Every feature maps to a real pain point in procurement:
- **Bait & Switch Protection** → Prevents invoice fraud
- **Reputation Scoring** → Rewards reliable vendors
- **Budget Guardrails** → Prevents runaway spending
- **On-chain Settlement** → Eliminates payment delays and disputes

### Extensible Architecture
The LangGraph state machine makes it trivial to add new nodes (e.g., "Quality Inspector" that uses Vision AI, "Negotiator" that counter-offers).

---

## 📄 License

MIT License. Built for the Circle "Agentic Commerce" Hackathon 2025.

---

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

---

## 📧 Contact

Built with ❤️ by the OfficeOps Team
- **GitHub:** [@rautritesh](https://github.com/rautritesh)
- **Project Link:** [office-manager-ai-agent](https://github.com/rautritesh/office-manager-ai-agent)

---

## 🙏 Acknowledgments

* Circle for providing the programmable wallet infrastructure
* LangChain team for the agentic framework
* Groq for fast LLM inference
* The open-source community for inspiration and tools