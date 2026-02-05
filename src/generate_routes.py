"""
SUMO Traffic Route Generator
=============================

This script generates random vehicle routes for the 4-way intersection.

Traffic Pattern:
- Random departure times (Poisson distribution)
- Random routes between all directions
- Configurable traffic density

The generated routes simulate realistic urban traffic with:
- Vehicles arriving at random intervals
- Different destinations (N→S, E→W, etc.)
- Variable flow rates
"""

import random
import xml.etree.ElementTree as ET


def generate_routes(output_file, num_vehicles=1000, max_time=3600):
    """
    Generate random vehicle routes for SUMO simulation.
    
    Parameters:
    -----------
    output_file : str
        Path to output route file
    num_vehicles : int
        Total number of vehicles to generate
    max_time : int
        Maximum simulation time in seconds
        
    Route Structure:
    ---------------
    Each vehicle has:
    - Unique ID
    - Departure time (randomly distributed)
    - Route (random origin-destination pair)
    """
    
    # Define all possible routes (origin → destination)
    # Format: (from_edge, to_edge, route_id)
    routes = [
        # North routes
        ("N_in", "S_out", "N_to_S"),  # North → South (straight)
        ("N_in", "E_out", "N_to_E"),  # North → East (right)
        ("N_in", "W_out", "N_to_W"),  # North → West (left)
        
        # South routes
        ("S_in", "N_out", "S_to_N"),  # South → North (straight)
        ("S_in", "E_out", "S_to_E"),  # South → East (left)
        ("S_in", "W_out", "S_to_W"),  # South → West (right)
        
        # East routes
        ("E_in", "W_out", "E_to_W"),  # East → West (straight)
        ("E_in", "N_out", "E_to_N"),  # East → North (left)
        ("E_in", "S_out", "E_to_S"),  # East → South (right)
        
        # West routes
        ("W_in", "E_out", "W_to_E"),  # West → East (straight)
        ("W_in", "N_out", "W_to_N"),  # West → North (right)
        ("W_in", "S_out", "W_to_S"),  # West → South (left)
    ]
    
    # Create XML root
    root = ET.Element("routes")
    root.set("xmlns:xsi", "http://www.w3.org/2001/XMLSchema-instance")
    root.set("xsi:noNamespaceSchemaLocation", "http://sumo.dlr.de/xsd/routes_file.xsd")
    
    # Define vehicle type (standard car)
    vtype = ET.SubElement(root, "vType")
    vtype.set("id", "car")
    vtype.set("accel", "2.6")      # Acceleration: 2.6 m/s²
    vtype.set("decel", "4.5")      # Deceleration: 4.5 m/s²
    vtype.set("sigma", "0.5")      # Driver imperfection
    vtype.set("length", "5.0")     # Vehicle length: 5 meters
    vtype.set("maxSpeed", "13.89") # Max speed: 50 km/h
    
    # Define all route elements
    route_dict = {}
    for from_edge, to_edge, route_id in routes:
        route_elem = ET.SubElement(root, "route")
        route_elem.set("id", route_id)
        route_elem.set("edges", f"{from_edge} {to_edge}")
        route_dict[route_id] = route_elem
    
    # Generate vehicles with random departure times
    # Using Poisson-distributed arrival times for realistic traffic
    departure_times = sorted([random.uniform(0, max_time) for _ in range(num_vehicles)])
    
    for i, depart_time in enumerate(departure_times):
        # Select random route
        from_edge, to_edge, route_id = random.choice(routes)
        
        # Create vehicle element
        vehicle = ET.SubElement(root, "vehicle")
        vehicle.set("id", f"veh_{i}")
        vehicle.set("type", "car")
        vehicle.set("route", route_id)
        vehicle.set("depart", f"{depart_time:.2f}")
        vehicle.set("departLane", "best")  # Choose best available lane
        vehicle.set("departSpeed", "max")  # Start at max speed
    
    # Write to file with pretty formatting
    tree = ET.ElementTree(root)
    ET.indent(tree, space="    ")
    tree.write(output_file, encoding="UTF-8", xml_declaration=True)
    
    print(f"✓ Generated {num_vehicles} vehicles")
    print(f"✓ Simulation time: {max_time} seconds")
    print(f"✓ Output: {output_file}")


if __name__ == "__main__":
    # Generate route file in sumo_files directory
    output_path = "sumo_files/traffic.rou.xml"
    
    # Generate 1000 vehicles over 1 hour (3600 seconds)
    # This creates moderate traffic density
    generate_routes(
        output_file=output_path,
        num_vehicles=1000,
        max_time=3600
    )
