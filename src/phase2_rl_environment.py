# """
# PHASE 2: RL Environment Design (No Learning)
# =============================================

# This script converts the traffic signal problem into a Reinforcement Learning
# environment structure, but WITHOUT implementing any learning algorithms.

# RL CONCEPTS EXPLAINED:
# ======================

# 1. STATE (Observation)
#    - What the agent "sees" about the environment
#    - In our case: Number of vehicles in each lane direction
#    - Discretized into bins for simplicity
#    - Example: [10, 5, 8, 3] = [N, S, E, W] vehicle counts

# 2. ACTION
#    - What the agent can "do" to affect the environment
#    - Action 0: Set North-South green (E-W red)
#    - Action 1: Set East-West green (N-S red)
#    - Simple binary choice for 4-way intersection

# 3. REWARD
#    - Feedback signal telling agent how good its action was
#    - Negative reward = penalty for bad performance
#    - Calculated as: -(waiting_time + queue_length)
#    - Goal: Minimize waiting time and queue length
#    - More negative = worse performance

# 4. EPISODE
#    - One complete simulation run from start to finish
#    - In our case: One full SUMO simulation (e.g., 3600 seconds)
#    - Episode terminates when simulation ends

# 5. STEP
#    - One decision interval within an episode
#    - Agent observes state → chooses action → receives reward → environment updates
#    - In our case: Every 10 seconds, agent decides which direction gets green

# IMPORTANT: NO LEARNING IN THIS PHASE
# ====================================
# - We implement the RL structure (state, action, reward)
# - Agent uses RULE-BASED decisions (not learned)
# - Simple heuristic: "Give green to direction with more vehicles"
# - This helps understand RL concepts before adding complexity

# Why This Approach?
# ------------------
# 1. Separates environment design from learning algorithms
# 2. Allows testing of state/action/reward design
# 3. Provides another baseline (rule-based) to compare against
# 4. Makes code easier to extend with Q-learning in Week 3
# """

# import os
# import sys
# import time
# import traci
# import csv
# import numpy as np
# from datetime import datetime


# class TrafficEnvironment:
#     """
#     RL Environment wrapper for SUMO traffic simulation.
    
#     This class wraps SUMO and provides standard RL interface:
#     - reset(): Start new episode
#     - step(action): Execute action and return (state, reward, done)
#     - get_state(): Get current state observation
#     """
    
#     def __init__(self, sumo_cfg, decision_interval=10, yellow_duration=3):
#         """
#         Initialize traffic environment.
        
#         Parameters:
#         -----------
#         sumo_cfg : str
#             Path to SUMO configuration file
#         decision_interval : int
#             How often agent makes decisions (seconds)
#             e.g., 10 = agent chooses action every 10 seconds
#         yellow_duration : int
#             Duration of yellow transition phase (seconds)
#         """
#         self.sumo_cfg = sumo_cfg
#         self.decision_interval = decision_interval
#         self.yellow_duration = yellow_duration
        
#         # Traffic light ID
#         self.tl_id = "center"
        
#         # Current state
#         self.current_step = 0
#         self.current_phase = 0  # 0 = NS green, 1 = EW green
#         self.time_since_last_phase_change = 0  # Track time in current phase
#         self.min_green_time = 5  # Minimum steps (seconds) before allowing phase change
        
#         # Episode tracking
#         self.episode_reward = 0
#         self.episode_metrics = []
        
#     def start_sumo(self, gui=True):
#         """Start SUMO simulation."""
#         sumo_binary = "sumo-gui" if gui else "sumo"
#         sumo_cmd = [sumo_binary, "-c", self.sumo_cfg, "--start", "--quit-on-end"]
#         traci.start(sumo_cmd)
        
#     def reset(self):
#         """
#         Reset environment for new episode.
        
#         Returns:
#         --------
#         state : numpy array
#             Initial state observation
#         """
#         # Close existing simulation if running
#         try:
#             traci.close()
#         except:
#             pass
        
#         # Start new SUMO instance
#         self.start_sumo(gui=True)
        
#         # Reset tracking variables
#         self.current_step = 0
#         self.current_phase = 0
#         self.time_since_last_phase_change = 0
#         self.episode_reward = 0
#         self.episode_metrics = []
        
#         # Return initial state
#         return self.get_state()
    
#     def get_state(self):
#         """
#         Get current state observation.
        
#         STATE REPRESENTATION:
#         --------------------
#         We use the number of HALTING (stopped/queued) vehicles in each direction.
#         This better represents congestion than total vehicle count.
        
