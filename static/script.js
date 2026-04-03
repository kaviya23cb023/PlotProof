let token = "";

// ================= LOGIN =================
async function login() {
  console.log("Login clicked");

  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;

  console.log(username, password);

  try {
    const res = await fetch("/api/login", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        username: username,
        password: password
      })
    });

    const data = await res.json();
    console.log("Response:", data);

    if (res.ok) {
      token = data.access_token;

      alert("Login successful ✅");

      document.getElementById("auth-box").style.display = "none";
      document.getElementById("land-box").style.display = "block";

    } else {
      alert(data.msg || "Login failed");
    }

  } catch (error) {
    console.error(error);
    alert("Server error");
  }
}


// ================= VERIFY LAND =================
async function verifyLand() {
  console.log("Verify clicked");

  const village = document.getElementById("village").value;
  const survey = document.getElementById("survey").value;

  console.log(village, survey);

  let box = document.getElementById("result-box");
  let suggestionBox = document.getElementById("suggestions");

  // 🔄 Loading UI
  box.innerHTML = "<p>Checking...</p>";
  suggestionBox.innerHTML = "";

  try {
    const res = await fetch("/api/land/search", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + token
      },
      body: JSON.stringify({
        village: village,
        survey_number: survey   // ✅ must match backend
      })
    });

    // 🔥 SAFE JSON PARSE (fix crash)
    let data;
    try {
      data = await res.json();
    } catch (e) {
      console.error("Invalid JSON:", e);
      box.innerHTML = `<p style="color:red">Server returned invalid response</p>`;
      return;
    }

    console.log("Response:", data);

    if (!res.ok) {
      box.innerHTML = `<p style="color:red">${data.msg || "Error"}</p>`;
      return;
    }

    // ================= STATUS COLOR =================
    let color = "black";

    if (data.result === "Safe") color = "green";
    else if (data.result === "Risky") color = "orange";
    else if (data.result === "Disputed") color = "red";

    // ================= RESULT DISPLAY =================
    box.innerHTML = `
      <h3 style="color:${color}">Status: ${data.result}</h3>
      <p><b>Reason:</b> ${data.reason}</p>
      <p><b>Owner:</b> ${data.owner}</p>
      <p><b>Case:</b> ${data.case_status}</p>
    `;

    // ================= SUGGESTIONS =================
    const suggestions = data.suggestions || [];

    if (suggestions.length > 0) {
      let suggestionHTML = "<h3>Suggestions:</h3><ul>";

      suggestions.forEach(s => {
        suggestionHTML += `<li>${s}</li>`;
      });

      suggestionHTML += "</ul>";

      suggestionBox.innerHTML = suggestionHTML;
    }

  } catch (error) {
    console.error(error);
    box.innerHTML = `<p style="color:red">Server error</p>`;
  }
}