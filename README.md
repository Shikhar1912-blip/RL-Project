# Traffic Signal Control with Reinforcement Learning

## 📚 Academic Project - Phased Implementation

This project implements a Reinforcement Learning (RL) based traffic signal controller using SUMO (Simulation of Urban MObility) and Python, structured in academic phases for learning.

---

## 🎯 Project Overview

**Goal:** Learn RL concepts by building a traffic signal controller that optimizes traffic flow at a 4-way intersection.

**Approach:** Phased development from simple baseline to RL-based control.

---

## 📁 Project Structure

```
RL/
├── sumo_files/              # SUMO configuration files
│   ├── intersection.nod.xml  # Node definitions
│   ├── intersection.edg.xml  # Edge definitions
│   ├── intersection.con.xml  # Connection definitions
│   ├── intersection.net.xml  # Generated network (built)
│   ├── traffic.rou.xml       # Generated routes
│   └── config.sumocfg        # SUMO configuration
├── src/                      # Source code
│   ├── generate_routes.py    # Route generation script
│   ├── phase1_baseline.py    # Phase 1: Fixed-time controller
│   └── phase2_rl_environment.py  # Phase 2: RL environment
├── data/                     # Output metrics (CSV files)
├── build_network.py          # Network builder script
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

---

## 🚀 Setup Instructions

### Prerequisites

1. **SUMO** - Traffic simulation software
   - Windows: Download from https://sumo.dlr.de/docs/Downloads.php
   - Linux: `sudo apt-get install sumo sumo-tools sumo-doc`
   - Mac: `brew install sumo`
   - **Important:** Add SUMO to PATH

2. **Python 3.8+**

### Installation

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Build SUMO network
python build_network.py

# 3. Generate traffic routes
python src/generate_routes.py
```

---

## 📖 Phase Descriptions

### **PHASE 1: Fixed-Time Baseline** (Week 1)

**Purpose:** Establish baseline performance using traditional fixed-time control.

**What it does:**
- Controls traffic lights with fixed durations
- North-South green: 30 seconds
- East-West green: 30 seconds
- Collects metrics: waiting time, queue length, throughput

**Why fixed-time?**
- Simple and predictable
- Commonly used in real intersections
- Provides baseline for comparing RL improvements
- Does NOT adapt to traffic conditions

**Run it:**
```bash
python src/phase1_baseline.py
```

**Output:** CSV file in `data/` with metrics.

**Key Learning:**
- How traffic signals work
- What metrics matter (waiting time, queue, throughput)
- Limitations of non-adaptive control

---

### **PHASE 2: RL Environment Structure** (Week 2)

**Purpose:** Convert problem to RL format WITHOUT implementing learning.

**RL Concepts Implemented:**

1. **STATE** - What the agent observes
   - Vehicle counts in N, S, E, W lanes
   - Discretized: [0-5, 6-10, 11-15, 16+] → [0, 1, 2, 3]
   
2. **ACTION** - What the agent can do
   - Action 0: North-South green
   - Action 1: East-West green
   
3. **REWARD** - Performance feedback
   - Reward = -(waiting_time + queue_length)
   - Negative = penalty for poor performance
   - Goal: Minimize waiting and congestion
   
4. **EPISODE** - One complete simulation run
   - Starts at t=0, ends when simulation completes
   
5. **STEP** - One decision interval
   - Agent decides every 10 seconds
   - Environment updates and returns reward

**Decision Strategy:**
- **RULE-BASED** (not learning!)
- Simple heuristic: "Give green to direction with more vehicles"
- If (N+S) > (E+W) → NS green, else EW green

**Run it:**
```bash
python src/phase2_rl_environment.py
```

**Output:** CSV file in `data/` with step-by-step rewards.

**Key Learning:**
- RL problem formulation
- State-action-reward structure
- How RL agents interact with environments
- Difference between rule-based and learning-based

---

## 📊 Metrics Explained

### 1. **Total Waiting Time**
- Sum of all vehicles' accumulated waiting time (seconds)
- Calculated: Time spent with speed < 0.1 m/s
- **Why:** Directly measures driver delay and frustration

### 2. **Queue Length**
- Number of stopped/nearly-stopped vehicles
- Calculated: Count of vehicles with speed < 0.1 m/s
- **Why:** Indicates congestion level and intersection capacity

