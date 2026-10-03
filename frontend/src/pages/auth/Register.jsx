import { Link } from "react-router-dom";

function Register() {
  return (
    <div className="auth-page">
      <div className="auth-container">

        {/* Left Side */}
        <div className="auth-info">

          <div className="logo">
            🥋 <span>KaratGraph</span>
          </div>

          <h1>
            Join Your Next
            <br />
            Karate Tournament
          </h1>

          <p>
            Create your player account and register for
            karate tournaments through KaratGraph.
          </p>

          <div className="feature-list">

            <div>
              <span>✓</span>
              Create your player profile
            </div>

            <div>
              <span>✓</span>
              Register for tournaments
            </div>

            <div>
              <span>✓</span>
              Track your matches and schedule
            </div>

          </div>

        </div>

        {/* Register Form */}
        <div className="auth-card">

          <h2>Create Account</h2>

          <p className="auth-subtitle">
            Register as a Karate player
          </p>

          <form>

            <div className="form-group">
              <label>Full Name</label>

              <input
                type="text"
                placeholder="Enter your full name"
              />
            </div>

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
                placeholder="Create a password"
              />
            </div>

            <div className="form-group">
              <label>Confirm Password</label>

              <input
                type="password"
                placeholder="Confirm your password"
              />
            </div>

            <button
              type="submit"
              className="primary-button"
            >
              Create Account
            </button>

          </form>

          <div className="auth-footer">
            Already have an account?

            <Link to="/login">
              Sign In
            </Link>
          </div>

        </div>

      </div>
    </div>
  );
}

export default Register;