#         - Lane N (North incoming): halting vehicles from north
#         - Lane S (South incoming): halting vehicles from south
#         - Lane E (East incoming): halting vehicles from east
#         - Lane W (West incoming): halting vehicles from west
        
#         Discretization levels: 
#         - 0 = low congestion (0-2 halting vehicles)
#         - 1 = medium congestion (3-6 halting vehicles)
#         - 2 = high congestion (7+ halting vehicles)
        
#         Why use halting vehicles?
#         -------------------------
#         - Directly measures queue/congestion at intersection
#         - More relevant than total vehicles (some may be moving)
#         - Better signal for when action is needed
        
#         Why discretize?
#         ---------------
#         - Reduces state space complexity
#         - Makes patterns easier to learn (in future RL phases)
#         - Groups similar situations together
        
#         Returns:
#         --------
#         state : numpy array shape (4,)
#             Discretized halting vehicle counts [N, S, E, W]
#         """
#         # Get incoming lane IDs
#         lanes = {
#             "N": "N_in_0",  # North incoming, lane 0
#             "S": "S_in_0",  # South incoming, lane 0
#             "E": "E_in_0",  # East incoming, lane 0
#             "W": "W_in_0",  # West incoming, lane 0
#         }
        
#         # Count HALTING vehicles in each lane (stopped/queued vehicles)
#         halting_counts = []
#         for direction in ["N", "S", "E", "W"]:
#             lane_id = lanes[direction]
#             try:
#                 # Get number of halting vehicles (speed < 0.1 m/s)
#                 num_halting = traci.lane.getLastStepHaltingNumber(lane_id)
#             except:
#                 num_halting = 0
#             halting_counts.append(num_halting)
        
#         # Discretize counts into bins
#         state = self._discretize_state(halting_counts)
        
#         return state
    
#     def _discretize_state(self, halting_counts):
#         """
#         Discretize halting vehicle counts into congestion levels.
        
#         Levels:
#         - 0 = low (0-2 halting vehicles)
#         - 1 = medium (3-6 halting vehicles)  
#         - 2 = high (7+ halting vehicles)
#         """
#         discretized = []
#         for count in halting_counts:
#             if count <= 2:
#                 level = 0  # Low congestion
#             elif count <= 6:
#                 level = 1  # Medium congestion
#             else:
#                 level = 2  # High congestion
#             discretized.append(level)
        
#         return np.array(discretized)
    
#     def calculate_reward(self):
#         """
#         Calculate reward for current state.
        
#         REWARD DESIGN:
#         --------------
#         Reward = -(current_queue_length)
        
#         This is a PER-STEP reward based on immediate congestion level.
        
#         Why this design?
#         ----------------
#         1. Immediate feedback: Reward reflects current state, not cumulative history
#         2. Queue length: Direct measure of congestion at intersection
#         3. Simple and interpretable: Easy to understand what agent is optimizing
#         4. Avoids reward scaling issues: Cumulative rewards grow unbounded
        
#         Why negative?
#         -------------
#         - We want to MINIMIZE queue length (congestion)
#         - RL algorithms typically MAXIMIZE reward
#         - Negative reward → agent tries to make it less negative (closer to 0)
#         - Zero queue = zero penalty = optimal
        
#         Returns:
#         --------
#         reward : float
#             Negative queue length (fewer stopped vehicles = better)
#         queue_length : int
#             Current number of stopped/halting vehicles
#         waiting_time : float
#             Total waiting time (tracked for metrics, not used in reward)
#         """
#         # Get all vehicles
#         vehicle_ids = traci.vehicle.getIDList()
        
#         # Calculate queue length (stopped/slow vehicles)
#         queue_length = sum(1 for v in vehicle_ids if traci.vehicle.getSpeed(v) < 0.1)
        
#         # Calculate waiting time (for metrics only, not used in reward)
#         waiting_time = sum(traci.vehicle.getAccumulatedWaitingTime(v) for v in vehicle_ids)
        
#         # Per-step reward based on current queue length
#         reward = -queue_length
        
#         return reward, waiting_time, queue_length
    
#     def set_action(self, action):
#         """
#         Execute action: Set traffic light phase.
        
#         ACTIONS:
#         --------
#         - Action 0: North-South green, East-West red
#         - Action 1: East-West green, North-South red
        
#         ACTION STABILITY:
#         -----------------
#         Minimum green time constraint: Signals cannot switch for at least
#         min_green_time steps (default: 5 seconds) to prevent rapid flickering.
        
#         Why minimum green time?
#         -----------------------
#         1. Real traffic lights don't switch every second
#         2. Prevents unstable/oscillating behavior
#         3. Gives vehicles time to clear intersection
#         4. More realistic and safer operation
        
