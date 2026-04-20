To make this **README.md** look professional and clean for your project submission, I have added proper Markdown spacing, syntax highlighting, and clear section dividers.

---

# Packet Drop Simulator using SDN (POX + Mininet)

## 📌 Project Overview
This project implements a **Software-Defined Networking (SDN)** based Packet Drop Simulator. By separating the **Control Plane** (POX) from the **Data Plane** (Mininet), the system applies a centralized security policy to isolate specific network nodes.

The simulator inspects incoming IPv4 traffic and dynamically decides whether to install a forwarding rule in the switch or drop the packet based on a predefined **"Strict Drop Policy."**

---

## 🛠️ Tech Stack
* **Emulator:** Mininet (Python 3.12 / WSL2)
* **SDN Controller:** POX (Python 3)
* **Southbound Protocol:** OpenFlow v1.0
* **Switch:** Open vSwitch (OVS)

---

## 📂 Project Structure
```text
.
├── controller.py      # POX Controller logic with IP filtering
├── topology.py        # Custom 3-host, 1-switch Mininet topology
└── scripts/
    └── run.sh         # Automation script to launch the simulator
```

---

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone <your-repo-link>
cd "SDN mini project"
```

### 2. Install Dependencies
Ensure you have Mininet and POX installed on your Linux/WSL2 environment.
```bash
sudo apt-get install mininet
git clone https://github.com/noxrepo/pox
```

### 3. Link the Controller
Link the project controller to the POX directory so it can be recognized as a module:
```bash
ln -sf $(pwd)/controller.py ~/pox/pox/misc/packet_drop.py
```

---

## 💻 Usage

### 1. Start the POX Controller
Open a terminal and launch the controller with the custom drop logic:
```bash
cd ~/pox
./pox.py log.level --DEBUG openflow.of_01 misc.packet_drop
```

### 2. Launch the Mininet Topology
In a **second terminal**, create the network:
```bash
sudo mn --custom topology.py --topo simpletopo --controller=remote,ip=127.0.0.1,port=6633
```

### 3. Verification
Inside the Mininet CLI, run these commands to verify the policy:
```bash
# Test full network reachability
mininet> pingall

# Test specific host connectivity
mininet> h1 ping h3     # Expected: Success (0% Loss)
mininet> h2 ping h3     # Expected: Fail (100% Loss)

# View the Switch Flow Table
mininet> sh ovs-ofctl dump-flows s1
```

---

## 📊 Experimental Results

| Metric | Result | Technical Reason |
| :--- | :--- | :--- |
| **h1 ↔ h3 Connectivity** | **Success** | Neither IP matches `BLOCKED_IP`; Flow rule installed. |
| **h2 Connectivity** | **Isolated** | Matches `BLOCKED_IP`; Controller rejects Packet-In. |
| **Packet Loss for h2** | **100%** | Switch has no flow entry; default drop applied. |
| **Control Plane Latency** | **Higher on first ping** | Time required for Packet-In / Flow-Mod negotiation. |

---

## 🛡️ Security Policy
The simulator is configured to block all traffic involving **10.0.0.2**. 

The controller monitors every new flow and terminates the processing function if the source or destination IP matches the restricted address. This prevents the switch from ever receiving forwarding instructions for that node, effectively dropping the packets at the ingress port.