# 🚦 Getting Started Guide

Welcome to the Traffic Signal RL Project! This guide will help you get started quickly.

---

## ⚡ 5-Minute Quick Start

### Step 1: Check Prerequisites
```bash
# Check if SUMO is installed
netconvert --version

# Check if Python is installed (need 3.8+)
python --version
```

### Step 2: Install and Setup
```bash
# Navigate to project directory
cd "c:\Users\Akhil Reddy\OneDrive\Desktop\Deeplearning.ai\RL"

# Install dependencies
pip install -r requirements.txt

# Run automated setup
python quickstart.py
```

### Step 3: Run Your First Simulation
```bash
# Run Phase 1 (Fixed-time baseline)
python src/phase1_baseline.py
```

**Watch the SUMO GUI open and traffic flow!** 🎉

### Step 4: Run RL Environment
```bash
# Run Phase 2 (RL environment structure)
python src/phase2_rl_environment.py
```

**Notice how signals adapt to traffic!** 🤖

---

## 📖 What You Just Built

### Phase 1: Fixed-Time Controller
- Traditional traffic signal (30s NS, 30s EW)
- Collects performance metrics
- Serves as baseline for comparison

### Phase 2: RL Environment
- Reinforcement Learning structure
- State: Vehicle counts in each direction
- Action: Which direction gets green light
- Reward: Penalty for congestion
- Agent: Rule-based (serves busier direction)

---

## 🎯 Your Learning Path

### Week 1-2: Foundation (You are here! ✅)
1. ✅ Understand SUMO traffic simulation
2. ✅ Build fixed-time baseline
3. ✅ Learn RL concepts (state, action, reward)
4. ✅ Build RL environment structure
5. ✅ Compare fixed vs adaptive control

### Week 3: Learning (Coming next)
6. ⏳ Implement Q-table
7. ⏳ Add Q-learning algorithm
8. ⏳ Add epsilon-greedy exploration
9. ⏳ Train agent over multiple episodes
10. ⏳ Visualize learning curves

---

## 📂 Project Structure

```
RL/
├── 📄 README.md                 ← Full documentation
├── 📄 QUICK_REFERENCE.md        ← Quick lookup guide
├── 📄 PROJECT_SUMMARY.md        ← What's built and why
├── 📄 ARCHITECTURE.md           ← System design diagrams
├── 📄 GETTING_STARTED.md        ← This file
│
├── 🐍 quickstart.py             ← Automated setup
├── 🐍 verify_setup.py           ← Check installation
├── 🐍 build_network.py          ← Build SUMO network
├── 📄 requirements.txt          ← Python dependencies
│
├── 📁 src/
│   ├── generate_routes.py       ← Create random traffic
│   ├── phase1_baseline.py       ← Fixed-time controller
│   └── phase2_rl_environment.py ← RL environment + agent
│
├── 📁 sumo_files/
│   ├── intersection.nod.xml     ← Network nodes
│   ├── intersection.edg.xml     ← Network edges
│   ├── intersection.con.xml     ← Connections
│   ├── config.sumocfg           ← SUMO config
│   ├── intersection.net.xml     ← Generated network
│   └── traffic.rou.xml          ← Generated routes
│
└── 📁 data/
    ├── phase1_baseline_*.csv    ← Phase 1 metrics
    └── phase2_rl_structure_*.csv ← Phase 2 metrics
```

---

## 🎓 Understanding the Code

### Key Concepts in Phase 1 (Fixed-Time)

**What it does:**
```python
# Every 30 seconds, alternates between NS and EW green
if phase == "NS_green" and timer >= 30:
    switch_to("NS_yellow")
elif phase == "NS_yellow" and timer >= 3:
    switch_to("EW_green")
# ... and so on
```

**Why it matters:**
- Simple and predictable
- Real-world baseline
- Shows limitations of non-adaptive control

### Key Concepts in Phase 2 (RL Environment)

**State Representation:**
```python
# Count vehicles in each lane direction
state = [N_count, S_count, E_count, W_count]
# Example: [2, 1, 0, 3] means:
#   North: 11-15 vehicles
#   South: 6-10 vehicles  
#   East: 0-5 vehicles
#   West: 16+ vehicles
```

**Action Selection (Rule-Based):**
```python
# Give green to direction with more vehicles
if (N_count + S_count) > (E_count + W_count):
    action = 0  # North-South green
else:
    action = 1  # East-West green
```

**Reward Calculation:**
```python
# Penalty for poor performance
reward = -(waiting_time + queue_length)
# Example: -(150 seconds + 12 vehicles) = -162
# Goal: Make this less negative (closer to 0)
```

---

## 📊 Reading the Results

### Phase 1 CSV Output
```csv
step,phase,waiting_time,queue_length,throughput
0,NS_green,0.0,0,0
1,NS_green,12.5,3,0
...
```