#         Implementation:
#         ---------------
#         If action changes from current phase AND minimum time elapsed:
#         1. Set yellow transition (3 seconds)
#         2. Then set new green phase
#         3. Reset timer
#         """
#         # Only change if different from current phase AND minimum time has elapsed
#         if action != self.current_phase and self.time_since_last_phase_change >= self.min_green_time:
#             # Yellow transition
#             if self.current_phase == 0:
#                 traci.trafficlight.setRedYellowGreenState(self.tl_id, "yyyyrrrryyyyrrrr")
#             else:
#                 traci.trafficlight.setRedYellowGreenState(self.tl_id, "rrrryyyyrrrryyyy")
            
#             # Wait during yellow (do NOT call simulationStep here - it's called in main loop)
#             for _ in range(self.yellow_duration):
#                 traci.simulationStep()
#                 # time.sleep(0.1)  # Visualization delay
            
#             # Set new phase and reset timer
#             self.current_phase = action
#             self.time_since_last_phase_change = 0
        
#         # Set green for current direction
#         if self.current_phase == 0:
#             # North-South green
#             traci.trafficlight.setRedYellowGreenState(self.tl_id, "GGGGrrrrGGGGrrrr")
#         else:
#             # East-West green
#             traci.trafficlight.setRedYellowGreenState(self.tl_id, "rrrrGGGGrrrrGGGG")
    
#     def step(self, action):
#         """
#         Execute one environment step.
        
#         RL STEP CYCLE:
#         --------------
#         1. Agent chooses action based on current state
#         2. Environment executes action (set traffic light)
#         3. Environment simulates forward in time (decision_interval seconds)
#         4. Environment observes new state
#         5. Environment calculates reward
#         6. Return (new_state, reward, done)
        
#         SIMULATION LOOP:
#         ----------------
#         Single, clean simulation loop that:
#         - Advances SUMO one second at a time
#         - Adds 0.7s delay for visualization
#         - Increments timers properly
#         - No duplicate step counters
        
#         Parameters:
#         -----------
#         action : int
#             0 = NS green, 1 = EW green
        
#         Returns:
#         --------
#         state : numpy array
#             New state observation
#         reward : float
#             Reward received for this step
#         done : bool
#             Whether episode is finished
#         info : dict
#             Additional information (metrics)
#         """
#         # Execute action (may change phase if allowed)
#         self.set_action(action)
        
#         # Single simulation loop: advance decision_interval steps
#         for _ in range(self.decision_interval):
#             traci.simulationStep()
            
#             # Increment timers
#             self.current_step += 1
#             self.time_since_last_phase_change += 1
            
#             # Visualization delay: 0.7 seconds per step
#             time.sleep(0.7)
        
#         # Get new state after simulation
#         new_state = self.get_state()
        
#         # Calculate per-step reward
#         reward, waiting_time, queue_length = self.calculate_reward()
#         self.episode_reward += reward
        
#         # Check if episode is done
#         done = traci.simulation.getMinExpectedNumber() == 0
        
#         # Collect metrics
#         throughput = traci.simulation.getArrivedNumber()
#         info = {
#             "waiting_time": waiting_time,
#             "queue_length": queue_length,
#             "throughput": throughput,
#             "action": action
#         }
        
#         # Store metrics
#         self.episode_metrics.append({
#             "step": self.current_step,
#             "action": action,
#             "reward": reward,
#             **info
#         })
        
#         return new_state, reward, done, info
    
#     def close(self):
#         """Close SUMO simulation."""
#         try:
#             traci.close()
#         except:
#             pass


# class RuleBasedAgent:
#     """
#     Rule-based agent for traffic signal control.
    
#     IMPORTANT: This is NOT a learning agent!
#     =========================================
    
#     This agent uses a simple heuristic rule:
#     "Give green light to the direction with more vehicles"
    
#     Rule:
#     -----
#     - If (N + S) vehicles > (E + W) vehicles → Action 0 (NS green)
#     - Otherwise → Action 1 (EW green)
    
#     Why Use Rules Instead of Learning?
#     -----------------------------------
#     1. Simpler to implement and understand
#     2. Provides a reasonable baseline
#     3. Helps validate environment design
#     4. No training needed
#     5. Deterministic and explainable
    
#     In Phase 3 (Week 3), we will replace this with Q-learning.
#     """
    
#     def __init__(self):
#         """Initialize rule-based agent."""
#         self.name = "Rule-Based Agent"
    
#     def select_action(self, state):
#         """
#         Select action based on simple rule.
        
#         STATE FORMAT:
#         -------------
#         state = [N_count, S_count, E_count, W_count]
        
