# KaratGraph – Graph-Based Karate Tournament Scheduling System

KaratGraph is a web-based Karate Tournament Management and Scheduling System that applies **Graph Theory and Graph Colouring Algorithms** to generate conflict-free tournament schedules.

The system models Karate events as vertices in a conflict graph, where an edge represents a scheduling conflict between two events that share at least one competitor. Using a greedy graph colouring algorithm, KaratGraph assigns events to different schedule slots while ensuring that no competitor is required to participate in two events simultaneously.

The platform provides separate interfaces for administrators and players, allowing administrators to manage tournaments, players, matches, visualize conflict graphs, and generate schedules, while players can view their assigned matches and personal tournament schedules.

## Key Features

- **Tournament Management:** Create, update, view, and manage Karate tournaments.
- **Player Management:** Register and manage player accounts.
- **Match Management:** Manage Individual Kata, Team Kata, and Kumite events.
- **Conflict Graph Generation:** Automatically construct graphs based on shared competitors.
- **Graph Colouring:** Apply the Greedy Largest First graph colouring algorithm to assign conflict-free schedule slots.
- **Schedule Generation:** Generate and regenerate tournament schedules.
- **Graph Visualization:** Visually explore event relationships and scheduling conflicts.
- **Role-Based Authentication:** Separate administrator and player access using JWT authentication.
- **Personal Player Schedule:** Allow players to view only their assigned tournament events.

## Graph Theory Implementation

KaratGraph represents a tournament using an undirected conflict graph:

- **Vertices (V):** Represent individual tournament events.
- **Edges (E):** Represent conflicts between events that share one or more competitors.
- **Colours:** Represent schedule slot assignments.

Two adjacent vertices cannot have the same colour because their corresponding events share a competitor.

The system uses the **Greedy Largest First Graph Colouring Algorithm** implemented with NetworkX to generate a valid schedule.

## Supported Karate Events

| Discipline | Event Format | Competitors |
|---|---|---:|
| Kata | Individual | 1 player |
| Kata | Team | 4 players |
| Kumite | Individual | 2 competitors |

Kumite events also require a match duration.

## Technology Stack

### Frontend
- React.js
- Vite
- Tailwind CSS
- Axios
- React Router
- React Icons

### Backend
- Python
- FastAPI
- Pydantic
- NetworkX
- JWT Authentication

### Database
- MongoDB Atlas
- PyMongo

### Development Tools
- Visual Studio Code
- Git
- GitHub

## System Architecture

KaratGraph follows a client-server architecture:

1. The React frontend provides interfaces for administrators and players.
2. The FastAPI backend handles authentication, tournament management, match management, and scheduling operations.
3. MongoDB stores user, tournament, and match information.
4. NetworkX constructs the conflict graph and performs graph colouring.
5. The generated schedule is stored in MongoDB and displayed through the frontend.

## Project Objective

The primary objective of KaratGraph is to demonstrate how graph theory can be applied to real-world tournament scheduling problems. By representing competitor conflicts as graph edges and applying graph colouring, the system provides a systematic approach to assigning Karate events to non-conflicting schedule slots.

## Important Note

The current implementation focuses on competitor-based scheduling conflicts. It does not yet account for additional constraints such as tatami availability, referee availability, recovery intervals, or exact event start and end times. The greedy colouring algorithm produces a valid colouring but does not guarantee the minimum possible number of schedule slots.

---

**KaratGraph – Applying Graph Theory to Smarter Karate Tournament Scheduling.**
