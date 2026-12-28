// API_URL comes from config.js, which index.html loads first

async function showUsers() {
    const response = await fetch(`${API_URL}/users`);
    const names = await response.json();
    document.getElementById("users").textContent = names.join("\n");
}

// POST adds one visit and returns the new total
async function countVisit() {
    const visits = document.getElementById("visits");

    try {
        const response = await fetch(`${API_URL}/visits`, { method: "POST" });
        if (!response.ok) {
            throw new Error(`Request failed with status ${response.status}.`);
        }
        const data = await response.json();
        visits.textContent = data.num_of_visitors;
    } catch {
        visits.textContent = "could not load";
    }
}

// runs every time the page loads
countVisit();

document.getElementById("user-api-test").addEventListener("submit", async (event) => {
    event.preventDefault();

    const userId = document.getElementById("user-id").value;
    const apiKey = document.getElementById("api-key").value;
    const result = document.getElementById("user-api-result");

    try {
        const response = await fetch(`${API_URL}/users/${encodeURIComponent(userId)}`, {
            headers: { "X-API-Key": apiKey }
        });
        const responseText = await response.text();

        try {
            result.textContent = JSON.stringify(JSON.parse(responseText), null, 2);
        } catch {
            result.textContent = responseText;
        }
    } catch (error) {
        result.textContent = error.message || "Could not reach the server.";
    }
});

document.getElementById("repo-search").addEventListener("submit", async (event) => {
    event.preventDefault();

    const username = document.getElementById("github-username").value.trim();
    const results = document.getElementById("repo-results");
    results.textContent = "";

    try {
        const response = await fetch(
            `${API_URL}/github/repos/${encodeURIComponent(username)}`
        );
        const repos = await response.json();

        if (!response.ok) {
            throw new Error(
                repos.error || `Request failed with status ${response.status}.`
            );
        }

        results.textContent = JSON.stringify(repos, null, 2);
    } catch (error) {
        results.textContent = error.message || "Could not reach the server.";
    }
});
