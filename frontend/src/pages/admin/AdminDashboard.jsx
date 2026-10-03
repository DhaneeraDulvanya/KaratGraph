import { Link } from "react-router-dom";

function AdminDashboard() {
  return (
    <div className="admin-dashboard">

      {/* Sidebar */}
      <aside className="admin-sidebar">

        <div className="dashboard-logo">
          🥋 <span>KaratGraph</span>
        </div>

        <nav className="sidebar-nav">

          <Link
            to="/admin/dashboard"
            className="nav-item active"
          >
            <span>⌂</span>
            Dashboard
          </Link>

          <Link to="#" className="nav-item">
            <span>🏆</span>
            Tournaments
          </Link>

          <Link to="#" className="nav-item">
            <span>📅</span>
            Schedules
          </Link>

          <Link to="#" className="nav-item">
            <span>🥋</span>
            Matches
          </Link>

          <Link to="#" className="nav-item">
            <span>👥</span>
            Players
          </Link>

          <Link to="#" className="nav-item">
            <span>📊</span>
            Graph Analysis
          </Link>

        </nav>

        <div className="sidebar-bottom">

          <Link to="/login" className="logout-button">
            ↪ Sign Out
          </Link>

        </div>

      </aside>


      {/* Main Content */}
      <main className="admin-main">

        {/* Header */}
        <header className="admin-header">

          <div>
            <h1>Admin Dashboard</h1>

            <p>
              Monitor tournaments, matches and generated schedules.
            </p>
          </div>

          <div className="admin-profile">

            <div className="admin-avatar">
              A
            </div>

            <div>
              <strong>Tournament Admin</strong>
              <span>Administrator</span>
            </div>

          </div>

        </header>


        {/* Statistics */}
        <section className="admin-stats-grid">

          <div className="admin-stat-card">

            <div className="admin-stat-icon">
              🏆
            </div>

            <div>
              <span>Total Tournaments</span>
              <strong>3</strong>
            </div>

          </div>


          <div className="admin-stat-card">

            <div className="admin-stat-icon">
              👥
            </div>

            <div>
              <span>Registered Players</span>
              <strong>128</strong>
            </div>

          </div>


          <div className="admin-stat-card">

            <div className="admin-stat-icon">
              🥋
            </div>

            <div>
              <span>Total Matches</span>
              <strong>64</strong>
            </div>

          </div>


          <div className="admin-stat-card">

            <div className="admin-stat-icon">
              ✓
            </div>

            <div>
              <span>Scheduled Matches</span>
              <strong>64</strong>
            </div>

          </div>

        </section>


        {/* Active Tournament */}
        <section className="admin-section">

          <div className="admin-section-header">

            <div>
              <h2>Active Tournament</h2>

              <p>
                Current tournament information
              </p>
            </div>

            <span className="admin-status">
              Active
            </span>

          </div>


          <div className="active-tournament">

            <div className="active-tournament-info">

              <div className="tournament-large-icon">
                🥋
              </div>

              <div>

                <h3>
                  SUSL Karate Championship 2026
                </h3>

                <p>
                  Sabaragamuwa University of Sri Lanka
                </p>

                <div className="tournament-meta">

                  <span>📅 20 October 2026</span>

                  <span>🥋 Kata & Kumite</span>

                  <span>👥 128 Players</span>

                </div>

              </div>

            </div>


            <Link
              to="#"
              className="schedule-button"
            >
              View Schedule
            </Link>

          </div>

        </section>


        {/* Scheduling Overview */}
        <section className="admin-section">

          <div className="admin-section-header">

            <div>

              <h2>Scheduling Overview</h2>

              <p>
                Graph-based tournament scheduling statistics
              </p>

            </div>

            <Link
              to="#"
              className="view-link"
            >
              View Analysis
            </Link>

          </div>


          <div className="analysis-grid">

            <div className="analysis-card">

              <span className="analysis-label">
                Graph Vertices
              </span>

              <strong>64</strong>

              <p>
                Matches represented as vertices
              </p>

            </div>


            <div className="analysis-card">

              <span className="analysis-label">
                Conflict Edges
              </span>

              <strong>82</strong>

              <p>
                Match conflicts identified
              </p>

            </div>


            <div className="analysis-card">

              <span className="analysis-label">
                Colours Used
              </span>

              <strong>8</strong>

              <p>
                Time slots generated
              </p>

            </div>


            <div className="analysis-card">

              <span className="analysis-label">
                Conflicts Remaining
              </span>

              <strong className="success-number">
                0
              </strong>

              <p>
                Scheduling conflicts
              </p>

            </div>

          </div>

        </section>


        {/* Schedule Preview */}
        <section className="admin-section">

          <div className="admin-section-header">

            <div>

              <h2>Today's Schedule</h2>

              <p>
                Generated tournament schedule
              </p>

            </div>

            <Link
              to="#"
              className="view-link"
            >
              View Full Schedule
            </Link>

          </div>


          <div className="schedule-table-wrapper">

            <table className="schedule-table">

              <thead>

                <tr>
                  <th>Time</th>
                  <th>Tatami</th>
                  <th>Match</th>
                  <th>Category</th>
                  <th>Players</th>
                  <th>Status</th>
                </tr>

              </thead>

              <tbody>

                <tr>

                  <td>09:00 AM</td>

                  <td>Tatami 1</td>

                  <td>M001</td>

                  <td>Kumite -67kg</td>

                  <td>
                    Kasun vs Nimal
                  </td>

                  <td>
                    <span className="schedule-status upcoming">
                      Upcoming
                    </span>
                  </td>

                </tr>


                <tr>

                  <td>09:00 AM</td>

                  <td>Tatami 2</td>

                  <td>M002</td>

                  <td>Kumite -60kg</td>

                  <td>
                    Amal vs Sahan
                  </td>

                  <td>
                    <span className="schedule-status upcoming">
                      Upcoming
                    </span>
                  </td>

                </tr>


                <tr>

                  <td>09:10 AM</td>

                  <td>Tatami 1</td>

                  <td>M003</td>

                  <td>Kata</td>

                  <td>
                    Ruwan vs Tharindu
                  </td>

                  <td>
                    <span className="schedule-status upcoming">
                      Upcoming
                    </span>
                  </td>

                </tr>


                <tr>

                  <td>09:10 AM</td>

                  <td>Tatami 2</td>

                  <td>M004</td>

                  <td>Kumite -75kg</td>

                  <td>
                    Dilan vs Chamod
                  </td>

                  <td>
                    <span className="schedule-status upcoming">
                      Upcoming
                    </span>
                  </td>

                </tr>

              </tbody>

            </table>

          </div>

        </section>

      </main>

    </div>
  );
}

export default AdminDashboard;