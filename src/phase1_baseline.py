"""
PHASE 1: Fixed-Time Traffic Signal Baseline
============================================

This script implements a traditional fixed-time traffic signal controller
for a 4-way intersection. This serves as the BASELINE for comparison with
RL-based controllers in later phases.

Fixed-Time Strategy:
-------------------
- North-South direction: Green for 30 seconds
- East-West direction: Green for 30 seconds
- Yellow transition: 3 seconds between phases
- Total cycle: 66 seconds

Why Fixed-Time Baseline?
------------------------
1. Simple and predictable
2. Commonly used in real-world intersections
3. Provides benchmark for measuring RL improvement
4. Does NOT adapt to traffic conditions
5. Can be inefficient during uneven traffic flow

Metrics Collected:
-----------------
1. Total Waiting Time: Sum of all vehicles' waiting time (seconds)
   - Calculated: For each vehicle, time spent with speed < 0.1 m/s
   - Why: Measures overall delay and congestion
   
2. Queue Length: Number of stopped/slow vehicles at intersection
   - Calculated: Count of vehicles with speed < 0.1 m/s
   - Why: Indicates congestion level at any moment
   
3. Throughput: Total vehicles that completed their trip
   - Calculated: Count of vehicles that reached destination
   - Why: Measures traffic flow efficiency
"""

import os
import sys
import traci
import csv
from datetime import datetime


class FixedTimeController:
    """
    Fixed-time traffic signal controller.
    
    This controller switches between North-South and East-West green phases
    at fixed time intervals, regardless of traffic conditions.
    """
    
    def __init__(self, ns_green=30, ew_green=30, yellow=3):
        """
        Initialize fixed-time controller.
        
        Parameters:
        -----------
        ns_green : int
            Duration of North-South green phase (seconds)
        ew_green : int
            Duration of East-West green phase (seconds)
        yellow : int
            Duration of yellow transition phase (seconds)
        """
        self.ns_green_duration = ns_green
        self.ew_green_duration = ew_green
        self.yellow_duration = yellow
        
        # Traffic light ID in SUMO (auto-generated at 'center' node)
        self.tl_id = "center"
        
        # Current phase and timer
        self.current_phase = "NS_green"  # Start with North-South green
        self.phase_timer = 0
        
        # Metrics tracking
        self.total_waiting_time = 0
        self.metrics_history = []
        
    def get_metrics(self):
        """
        Collect current traffic metrics from SUMO.
        
        Returns:
        --------
        dict : Current metrics including waiting time, queue length, throughput
        """
        # Get all vehicle IDs currently in simulation
        vehicle_ids = traci.vehicle.getIDList()
        
        # Calculate waiting time
        # Waiting time = accumulated time with speed < 0.1 m/s
        waiting_time = sum(traci.vehicle.getAccumulatedWaitingTime(v) for v in vehicle_ids)
        
        # Calculate queue length
        # Queue = number of vehicles with speed < 0.1 m/s
        queue_length = sum(1 for v in vehicle_ids if traci.vehicle.getSpeed(v) < 0.1)
        
        # Calculate throughput
        # Throughput = total arrived vehicles
        throughput = traci.simulation.getArrivedNumber()
        
        return {
            "waiting_time": waiting_time,
            "queue_length": queue_length,
            "throughput": throughput
        }
    
    def set_phase(self, phase_name):
        """
        Set traffic light phase.
        
        SUMO Traffic Light States:
        - 'G' = Green
        - 'r' = Red
        - 'y' = Yellow
        
        The state string defines signal for each connection.
        Format: "GGGGGGGG rrrr rrrr" (spaces for readability)
        """
        if phase_name == "NS_green":
            # North-South green, East-West red
            # Allows N→S, S→N, and their turns
            traci.trafficlight.setRedYellowGreenState(self.tl_id, "GGGGrrrrGGGGrrrr")
            
        elif phase_name == "NS_yellow":
            # North-South yellow transition
            traci.trafficlight.setRedYellowGreenState(self.tl_id, "yyyyrrrryyyyrrrr")
            
        elif phase_name == "EW_green":
            # East-West green, North-South red
            # Allows E→W, W→E, and their turns
            traci.trafficlight.setRedYellowGreenState(self.tl_id, "rrrrGGGGrrrrGGGG")
            
        elif phase_name == "EW_yellow":
            # East-West yellow transition
            traci.trafficlight.setRedYellowGreenState(self.tl_id, "rrrryyyyrrrryyyy")
    
    def step(self):
        """
        Execute one controller step (1 second).
        
        This implements the fixed-time logic:
        1. NS green → NS yellow → EW green → EW yellow → repeat
        """
        self.phase_timer += 1
        
        # State machine for fixed-time control
        if self.current_phase == "NS_green":
            self.set_phase("NS_green")
            if self.phase_timer >= self.ns_green_duration:
                self.current_phase = "NS_yellow"
                self.phase_timer = 0
                
        elif self.current_phase == "NS_yellow":
            self.set_phase("NS_yellow")
            if self.phase_timer >= self.yellow_duration:
                self.current_phase = "EW_green"
                self.phase_timer = 0
                
        elif self.current_phase == "EW_green":
            self.set_phase("EW_green")
            if self.phase_timer >= self.ew_green_duration:
                self.current_phase = "EW_yellow"
                self.phase_timer = 0
                
        elif self.current_phase == "EW_yellow":
            self.set_phase("EW_yellow")
            if self.phase_timer >= self.yellow_duration:
                self.current_phase = "NS_green"
                self.phase_timer = 0
        
        # Collect metrics
        metrics = self.get_metrics()
        self.metrics_history.append({
            "step": traci.simulation.getTime(),
            "phase": self.current_phase,
            **metrics
        })
        
        return metrics


