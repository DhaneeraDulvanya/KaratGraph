import { Link } from "react-router-dom";
import { useEffect, useState } from "react";
import { checkBackend } from "../../services/api";

function PlayerDashboard() {
  const [backendStatus, setBackendStatus] = useState("");

  useEffect(() => {
    checkBackend()
      .then((data) => {
        setBackendStatus(data.status);
      })
      .catch((error) => {
        console.error(error);
        setBackendStatus("Backend connection failed");
      });
  }, []);

  return (
    <div className="player-dashboard">

      {/* Sidebar */}
      <aside className="player-sidebar">

        <div className="dashboard-logo">
          🥋 <span>KaratGraph</span>
        </div>

        <nav className="sidebar-nav">

          <Link to="/player/dashboard" className="nav-item active">
            <span>⌂</span>
            Dashboard
          </Link>

          <Link to="#" className="nav-item">
            <span>🏆</span>
            Tournaments
          </Link>

          <Link to="#" className="nav-item">
            <span>📋</span>
            My Registrations
          </Link>

          <Link to="#" className="nav-item">
            <span>🥋</span>
            My Matches
          </Link>

          <Link to="#" className="nav-item">
            <span>📅</span>
            Schedule
          </Link>

          <Link to="#" className="nav-item">
            <span>👤</span>
            Profile
          </Link>

        </nav>

        <div className="sidebar-bottom">
          <Link to="/login" className="logout-button">
            ↪ Sign Out
          </Link>
        </div>

      </aside>


      {/* Main Content */}
      <main className="player-main">

        {/* Top Bar */}
        <header className="player-header">

          <div>
            <p className="backend-status">
              {backendStatus}
            </p>

            <p>
              Manage your Karate tournaments and matches.
            </p>
          </div>

          <div className="player-profile">

            <div className="profile-avatar">
              K
            </div>

            <div>
              <strong>Kasun Perera</strong>
              <span>Player</span>
            </div>

          </div>

        </header>


        {/* Statistics */}
        <section className="stats-grid">

          <div className="stat-card">

            <div className="stat-icon">
              🏆
            </div>

            <div>
              <span>Registered</span>
              <strong>3</strong>
            </div>

          </div>


          <div className="stat-card">

            <div className="stat-icon">
              🥋
            </div>

            <div>
              <span>Upcoming Matches</span>
              <strong>2</strong>
            </div>

          </div>


          <div className="stat-card">

            <div className="stat-icon">
              📅
            </div>

            <div>
              <span>Published Schedules</span>
              <strong>2</strong>
            </div>

          </div>


          <div className="stat-card">

            <div className="stat-icon">
              ✓
            </div>

            <div>
              <span>Completed Matches</span>
              <strong>5</strong>
            </div>

          </div>

        </section>


        {/* Upcoming Match */}
        <section className="dashboard-section">

          <div className="section-header">

            <div>
              <h2>My Upcoming Match</h2>

              <p>
                Your next scheduled Karate match
              </p>
            </div>

            <Link to="#" className="view-link">
              View All
            </Link>

          </div>


          <div className="upcoming-match">

            <div className="match-info">

              <span className="match-label">
                SUSL Karate Championship 2026
              </span>

              <h3>Kumite — Men's -67kg</h3>

              <div className="match-competitors">

                <div className="competitor">
                  <div className="competitor-avatar">
                    K
                  </div>

                  <strong>Kasun Perera</strong>
                </div>

                <span className="vs">
                  VS
                </span>

                <div className="competitor">
                  <div className="competitor-avatar opponent">
                    N
                  </div>

                  <strong>Nimal Silva</strong>
                </div>

              </div>

            </div>


            <div className="match-time">

              <div>
                <span>Date</span>
                <strong>20 Oct 2026</strong>
              </div>

              <div>
                <span>Time</span>
                <strong>09:00 AM</strong>
              </div>

              <div>
                <span>Tatami</span>
                <strong>1</strong>
              </div>

            </div>

          </div>

        </section>


        {/* Available Tournaments */}
        <section className="dashboard-section">

          <div className="section-header">

            <div>
              <h2>Available Tournaments</h2>

              <p>
                Find tournaments and register to participate.
              </p>
            </div>

            <Link to="#" className="view-link">
              View All
            </Link>

          </div>


          <div className="tournament-grid">

            {/* Tournament 1 */}
            <div className="tournament-card">

              <div className="tournament-card-top">

                <span className="tournament-status">
                  Registration Open
                </span>

                <span className="tournament-icon">
                  🥋
                </span>

              </div>

              <h3>
                SUSL Karate Championship 2026
              </h3>

              <div className="tournament-details">

                <span>📅 20 Oct 2026</span>

                <span>📍 Sabaragamuwa University</span>

                <span>🥋 Kata & Kumite</span>

              </div>

              <button className="register-button">
                View & Register
              </button>

            </div>


            {/* Tournament 2 */}
            <div className="tournament-card">

              <div className="tournament-card-top">

                <span className="tournament-status">
                  Registration Open
                </span>

                <span className="tournament-icon">
                  🏆
                </span>

              </div>

              <h3>
                Inter University Karate Championship
              </h3>

              <div className="tournament-details">

                <span>📅 05 Nov 2026</span>

                <span>📍 Colombo</span>

                <span>🥋 Kumite</span>

              </div>

              <button className="register-button">
                View & Register
              </button>

            </div>


            {/* Tournament 3 */}
            <div className="tournament-card">

              <div className="tournament-card-top">

                <span className="tournament-status">
                  Registration Open
                </span>

                <span className="tournament-icon">
                  🥇
                </span>

              </div>

              <h3>
                Sri Lanka Open Karate Championship
              </h3>

              <div className="tournament-details">

                <span>📅 18 Nov 2026</span>

                <span>📍 Colombo</span>

                <span>🥋 Kata & Kumite</span>

              </div>

              <button className="register-button">
                View & Register
              </button>

            </div>

          </div>

        </section>


        {/* Recent Registrations */}
        <section className="dashboard-section">

          <div className="section-header">

            <div>
              <h2>My Recent Registrations</h2>

              <p>
                Your latest tournament registrations.
              </p>
            </div>

          </div>


          <div className="registration-table-wrapper">

            <table className="registration-table">

              <thead>
                <tr>
                  <th>Tournament</th>
                  <th>Category</th>
                  <th>Weight</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>

                <tr>
                  <td>
                    SUSL Karate Championship 2026
                  </td>

                  <td>Kumite</td>

                  <td>-67 kg</td>

                  <td>
                    <span className="status confirmed">
                      Confirmed
                    </span>
                  </td>
                </tr>

                <tr>
                  <td>
                    Inter University Karate Championship
                  </td>

                  <td>Kumite</td>

                  <td>-67 kg</td>

                  <td>
                    <span className="status pending">
                      Pending
                    </span>
                  </td>
                </tr>

                <tr>
                  <td>
                    Sri Lanka Open Karate Championship
                  </td>

                  <td>Kata</td>

                  <td>Individual</td>

                  <td>
                    <span className="status confirmed">
                      Confirmed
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

export default PlayerDashboard;