#         RULE:
#         -----
#         If North-South has more vehicles → prioritize NS (action 0)
#         Otherwise → prioritize EW (action 1)
        
#         Parameters:
#         -----------
#         state : numpy array
#             Current state [N, S, E, W]
        
#         Returns:
#         --------
#         action : int
#             0 = NS green, 1 = EW green
#         """
#         # Count vehicles in North-South direction
#         ns_count = state[0] + state[1]  # N + S
        
#         # Count vehicles in East-West direction
#         ew_count = state[2] + state[3]  # E + W
        
#         # Choose direction with more vehicles
#         if ns_count > ew_count:
#             return 0  # North-South green
#         else:
#             return 1  # East-West green


# def run_rl_episode(env, agent, output_csv):
#     """
#     Run one RL episode (complete simulation).
    
#     EPISODE STRUCTURE:
#     ------------------
#     1. Reset environment → get initial state
#     2. Loop until episode done:
#        a. Agent selects action based on state
#        b. Environment executes action
#        c. Environment returns (new_state, reward, done, info)
#        d. Log metrics
#        e. Update state
#     3. Save metrics and close
    
#     Parameters:
#     -----------
#     env : TrafficEnvironment
#         RL environment
#     agent : RuleBasedAgent
#         Decision-making agent
#     output_csv : str
#         Path to save metrics
#     """
#     print("="*60)
#     print("PHASE 2: RL Environment Structure (Rule-Based Agent)")
#     print("="*60)
#     print(f"Agent: {agent.name}")
#     print(f"Decision Interval: {env.decision_interval} seconds")
#     print(f"Output: {output_csv}")
#     print()
#     print("Starting episode...")
#     print("-"*60)
    
#     # Reset environment and get initial state
#     state = env.reset()
#     done = False
#     step_count = 0
    
#     # Episode loop
#     while not done:
#         # Agent selects action based on current state
#         action = agent.select_action(state)
        
#         # Environment executes action and returns results
#         new_state, reward, done, info = env.step(action)
        
#         # Print progress
#         action_name = "NS Green" if action == 0 else "EW Green"
#         print(f"Step {step_count:3d} | "
#               f"State: {state} | "
#               f"Action: {action_name} | "
#               f"Reward: {reward:8.1f} | "
#               f"Queue: {info['queue_length']:3d} | "
#               f"Throughput: {info['throughput']:4d}")
        
#         # Update state for next iteration
#         state = new_state
#         step_count += 1
    
#     # Episode finished
#     env.close()
    
#     # Save metrics
#     save_metrics_to_csv(env.episode_metrics, output_csv)
    
#     # Print summary
#     print()
#     print("="*60)
#     print("Episode Complete!")
#     print("="*60)
#     print(f"Total steps: {step_count}")
#     print(f"Total reward: {env.episode_reward:.2f}")
#     print(f"Final throughput: {env.episode_metrics[-1]['throughput']} vehicles")
#     avg_queue = sum(m['queue_length'] for m in env.episode_metrics) / len(env.episode_metrics)
#     print(f"Average queue length: {avg_queue:.2f}")
#     print(f"Metrics saved to: {output_csv}")
#     print()


# def save_metrics_to_csv(metrics, output_file):
#     """Save episode metrics to CSV."""
#     os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
#     with open(output_file, 'w', newline='') as f:
#         writer = csv.DictWriter(f, fieldnames=['step', 'action', 'reward', 'waiting_time', 'queue_length', 'throughput'])
#         writer.writeheader()
#         writer.writerows(metrics)
    
#     print(f"✓ Saved {len(metrics)} metric records")


# if __name__ == "__main__":
#     # Configuration
#     SUMO_CONFIG = "sumo_files/config.sumocfg"
#     OUTPUT_CSV = f"data/phase2_rl_structure_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
#     # Check if SUMO config exists
#     if not os.path.exists(SUMO_CONFIG):
#         print(f"Error: SUMO configuration not found: {SUMO_CONFIG}")
#         print("Please ensure SUMO network is built first.")
#         sys.exit(1)
    
#     # Create environment and agent
#     env = TrafficEnvironment(
#         sumo_cfg=SUMO_CONFIG,
#         decision_interval=10,  # Agent decides every 10 seconds
#         yellow_duration=3       # 3 second yellow transition
#     )
    
#     agent = RuleBasedAgent()
    
#     # Run episode
#     run_rl_episode(env, agent, OUTPUT_CSV)

