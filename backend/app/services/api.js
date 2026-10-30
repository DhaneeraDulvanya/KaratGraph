const API_URL = "http://127.0.0.1:8000";


export async function checkBackend() {

  const response = await fetch(
    `${API_URL}/api/health`
  );

  if (!response.ok) {
    throw new Error("Backend request failed");
  }

  return response.json();
}


export async function registerPlayer(
  name,
  email,
  password
) {

  const response = await fetch(
    `${API_URL}/api/auth/register`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        name,
        email,
        password,
      }),
    }
  );


  const data = await response.json();


  if (!response.ok) {

    throw new Error(
      data.detail || "Registration failed"
    );

  }


  return data;
}

