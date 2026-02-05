# Reinforcement Learning Traffic Signal Control Project
## Phase 1 & 2 Summary

**Student:** Akhil Reddy  
**Date:** January 19, 2026  
**Software:** SUMO (traffic simulator) with Python TraCI interface

---

## Problem Statement

We are building a traffic signal controller for a 4-way intersection. The goal is to reduce vehicle waiting time and queue length by intelligently controlling when each direction gets a green light.

---

## Phase 1: Traffic Simulation Setup

**Purpose:** Create a working traffic simulation and verify it runs correctly.

### What We Built:

- **4-Way Intersection**
  - One intersection center point with traffic lights
  - Four incoming roads (North, South, East, West)
  - Four outgoing roads for vehicles to exit
  - Each road has 2 lanes

- **Vehicle Traffic**
  - Generated 1000 vehicles with random arrival times
  - Vehicles travel from any direction to any other direction
  - Realistic behavior: acceleration, deceleration, lane selection

- **Traffic Signal**
  - Two phases: North-South green OR East-West green
  - Fixed timing: 30 seconds green, 3 seconds yellow transition
  - Cycles continuously throughout simulation

- **Data Collection**
  - Waiting time: Total seconds all vehicles spend stopped
  - Queue length: Number of stopped vehicles at any moment
  - Throughput: Number of vehicles that completed their trip

**Result:** The simulation runs correctly and collects baseline performance data.

---

## Phase 2: Reinforcement Learning Environment (No Learning Yet)

**Purpose:** Structure the problem as a Reinforcement Learning environment without implementing actual learning.

### Key RL Components:

**1. State (What the agent observes)**
- Counts of stopped/queued vehicles in each direction
- Discretized into three levels per direction:
  - Level 0 = Low congestion (0-2 stopped vehicles)
  - Level 1 = Medium congestion (3-6 stopped vehicles)
  - Level 2 = High congestion (7+ stopped vehicles)
- Example state: `[0, 1, 2, 0]` means North=low, South=medium, East=high, West=low

**2. Action (What the agent can do)**
- Action 0: Give green light to North-South (East-West gets red)
- Action 1: Give green light to East-West (North-South gets red)
- Constraint: Signal must stay green for at least 5 seconds before switching

**3. Reward (Performance feedback)**
- Calculated as: negative of current queue length
- Example: If 12 vehicles are stopped → reward = -12
- Why negative? The agent should try to minimize stopped vehicles, so we penalize congestion
- Better traffic flow → fewer stopped vehicles → reward closer to zero

**4. Environment (The simulation)**
- SUMO traffic simulation
- Agent makes a decision every 10 seconds
- Simulation runs for 1 hour of traffic

**5. Agent (Decision maker)**
- Uses a simple rule: "Give green to the direction with more stopped vehicles"
- This is NOT learning from experience
- This is just a smart guess based on current congestion

### Why Rewards Are Negative:

- Zero stopped vehicles = reward of 0 = perfect (but unlikely)
- Many stopped vehicles = large negative reward = bad
- Agent's goal: make the negative number as small as possible (get closer to zero)
- Think of it as a penalty score in golf: lower is better

### Important: No Learning Happens in Phase 2

Phase 2 does NOT use machine learning or reinforcement learning algorithms. It simply:
- Observes traffic (state)
- Applies a hand-written rule (action)
- Receives feedback (reward)
- Repeats this loop

We are validating that the state→action→reward cycle works correctly before adding learning.

---

## How Phase 2 Prepares for Phase 3

Phase 2 establishes a clean, working RL environment that is ready for Q-Learning (a reinforcement learning algorithm) in Phase 3, where the agent will actually learn from experience instead of following fixed rules.

---

**Status:** Both phases complete and tested. Ready for Week 3 Q-Learning implementation.