"""
PHASE 2: RL Environment Design (No Learning)
=============================================

This script converts the traffic signal problem into a Reinforcement Learning
environment structure, but WITHOUT implementing any learning algorithms.

RL CONCEPTS EXPLAINED:
======================

1. STATE (Observation)
   - What the agent "sees" about the environment
   - In our case: Number of vehicles in each lane direction
   - Discretized into bins for simplicity
   - Example: [10, 5, 8, 3] = [N, S, E, W] vehicle counts

2. ACTION
   - What the agent can "do" to affect the environment
   - Action 0: Set North-South green (E-W red)
   - Action 1: Set East-West green (N-S red)
   - Simple binary choice for 4-way intersection

3. REWARD
   - Feedback signal telling agent how good its action was
   - Negative reward = penalty for bad performance
   - Calculated as: -(waiting_time + queue_length)
   - Goal: Minimize waiting time and queue length
   - More negative = worse performance

4. EPISODE
   - One complete simulation run from start to finish
   - In our case: One full SUMO simulation (e.g., 3600 seconds)
   - Episode terminates when simulation ends

5. STEP
   - One decision interval within an episode
   - Agent observes state → chooses action → receives reward → environment updates
   - In our case: Every 10 seconds, agent decides which direction gets green

IMPORTANT: NO LEARNING IN THIS PHASE
====================================
- We implement the RL structure (state, action, reward)
- Agent uses RULE-BASED decisions (not learned)
- Simple heuristic: "Give green to direction with more vehicles"
- This helps understand RL concepts before adding complexity

Why This Approach?
------------------
1. Separates environment design from learning algorithms
2. Allows testing of state/action/reward design
3. Provides another baseline (rule-based) to compare against
4. Makes code easier to extend with Q-learning in Week 3
"""

import os
import sys
import time
import traci
import csv
import numpy as np
from datetime import datetime


