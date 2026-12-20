# Project Mission: PP Drone

## 1. Mission Statement

Design, manufacture, and fly my first quadcopter as a hands-on engineering project focused on learning modern prototyping workflows, AI-assisted engineering, and additive manufacturing.

The primary goal is to develop a functional, remotely controlled quadcopter capable of stable flight and hovering. The project will serve as a baseline platform for future exploration of multirotor and aircraft propulsion systems, including increased speed, payload integration, and performance optimization.

## 2. Objectives

- Gain an immersive, end-to-end engineering development experience, from concept definition through physical testing.
- Develop practical experience with rapid prototyping, 3D printing, hardware integration, and iterative design.
- Establish an efficient AI-assisted engineering workflow using tools such as Codex for research, programming, analysis, and documentation.
- Learn the fundamentals of electric propulsion, embedded electronics, flight dynamics, and feedback control.
- Develop a custom PID-based flight-control system with AI-assisted software development.
- Collect experimental data, evaluate system performance, and use test results to inform subsequent design iterations.
- Build familiarity with engineering simulation environments, particularly MATLAB, and compare numerical predictions against physical test data.
- Develop disciplined engineering habits in preparation for my Structural Analysis internship at Anduril Industries.

## 3. Required Functionality

The completed quadcopter must:

- Achieve and maintain stable hovering flight.
- Support remote pilot control through a wireless transmitter.
- Provide independent control of the three rotational axes: roll, pitch, and yaw.
- Support controlled vertical movement and directional translation.
- Incorporate an IMU-based sensing and feedback system for flight stabilization.
- Use appropriately rated, commercially available electronic components.
- Incorporate safe startup, disarming, and motor shutdown functionality.

## 4. Constraints

### Budget

- Target total project budget: $300.

### Size and Weight

- No strict dimensional requirements.
- Prioritize simplicity of construction, component availability, and ease of assembly.

### Materials and Components

- Primarily 3D-printed structural components using PLA for the initial prototype.
- All primary electronic components should be commercially available, off-the-shelf hardware.
- Prioritize accessible components with established documentation and community support.

### Software and Hardware

- Develop a custom PID-based flight-control implementation with AI-assisted coding.
- Use commercially available electronics, including motors, ESCs, IMU, flight controller hardware, and radio components as appropriate.
- Maintain modularity between hardware, firmware, and analysis tools.

### Schedule

- Target development timeline: 1–3 months.

### Simulation and Analysis

- Develop a numerical simulation of the quadcopter in MATLAB or a comparable environment.
- Model relevant system dynamics, including motor response, thrust, and rotational motion.
- Compare simulated predictions against experimental measurements.
- Use discrepancies between simulation and physical testing to improve the model and inform design iterations.

## 5. Non-Goals

- Autonomous navigation or waypoint following.
- Advanced computer vision or obstacle avoidance.
- Long-range flight capabilities.
- Commercial-grade or production-ready hardware.
- Optimizing every aspect of aerodynamic or propulsion performance in the initial prototype.

The priority is a functional, understandable, and expandable learning platform rather than a highly optimized aircraft.

## 6. Definition of Success

The project will be considered successful when:

- A complete physical prototype has been designed, assembled, and tested.
- The quadcopter achieves stable, controlled flight and maintains a hover.
- Remote pilot commands reliably produce the intended roll, pitch, yaw, and vertical responses.
- A PID-based stabilization system is implemented and demonstrated.
- The system's performance is characterized through experimental data collection.
- A numerical simulation has been developed and compared against physical test results.
- At least one meaningful design iteration has been completed using engineering analysis and experimental findings.
- The project is documented sufficiently to support future modifications and development.

Specific flight-performance targets, including flight duration, maximum velocity, and response characteristics, will be established during the requirements and feasibility phase.

## 7. Initial Thoughts & Ideas

- Use a modular 3D-printed frame that allows components and structural configurations to be easily modified.
- Begin with a relatively simple four-motor architecture using brushless motors and individual or integrated ESCs.
- Investigate commercially available flight-controller hardware and the feasibility of implementing custom stabilization software.
- Develop a Python/MATLAB-based analysis tool for propulsion performance and flight dynamics.
- Use AI agents as engineering collaborators for research, coding, calculations, documentation, and iterative development.
- Establish a repeatable workflow for requirements definition, design, simulation, manufacturing, and verification.

## 8. Open Questions

### Electrical Engineering and Electronics

- Determine the appropriate electronic architecture and how the various components interface.
- Understand motor selection, ESC operation, battery sizing, power distribution, and voltage regulation.
- Determine the appropriate microcontroller, IMU, and flight-controller architecture.
- Develop familiarity with wiring diagrams, electrical schematics, and basic circuit troubleshooting.

### Flight Controls

- Determine the appropriate flight-control architecture.
- Understand how IMU measurements are processed into orientation estimates.
- Develop and tune PID controllers for stable flight.
- Determine the appropriate balance between custom software and existing flight-controller firmware.

### Mechanical Design

- Determine an appropriate frame configuration, motor mounting arrangement, and structural layout.
- Evaluate the suitability of PLA for the initial prototype, particularly around motor mounts and vibration-sensitive components.
- Identify structural failure modes and opportunities for design improvement.

### Simulation and Validation

- Determine the appropriate level of physical modeling for the initial simulation.
- Identify measurable parameters that can be compared between simulation and physical testing.
- Establish a process for collecting and analyzing experimental flight data.

### Project Execution

- Establish an efficient AI-assisted development workflow.
- Identify appropriate tools for CAD automation, software development, simulation, and data analysis.
- Determine the component procurement strategy within the project budget.

---

**Project Lead:** Warren Schindler

**Date Initiated:** December 19, 2026

**Status:** Concept / Research / Development / Testing / Complete
