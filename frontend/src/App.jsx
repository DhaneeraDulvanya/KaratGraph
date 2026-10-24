
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
  useParams,
} from "react-router-dom";

import Login from "./pages/auth/Login";
import Register from "./pages/auth/Register";
import PlayerDashboard from "./pages/player/PlayerDashboard";
import AdminDashboard from "./pages/admin/AdminDashboard";
import TournamentSchedule from "./pages/TournamentSchedule";

function TournamentScheduleRoute() {
  const { tournamentId } = useParams();

  // Update these to use your application's actual auth state.
  const token = localStorage.getItem("access_token");
  const userRole = localStorage.getItem("role");

  if (!token) {
    return <Navigate to="/login" replace />;
  }

  return (
    <TournamentSchedule
      tournamentId={tournamentId}
      token={token}
      isAdmin={userRole === "admin"}
    />
  );
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/"
          element={<Navigate to="/login" replace />}
        />

        {/* Authentication */}
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        {/* Player */}
        <Route
          path="/player/dashboard"
          element={<PlayerDashboard />}
        />

        {/* Admin */}
        <Route
          path="/admin/dashboard"
          element={<AdminDashboard />}
        />

        {/* Tournament schedule and conflict graph */}
        <Route
          path="/tournaments/:tournamentId/schedule"
          element={<TournamentScheduleRoute />}
        />

        <Route
          path="*"
          element={<Navigate to="/login" replace />}
        />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
