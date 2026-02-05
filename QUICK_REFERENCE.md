# Quick Reference Guide

## 🚀 Quick Commands

```bash
# Setup (first time only)
pip install -r requirements.txt
python quickstart.py

# Or manually:
python build_network.py
python src/generate_routes.py

# Run Phase 1
python src/phase1_baseline.py

# Run Phase 2
python src/phase2_rl_environment.py

# Verify setup
python verify_setup.py
```

## 📂 File Reference

| File | Purpose | When to Use |
|------|---------|-------------|
| `build_network.py` | Creates SUMO network | Once during setup |
| `src/generate_routes.py` | Creates random traffic | Once per experiment |
| `src/phase1_baseline.py` | Fixed-time controller | Week 1 baseline |
| `src/phase2_rl_environment.py` | RL environment | Week 2 RL structure |
| `quickstart.py` | Automated setup | First time setup |
| `verify_setup.py` | Check files | Troubleshooting |

## 🎛️ Key Parameters

### Traffic Generation
```python
# src/generate_routes.py
num_vehicles=1000    # Total vehicles (500-2000)
max_time=3600        # Simulation seconds (1800-7200)
```

### Phase 1: Fixed-Time
```python
# src/phase1_baseline.py
ns_green=30          # North-South green duration
ew_green=30          # East-West green duration
yellow=3             # Yellow transition
```

### Phase 2: RL Environment
```python
# src/phase2_rl_environment.py
decision_interval=10  # Seconds between decisions (5-30)
yellow_duration=3     # Yellow transition
```

## 📊 Metrics Explained

| Metric | Units | Meaning | Goal |
|--------|-------|---------|------|
| Waiting Time | Seconds | Time vehicles spend stopped | Minimize |
| Queue Length | Vehicles | Number of stopped vehicles | Minimize |
| Throughput | Vehicles | Completed trips | Maximize |
| Reward | Negative number | -(waiting + queue) | Maximize (less negative) |

## 🎯 RL Concepts Quick Reference

### State
```python
[N, S, E, W]  # Discretized vehicle counts
[2, 1, 0, 3]  # Example: N=11-15, S=6-10, E=0-5, W=16+
```

### Action
```python
0  # North-South green, East-West red
1  # East-West green, North-South red
```

### Reward
```python
reward = -(waiting_time + queue_length)
# Example: -(150 + 12) = -162
# More negative = worse performance
```

### Episode
- One complete SUMO simulation
- From start until all vehicles arrive

### Step
- One decision interval (default: 10 seconds)
- Agent decides → Environment updates → Returns reward

## 🔧 Troubleshooting Quick Fixes

| Problem | Solution |
|---------|----------|
| `netconvert not found` | Install SUMO, add to PATH |
| `No module named 'traci'` | `pip install traci` |
| `No such file: intersection.net.xml` | Run `python build_network.py` |
| `No vehicles in simulation` | Run `python src/generate_routes.py` |
| SUMO GUI won't close | Kill process in Task Manager |
| Simulation too fast | Increase `time.sleep(0.07)` value |
| Simulation too slow | Decrease `time.sleep(0.07)` value |

## 📈 Expected Performance

### Phase 1 (Fixed-Time)
- **Cycle:** Predictable 66-second cycle
- **Avg Wait:** ~100-200 seconds (depends on traffic)
- **Queue:** ~10-20 vehicles average
- **Pros:** Simple, predictable
- **Cons:** Cannot adapt to traffic

### Phase 2 (Rule-Based)
- **Decision:** Every 10 seconds
- **Avg Wait:** Usually lower than Phase 1
- **Queue:** Usually lower than Phase 1
- **Pros:** Adapts to traffic density
- **Cons:** Still not optimal

## 🎓 Learning Checkpoints

### Before Week 2
- [ ] Understand SUMO basics
- [ ] Run Phase 1 successfully
- [ ] Interpret CSV metrics

### Before Week 3
- [ ] Understand RL concepts (state, action, reward)
- [ ] Run Phase 2 successfully
- [ ] Explain why reward is negative
- [ ] Explain state discretization
- [ ] Compare Phase 1 vs Phase 2 results

### Ready for Week 3 when you can:
- [ ] Explain all RL concepts
- [ ] Modify parameters confidently
- [ ] Interpret simulation behavior
- [ ] Understand agent-environment loop

## 💡 Pro Tips

1. **Start Simple:** Run default parameters first
2. **Watch the GUI:** Visual learning is powerful
3. **Read Comments:** Code explains the "why"
4. **Compare CSVs:** Numbers tell the story
5. **Experiment:** Change parameters, observe effects
6. **Take Notes:** Document what you learn

## 📚 Documentation Files

| File | Content |
|------|---------|
| `README.md` | Full documentation and explanations |
| `PROJECT_SUMMARY.md` | What's built and why |
| `ARCHITECTURE.md` | System design and diagrams |
| `QUICK_REFERENCE.md` | This file - quick lookup |

## 🔮 Week 3 Preview

Will add:
- Q-table implementation
- Q-learning algorithm
- Epsilon-greedy exploration
- Training loops
- Learning curves

Will NOT have yet:
- Deep Q-Networks (DQN)
- Neural networks
- Advanced RL algorithms

---

**Keep this file handy for quick lookups!** 📌