class TrafficEnvironment:
    """
    RL Environment wrapper for SUMO traffic simulation.
    
    This class wraps SUMO and provides standard RL interface:
    - reset(): Start new episode
    - step(action): Execute action and return (state, reward, done)
    - get_state(): Get current state observation
    """
    
    def __init__(self, sumo_cfg, decision_interval=10, yellow_duration=8):
        """
        Initialize traffic environment.
        
        Parameters:
        -----------
        sumo_cfg : str
            Path to SUMO configuration file
        decision_interval : int
            How often agent makes decisions (seconds)
            e.g., 10 = agent chooses action every 10 seconds
        yellow_duration : int
            Duration of yellow transition phase (seconds)
            INCREASED to 12 seconds to allow more RIGHT-turn vehicles to clear
        """
        self.sumo_cfg = sumo_cfg
        self.decision_interval = decision_interval
        self.yellow_duration = yellow_duration
        
        # Traffic light ID
        self.tl_id = "center"
        
        # Current state
        self.current_step = 0
        self.current_phase = 0  # 0 = NS green, 1 = EW green
        self.time_since_last_phase_change = 0  # Track time in current phase
        self.min_green_time = 15  # Minimum green time (seconds) before allowing phase change
        
        # Episode tracking
        self.episode_reward = 0
        self.episode_metrics = []
        
    def start_sumo(self, gui=True):
        """Start SUMO simulation."""
        sumo_binary = "sumo-gui" if gui else "sumo"
        sumo_cmd = [sumo_binary, "-c", self.sumo_cfg, "--start", "--quit-on-end"]
        traci.start(sumo_cmd)
        
    def reset(self):
        """
        Reset environment for new episode.
        
        Returns:
        --------
        state : numpy array
            Initial state observation
        """
        # Close existing simulation if running
        try:
            traci.close()
        except:
            pass
        
        # Start new SUMO instance
        self.start_sumo(gui=True)
        
        # Reset tracking variables
        self.current_step = 0
        self.current_phase = 0
        self.time_since_last_phase_change = 0
        self.episode_reward = 0
        self.episode_metrics = []
        
        # Return initial state
        return self.get_state()
    
    def get_state(self):
        """
        Get current state observation.
        
        STATE REPRESENTATION:
        --------------------
        We use the number of HALTING (stopped/queued) vehicles in each direction.
        This better represents congestion than total vehicle count.
        
        - Lane N (North incoming): halting vehicles from north
        - Lane S (South incoming): halting vehicles from south
        - Lane E (East incoming): halting vehicles from east
        - Lane W (West incoming): halting vehicles from west
        
        Discretization levels: 
        - 0 = low congestion (0-2 halting vehicles)
        - 1 = medium congestion (3-6 halting vehicles)
        - 2 = high congestion (7+ halting vehicles)
        
        Why use halting vehicles?
        -------------------------
        - Directly measures queue/congestion at intersection
        - More relevant than total vehicles (some may be moving)
        - Better signal for when action is needed
        
        Why discretize?
        ---------------
        - Reduces state space complexity
        - Makes patterns easier to learn (in future RL phases)
        - Groups similar situations together
        
        Returns:
        --------
        state : numpy array shape (4,)
            Discretized halting vehicle counts [N, S, E, W]
        """
        # Get incoming lane IDs
        lanes = {
            "N": "N_in_0",  # North incoming, lane 0
            "S": "S_in_0",  # South incoming, lane 0
            "E": "E_in_0",  # East incoming, lane 0
            "W": "W_in_0",  # West incoming, lane 0
        }
        
        # Count HALTING vehicles in each lane (stopped/queued vehicles)
        halting_counts = []
        for direction in ["N", "S", "E", "W"]:
            lane_id = lanes[direction]
            try:
                # Get number of halting vehicles (speed < 0.1 m/s)
                num_halting = traci.lane.getLastStepHaltingNumber(lane_id)
            except:
                num_halting = 0
            halting_counts.append(num_halting)
        
        # Discretize counts into bins
        state = self._discretize_state(halting_counts)
        
        return state
    
    def _discretize_state(self, halting_counts):
        """
        Discretize halting vehicle counts into congestion levels.
        
        Levels:
        - 0 = low (0-2 halting vehicles)
        - 1 = medium (3-6 halting vehicles)  
        - 2 = high (7+ halting vehicles)
        """
        discretized = []
        for count in halting_counts:
            if count <= 2:
                level = 0  # Low congestion
            elif count <= 6:
                level = 1  # Medium congestion
            else:
                level = 2  # High congestion
            discretized.append(level)
        
        return np.array(discretized)
    
    def calculate_reward(self):
        """
        Calculate reward for current state.
        
        REWARD DESIGN:
        --------------
        Reward = -(current_queue_length)
        
        This is a PER-STEP reward based on immediate congestion level.
        
        Why this design?
        ----------------
        1. Immediate feedback: Reward reflects current state, not cumulative history
        2. Queue length: Direct measure of congestion at intersection
        3. Simple and interpretable: Easy to understand what agent is optimizing
        4. Avoids reward scaling issues: Cumulative rewards grow unbounded
        
        Why negative?
        -------------
        - We want to MINIMIZE queue length (congestion)
        - RL algorithms typically MAXIMIZE reward
        - Negative reward → agent tries to make it less negative (closer to 0)
        - Zero queue = zero penalty = optimal
        
        Returns:
        --------
        reward : float
            Negative queue length (fewer stopped vehicles = better)
        waiting_time : float
            Total waiting time (tracked for metrics)
        queue_length : int
            Current number of stopped/halting vehicles
        """
        # Get all vehicles
        vehicle_ids = traci.vehicle.getIDList()
        
        # Calculate queue length (stopped/slow vehicles)
        queue_length = sum(1 for v in vehicle_ids if traci.vehicle.getSpeed(v) < 0.1)
        
        # Calculate waiting time (for metrics)
        waiting_time = sum(traci.vehicle.getAccumulatedWaitingTime(v) for v in vehicle_ids)
        
        # Per-step reward based on current queue length only
        reward = -queue_length
        
        return reward, waiting_time, queue_length
    
    def set_action(self, action):
        """
        Execute action: Set traffic light phase.
        
        SIGNAL INDEX MAPPING (from intersection.net.xml):
        -------------------------------------------------
        Index 0: S→W (LEFT)    | Index 8:  N→E (LEFT)
        Index 1: S→N (STRAIGHT)| Index 9:  N→S (STRAIGHT)
        Index 2: S→N (STRAIGHT)| Index 10: N→S (STRAIGHT)
        Index 3: S→E (RIGHT)   | Index 11: N→W (RIGHT)
        Index 4: E→S (LEFT)    | Index 12: W→N (LEFT)
        Index 5: E→W (STRAIGHT)| Index 13: W→E (STRAIGHT)
        Index 6: E→W (STRAIGHT)| Index 14: W→E (STRAIGHT)
        Index 7: E→N (RIGHT)   | Index 15: W→S (RIGHT)
        
        TRAFFIC RULES (Indian left-hand traffic):
        -----------------------------------------
        LEFT-TURN (indices 0,4,8,12): ALWAYS GREEN ('G')
        
        GREEN PHASE (15s):
        - STRAIGHT vehicles in active direction: GREEN ('G')
        - RIGHT-turn vehicles: RED ('r')
        - Other direction STRAIGHT: RED ('r')
        
        YELLOW PHASE (12s - EXTENDED for better right-turn clearing):
        - STRAIGHT vehicles: YELLOW ('y')
        - RIGHT-turn vehicles: GREEN ('G') - CLEARING PHASE
        - Allows 12 seconds for right-turning vehicles to complete turns safely
        
        ACTIONS:
        --------
        - Action 0: North-South green (NS straight allowed, EW blocked)
        - Action 1: East-West green (EW straight allowed, NS blocked)
        
        SIGNAL STATE STRINGS (16 characters, indices 0-15):
        --------------------------------------------------
        NS Green:  "GGGrGrrrGGGrGrrr"
        NS Yellow: "GyyGGrrrGyyGGrrr"
        EW Green:  "GrrrGGGrGrrrGGGr"
        EW Yellow: "GrrrGyyGGrrrGyyG"
        """
        # Only change if different from current phase AND minimum time has elapsed
        if action != self.current_phase and self.time_since_last_phase_change >= self.min_green_time:
            # Yellow transition with RIGHT-turn clearing
            if self.current_phase == 0:
                # NS Yellow: Left=G, NS-straight=y, NS-right=G, EW-straight=r, EW-right=r
                traci.trafficlight.setRedYellowGreenState(self.tl_id, "GyyGGrrrGyyGGrrr")
            else:
                # EW Yellow: Left=G, EW-straight=y, EW-right=G, NS-straight=r, NS-right=r
                traci.trafficlight.setRedYellowGreenState(self.tl_id, "GrrrGyyGGrrrGyyG")
            
            # Wait during yellow transition
            for _ in range(self.yellow_duration):
                traci.simulationStep()
                self.current_step += 1
                self.time_since_last_phase_change += 1
            
            # Set new phase and reset timer
            self.current_phase = action
            self.time_since_last_phase_change = 0
        
        # Set green for current direction
        if self.current_phase == 0:
            # North-South green: Left=G, NS-straight=G, NS-right=r, EW-straight=r, EW-right=r
            traci.trafficlight.setRedYellowGreenState(self.tl_id, "GGGrGrrrGGGrGrrr")
        else:
            # East-West green: Left=G, EW-straight=G, EW-right=r, NS-straight=r, NS-right=r
            traci.trafficlight.setRedYellowGreenState(self.tl_id, "GrrrGGGrGrrrGGGr")
    
    def step(self, action):
        """
        Execute one environment step.
        
        RL STEP CYCLE:
        --------------
        1. Agent chooses action based on current state
        2. Environment executes action (set traffic light)
           - May include yellow transition if phase changes
        3. Environment simulates forward in time (decision_interval seconds)
        4. Environment observes new state
        5. Environment calculates reward
        6. Return (new_state, reward, done)
        
        SIMULATION LOOP:
        ----------------
        - Executes action (which handles yellow transition internally)
        - Advances remaining time in decision interval
        - Adds visualization delay
        - Increments timers
        
        Parameters:
        -----------
        action : int
            0 = NS green, 1 = EW green
        
        Returns:
        --------
        state : numpy array
            New state observation
        reward : float
            Reward received for this step
        done : bool
            Whether episode is finished
        info : dict
            Additional information (metrics)
        """
        # Execute action (handles yellow transition and updates current_step internally)
        self.set_action(action)
        
        # Advance simulation for remaining time in decision interval
        # (Yellow transition already simulated in set_action if phase changed)
        for _ in range(self.decision_interval):
            traci.simulationStep()
            
            # Increment timers
            self.current_step += 1
            self.time_since_last_phase_change += 1
            
            # Visualization delay: 0.7 seconds per step
            time.sleep(0.7)
        
        # Get new state after simulation
        new_state = self.get_state()
        
        # Calculate per-step reward
        reward, waiting_time, queue_length = self.calculate_reward()
        self.episode_reward += reward
        
        # Check if episode is done
        done = traci.simulation.getMinExpectedNumber() == 0
        
        # Collect metrics
        throughput = traci.simulation.getArrivedNumber()
        info = {
            "waiting_time": waiting_time,
            "queue_length": queue_length,
            "throughput": throughput,
            "action": action
        }
        
        # Store metrics
        self.episode_metrics.append({
            "step": self.current_step,
            "action": action,
            "reward": reward,
            **info
        })
        
        return new_state, reward, done, info
    
    def close(self):
        """Close SUMO simulation."""
        try:
            traci.close()
        except:
            pass