**What to look for:**
- Average waiting time (lower is better)
- Peak queue length (lower is better)
- Final throughput (higher is better)

### Phase 2 CSV Output
```csv
step,action,reward,waiting_time,queue_length,throughput
10,0,-45.2,32.1,13,15
20,1,-67.8,51.3,17,32
...
```

**What to look for:**
- Reward trend (should be less negative over time)
- How actions respond to traffic
- Comparison with Phase 1 metrics

---

## 🔧 Customization Examples

### Change Traffic Density
Edit [src/generate_routes.py](src/generate_routes.py):
```python
generate_routes(
    num_vehicles=500,    # Light traffic
    # num_vehicles=1000, # Medium traffic (default)
    # num_vehicles=2000, # Heavy traffic
    max_time=3600
)
```
Then re-run: `python src/generate_routes.py`

### Adjust Signal Timing
Edit [src/phase1_baseline.py](src/phase1_baseline.py):
```python
controller = FixedTimeController(
    ns_green=20,  # Shorter NS green
    ew_green=40,  # Longer EW green
    yellow=3
)
```

### Change Decision Frequency
Edit [src/phase2_rl_environment.py](src/phase2_rl_environment.py):
```python
env = TrafficEnvironment(
    decision_interval=5,  # Decide every 5 seconds (more responsive)
    # decision_interval=10, # Default
    # decision_interval=20, # Decide every 20 seconds (less responsive)
    yellow_duration=3
)
```

---

## 🐛 Common Issues

### Issue: "netconvert not found"
**Solution:** 
1. Install SUMO from https://sumo.dlr.de/docs/Downloads.php
2. Add SUMO bin directory to PATH
3. Restart terminal

### Issue: "No module named 'traci'"
**Solution:**
```bash
pip install traci
```

### Issue: "No such file: intersection.net.xml"
**Solution:**
```bash
python build_network.py
```

### Issue: "No vehicles appear in simulation"
**Solution:**
```bash
python src/generate_routes.py
```

### Issue: Simulation runs too fast/slow
**Solution:** Edit [src/phase2_rl_environment.py](src/phase2_rl_environment.py)
```python
time.sleep(0.07)  # Increase for slower, decrease for faster
```

---

## 📚 Learning Resources

### SUMO Documentation
- Official docs: https://sumo.dlr.de/docs/
- TraCI tutorial: https://sumo.dlr.de/docs/TraCI.html
- Network building: https://sumo.dlr.de/docs/Networks/Building_Networks_from_own_XML-descriptions.html

### Reinforcement Learning
- Sutton & Barto book (free): http://incompleteideas.net/book/the-book-2nd.html
- Chapter 1-3: RL basics
- Chapter 6: Temporal-Difference Learning (for Week 3)

### Project Documentation
- [README.md](README.md) - Complete guide
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Quick lookup
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - What's included

---

## ✅ Self-Check Questions

Before proceeding to Week 3, make sure you can answer:

### Conceptual Questions
1. What is a "state" in reinforcement learning?
2. What is an "action" in this traffic signal problem?
3. Why is the reward negative?
4. What's the difference between an episode and a step?
5. Why do we discretize the state?

### Implementation Questions
6. How does TraCI communicate with SUMO?
7. How is waiting time calculated?
8. How is queue length calculated?
9. What does the rule-based agent do?
10. Why use rule-based instead of learning in Phase 2?

### Practical Questions
11. How do you change traffic density?
12. How do you modify signal timing?
13. Where are the metrics saved?
14. How do you compare Phase 1 vs Phase 2?
15. What will be added in Week 3?

**Can't answer these?** Re-read the code comments and documentation!

---

## 🚀 Next Steps

### Immediate Actions
1. ✅ Run both phases successfully
2. ✅ Read all code comments carefully
3. ✅ Experiment with different parameters
4. ✅ Compare CSV outputs
5. ✅ Understand all RL concepts

### Prepare for Week 3
1. Review Q-learning theory
2. Understand Bellman equation
3. Learn about epsilon-greedy exploration
4. Practice reading the current code
5. Think about how to add a Q-table

### Optional Enhancements (If time)
1. Create plots of metrics over time
2. Test different traffic patterns
3. Compare multiple runs
4. Document your observations
5. Share findings with peers

---

## 🎉 Congratulations!

You now have a fully functional RL traffic signal project!

**What you've accomplished:**
✅ Built a SUMO simulation environment  
✅ Implemented a fixed-time baseline  
✅ Created an RL environment structure  
✅ Learned key RL concepts  
✅ Collected and analyzed metrics  

**You're ready for Week 3!** 🚀

---

**Need help?** Re-read:
- [README.md](README.md) for detailed explanations
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) for quick lookups
- Code comments for implementation details

**Happy learning!** 🎓