### 3. **Throughput**
- Total vehicles that completed their trip (vehicles/hour)
- Calculated: Count of arrived vehicles
- **Why:** Measures traffic flow efficiency

---

## 🎓 Academic Concepts

### Why Start with Fixed-Time?

Fixed-time controllers are:
- **Simple:** Easy to understand and implement
- **Predictable:** Same timing every cycle
- **Real-world:** Used in many actual intersections
- **Baseline:** Helps measure RL improvement

**Limitation:** Cannot adapt to changing traffic patterns.

### Why Use RL?

Reinforcement Learning can:
- **Adapt:** Respond to real-time traffic conditions
- **Learn:** Improve over time through experience
- **Optimize:** Find better strategies than fixed rules
- **Generalize:** Handle unexpected traffic patterns

### Why Delay Learning to Week 3?

1. **Separation of Concerns:** Environment design ≠ Learning algorithm
2. **Debugging:** Easier to test environment before adding learning complexity
3. **Understanding:** Master RL concepts before implementation details
4. **Baseline:** Rule-based provides another comparison point

---

## 🔧 Configuration

### Modify Traffic Density

Edit `src/generate_routes.py`:
```python
generate_routes(
    num_vehicles=1000,  # Change this (500-2000)
    max_time=3600       # Simulation duration
)
```

### Adjust Decision Interval

Edit `src/phase2_rl_environment.py`:
```python
env = TrafficEnvironment(
    decision_interval=10,  # Change this (5-30 seconds)
    yellow_duration=3
)
```

### Change Traffic Light Timing (Phase 1)

Edit `src/phase1_baseline.py`:
```python
controller = FixedTimeController(
    ns_green=30,  # North-South duration
    ew_green=30,  # East-West duration
    yellow=3
)
```

---

## 📈 Comparing Results

After running both phases:

1. **Load metrics:**
   ```python
   import pandas as pd
   
   phase1 = pd.read_csv('data/phase1_baseline_*.csv')
   phase2 = pd.read_csv('data/phase2_rl_structure_*.csv')
   ```

2. **Compare average waiting time:**
   ```python
   print("Fixed-time avg wait:", phase1['waiting_time'].mean())
   print("Rule-based avg wait:", phase2['waiting_time'].mean())
   ```

3. **Compare throughput:**
   ```python
   print("Fixed-time throughput:", phase1['throughput'].iloc[-1])
   print("Rule-based throughput:", phase2['throughput'].iloc[-1])
   ```

---

## 🚦 Next Steps (Week 3)

**PHASE 3 will add:**
- Q-learning algorithm
- Q-table for state-action values
- Epsilon-greedy exploration
- Training loop
- Learning curves

**DO NOT implement these yet!** Focus on understanding Phases 1-2 first.

---

## 🐛 Troubleshooting

### "netconvert not found"
- Ensure SUMO is installed and in PATH
- Test: `netconvert --version`

### "TraCI connection failed"
- Check SUMO GUI isn't already running
- Verify config.sumocfg exists
- Ensure traffic.rou.xml was generated

### Simulation runs too fast/slow
- Adjust `time.sleep()` in phase2_rl_environment.py
- Use SUMO GUI speed controls

### No vehicles appear
- Run `python src/generate_routes.py` first
- Check traffic.rou.xml exists in sumo_files/

---

## 📚 Additional Resources

- **SUMO Documentation:** https://sumo.dlr.de/docs/
- **TraCI Tutorial:** https://sumo.dlr.de/docs/TraCI.html
- **RL Introduction:** Sutton & Barto - "Reinforcement Learning: An Introduction"

---

## ✅ Checklist

Before moving to Week 3:

- [ ] Phase 1 runs successfully
- [ ] Phase 2 runs successfully
- [ ] Understand STATE concept
- [ ] Understand ACTION concept
- [ ] Understand REWARD concept
- [ ] Understand EPISODE vs STEP
- [ ] Can explain why reward is negative
- [ ] Can explain state discretization
- [ ] Reviewed both CSV outputs
- [ ] Compared fixed-time vs rule-based performance

---

**Good luck with your RL journey! 🚀**