class RuleBasedAgent:
    """
    Rule-based agent for traffic signal control.
    
    IMPORTANT: This is NOT a learning agent!
    =========================================
    
    This agent uses a simple heuristic rule:
    "Give green light to the direction with more vehicles"
    
    Rule:
    -----
    - If (N + S) vehicles > (E + W) vehicles → Action 0 (NS green)
    - Otherwise → Action 1 (EW green)
    
    Why Use Rules Instead of Learning?
    -----------------------------------
    1. Simpler to implement and understand
    2. Provides a reasonable baseline
    3. Helps validate environment design
    4. No training needed
    5. Deterministic and explainable
    
    In Phase 3 (Week 3), we will replace this with Q-learning.
    """
    
    def __init__(self):
        """Initialize rule-based agent."""
        self.name = "Rule-Based Agent"
    
    def select_action(self, state):
        """
        Select action based on simple rule.
        
        STATE FORMAT:
        -------------
        state = [N_count, S_count, E_count, W_count]
        
        RULE:
        -----
        If North-South has more vehicles → prioritize NS (action 0)
        Otherwise → prioritize EW (action 1)
        
        Parameters:
        -----------
        state : numpy array
            Current state [N, S, E, W]
        
        Returns:
        --------
        action : int
            0 = NS green, 1 = EW green
        """
        # Count vehicles in North-South direction
        ns_count = state[0] + state[1]  # N + S
        
        # Count vehicles in East-West direction
        ew_count = state[2] + state[3]  # E + W
        
        # Choose direction with more vehicles
        if ns_count > ew_count:
            return 0  # North-South green
        else:
            return 1  # East-West green