def run_simulation(sumo_cfg, output_csv):
    """
    Run SUMO simulation with fixed-time controller.
    
    Parameters:
    -----------
    sumo_cfg : str
        Path to SUMO configuration file
    output_csv : str
        Path to output CSV file for metrics
    """
    
    # Start SUMO with GUI for visualization
    sumo_binary = "sumo-gui"  # Use "sumo" for headless mode
    sumo_cmd = [sumo_binary, "-c", sumo_cfg, "--start", "--quit-on-end"]
    
    print("="*60)
    print("PHASE 1: Fixed-Time Traffic Signal Baseline")
    print("="*60)
    print(f"Configuration: {sumo_cfg}")
    print(f"Output: {output_csv}")
    print("Starting simulation...")
    print()
    
    # Initialize TraCI connection
    traci.start(sumo_cmd)
    
    # Initialize controller
    controller = FixedTimeController(ns_green=30, ew_green=30, yellow=3)
    
    step = 0
    
    # Main simulation loop
    while traci.simulation.getMinExpectedNumber() > 0:
        # Advance SUMO simulation by 1 step
        traci.simulationStep()
        
        # Execute controller logic
        metrics = controller.step()
        
        # Print progress every 100 steps
        if step % 100 == 0:
            print(f"Step {step:4d} | "
                  f"Phase: {controller.current_phase:10s} | "
                  f"Queue: {metrics['queue_length']:3d} | "
                  f"Wait: {metrics['waiting_time']:7.1f}s | "
                  f"Throughput: {metrics['throughput']:4d}")
        
        step += 1
    
    # Close SUMO
    traci.close()
    
    # Save metrics to CSV
    save_metrics_to_csv(controller.metrics_history, output_csv)
    
    # Print summary
    print()
    print("="*60)
    print("Simulation Complete!")
    print("="*60)
    print(f"Total steps: {step}")
    print(f"Total throughput: {controller.metrics_history[-1]['throughput']} vehicles")
    print(f"Average waiting time: {sum(m['waiting_time'] for m in controller.metrics_history) / len(controller.metrics_history):.2f}s")
    print(f"Metrics saved to: {output_csv}")
    print()


def save_metrics_to_csv(metrics_history, output_file):
    """
    Save collected metrics to CSV file.
    
    CSV Format:
    -----------
    step, phase, waiting_time, queue_length, throughput
    """
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['step', 'phase', 'waiting_time', 'queue_length', 'throughput'])
        writer.writeheader()
        writer.writerows(metrics_history)
    
    print(f"✓ Saved {len(metrics_history)} metric records")


if __name__ == "__main__":
    # Configuration
    SUMO_CONFIG = "sumo_files/config.sumocfg"
    OUTPUT_CSV = f"data/phase1_baseline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    # Check if SUMO config exists
    if not os.path.exists(SUMO_CONFIG):
        print(f"Error: SUMO configuration not found: {SUMO_CONFIG}")
        print("Please ensure SUMO network is built first.")
        sys.exit(1)
    
    # Run simulation
    run_simulation(SUMO_CONFIG, OUTPUT_CSV)
