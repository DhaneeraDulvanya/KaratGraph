import { Link } from "react-router-dom";

function Login() {
  return (
    <div className="auth-page">
      <div className="auth-container">

        {/* Left Side */}
        <div className="auth-info">
          <div className="logo">
            🥋 <span>KaratGraph</span>
          </div>

          <h1>
            Smart Karate
            <br />
            Tournament Scheduling
          </h1>

          <p>
            A graph theory based system for managing karate
            tournaments and generating conflict-free schedules.
          </p>

          <div className="feature-list">
            <div>
              <span>✓</span>
              Easy tournament registration
            </div>

            <div>
              <span>✓</span>
              Intelligent match scheduling
            </div>

            <div>
              <span>✓</span>
              Graph-based conflict management
            </div>
          </div>
        </div>

        {/* Login Form */}
        <div className="auth-card">

          <h2>Welcome Back</h2>

          <p className="auth-subtitle">
            Sign in to continue to KaratGraph
          </p>

          <form>

            <div className="form-group">
              <label>Email Address</label>

              <input
                type="email"
                placeholder="Enter your email"
              />
            </div>

            <div className="form-group">
              <label>Password</label>

              <input
                type="password"
                placeholder="Enter your password"
              />
            </div>

            <div className="form-options">
              <label className="remember">
                <input type="checkbox" />
                Remember me
              </label>

              <a href="#" className="forgot-password">
                Forgot password?
              </a>
            </div>

            <button type="submit" className="primary-button">
              Sign In
            </button>

          </form>

          <div className="auth-footer">
            Don't have an account?

            <Link to="/register">
              Create Account
            </Link>
          </div>

        </div>

      </div>
    </div>
  );
}

export default Login;