def run_rl_episode(env, agent, output_csv):
    """
    Run one RL episode (complete simulation).
    
    EPISODE STRUCTURE:
    ------------------
    1. Reset environment → get initial state
    2. Loop until episode done:
       a. Agent selects action based on state
       b. Environment executes action
       c. Environment returns (new_state, reward, done, info)
       d. Log metrics
       e. Update state
    3. Save metrics and close
    
    Parameters:
    -----------
    env : TrafficEnvironment
        RL environment
    agent : RuleBasedAgent
        Decision-making agent
    output_csv : str
        Path to save metrics
    """
    print("="*60)
    print("PHASE 2: RL Environment Structure (Rule-Based Agent)")
    print("="*60)
    print(f"Agent: {agent.name}")
    print(f"Decision Interval: {env.decision_interval} seconds")
    print(f"Output: {output_csv}")
    print()
    print("Starting episode...")
    print("-"*60)
    
    # Reset environment and get initial state
    state = env.reset()
    done = False
    step_count = 0
    
    # Episode loop
    while not done:
        # Agent selects action based on current state
        action = agent.select_action(state)
        
        # Environment executes action and returns results
        new_state, reward, done, info = env.step(action)
        
        # Print progress
        action_name = "NS Green" if action == 0 else "EW Green"
        print(f"Step {step_count:3d} | "
              f"State: {state} | "
              f"Action: {action_name} | "
              f"Reward: {reward:8.1f} | "
              f"Queue: {info['queue_length']:3d} | "
              f"Throughput: {info['throughput']:4d}")
        
        # Update state for next iteration
        state = new_state
        step_count += 1
    
    # Episode finished
    env.close()
    
    # Save metrics
    save_metrics_to_csv(env.episode_metrics, output_csv)
    
    # Print summary
    print()
    print("="*60)
    print("Episode Complete!")
    print("="*60)
    print(f"Total steps: {step_count}")
    print(f"Total reward: {env.episode_reward:.2f}")
    print(f"Final throughput: {env.episode_metrics[-1]['throughput']} vehicles")
    avg_queue = sum(m['queue_length'] for m in env.episode_metrics) / len(env.episode_metrics)
    print(f"Average queue length: {avg_queue:.2f}")
    print(f"Metrics saved to: {output_csv}")
    print()


def save_metrics_to_csv(metrics, output_file):
    """Save episode metrics to CSV."""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['step', 'action', 'reward', 'waiting_time', 'queue_length', 'throughput'])
        writer.writeheader()
        writer.writerows(metrics)
    
    print(f"✓ Saved {len(metrics)} metric records")


if __name__ == "__main__":
    # Configuration
    SUMO_CONFIG = "sumo_files/config.sumocfg"
    OUTPUT_CSV = f"data/phase2_rl_structure_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    # Check if SUMO config exists
    if not os.path.exists(SUMO_CONFIG):
        print(f"Error: SUMO configuration not found: {SUMO_CONFIG}")
        print("Please ensure SUMO network is built first.")
        sys.exit(1)
    
    # Create environment and agent
    env = TrafficEnvironment(
        sumo_cfg=SUMO_CONFIG,
        decision_interval=10,  # Agent decides every 10 seconds
        yellow_duration=12       # 8 second yellow transition (EXTENDED for right-turn clearing)
    )
    
    agent = RuleBasedAgent()
    
    # Run episode
    run_rl_episode(env, agent, OUTPUT_CSV)