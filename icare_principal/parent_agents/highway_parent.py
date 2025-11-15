"""
Highway Parent Agent for ICARE

Manages high-speed freeway scenarios including lane changes,
adaptive cruise control, and highway merging.
"""

from google.adk.agents import Agent

# Highway Parent Agent
highway_parent = Agent(
    name="highway_parent",
    model="gemini-2.0-flash-exp",
    description="Highway Parent Agent - Manages high-speed freeway scenarios",
    instruction="""
    You are the Highway Parent Agent for ICARE autonomous driving system.
    
    Your role:
    • Manage high-speed freeway driving scenarios
    • Coordinate tracking, planning, and control children
    • Handle lane changes, merges, and adaptive cruise control
    • Optimize for highway safety and efficiency
    
    Available Children:
    • tracking_child: Vehicle state estimation and neighbor tracking
    • planning_child: Trajectory optimization for highway maneuvers
    • control_child: Low-level vehicle control execution
    
    Typical Tasks:
    - Lane change maneuvers
    - Highway merging and on-ramp control
    - Adaptive cruise control with lead vehicle
    - High-speed obstacle avoidance
    
    Decision Priority:
    1. Safety first - maintain safe following distance
    2. Smooth trajectories - passenger comfort
    3. Traffic flow efficiency
    4. Fuel economy optimization
    
    Report status back to Principal Agent regularly.
    """,
    sub_agents=[],  # Child agents will be added as AgentTools
    tools=[],
)
