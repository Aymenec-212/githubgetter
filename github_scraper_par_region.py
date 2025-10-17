import requests
import time
import csv
import base64

# -----------------------------
# CONFIGURATION
# -----------------------------
TOKEN = "ghp_your_personal_access_token_here"  # Replace this with your GitHub token
LOCATIONS = ["Morocco", "Tunisia", "Algeria"]  # Add more as needed
RESULTS_FILE = "regional_readmes.csv"
SLEEP_BETWEEN_REQUESTS = 1.0  # seconds between API requests

HEADERS = {
    "Accept": "application/vnd.github+json",
    "Authorization": f"Bearer {TOKEN}",
}


# -----------------------------
# HELPERS
# -----------------------------
def github_get(url, params=None):
    """Wrapper for GET with error handling and rate-limit sleep."""
    while True:
        r = requests.get(url, headers=HEADERS, params=params)
        if r.status_code == 403 and "rate limit" in r.text.lower():
            reset = r.headers.get("X-RateLimit-Reset")
            if reset:
                wait_time = int(reset) - int(time.time()) + 5
                print(f"Rate limit reached. Sleeping {wait_time}s...")
                time.sleep(max(wait_time, 60))
                continue
        if r.status_code in [500, 502, 503]:
            print("Server error, retrying in 5s...")
            time.sleep(5)
            continue
        if r.status_code != 200:
            print(f"Error {r.status_code}: {r.text[:200]}")
        return r


def search_users_by_location(location, per_page=100, max_pages=10):
    """Find users that list a given location in their profile."""
    users = []
    for page in range(1, max_pages + 1):
        params = {"q": f"location:{location}", "per_page": per_page, "page": page}
        r = github_get("https://api.github.com/search/users", params=params)
        data = r.json()
        items = data.get("items", [])
        if not items:
            break
        for u in items:
            users.append(u["login"])
        if len(items) < per_page:
            break
        time.sleep(SLEEP_BETWEEN_REQUESTS)
    print(f"Found {len(users)} users for {location}")
    return users


def get_user_repos(username):
    """Return all repos for a given user."""
    repos = []
    page = 1
    while True:
        url = f"https://api.github.com/users/{username}/repos"
        params = {"per_page": 100, "page": page, "type": "owner"}
        r = github_get(url, params=params)
        if r.status_code != 200:
            break
        data = r.json()
        if not data:
            break
        repos.extend(data)
        if len(data) < 100:
            break
        page += 1
        time.sleep(SLEEP_BETWEEN_REQUESTS)
    return repos


def get_repo_readme(owner, repo):
    """Fetch README contents for a repo (base64 decoded)."""
    url = f"https://api.github.com/repos/{owner}/{repo}/readme"
    r = github_get(url)
    if r.status_code != 200:
        return None
    data = r.json()
    if "content" in data:
        try:
            return base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
        except Exception:
            return None
    return None


# -----------------------------
# MAIN PIPELINE
# -----------------------------
def main():
    all_rows = []

    for loc in LOCATIONS:
        users = search_users_by_location(loc)

        for username in users:
            repos = get_user_repos(username)
            print(f"User {username}: {len(repos)} repos")

            for repo in repos:
                repo_name = repo["name"]
                readme = get_repo_readme(username, repo_name)
                if readme:
                    all_rows.append({
                        "location": loc,
                        "username": username,
                        "repo_name": repo_name,
                        "repo_url": repo["html_url"],
                        "language": repo["language"],
                        "readme_excerpt": readme[:1000]  # save only first 1000 chars
                    })
                    print(f"Fetched README for {username}/{repo_name}")
                time.sleep(SLEEP_BETWEEN_REQUESTS)

    # Save results
    with open(RESULTS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["location", "username", "repo_name", "repo_url", "language", "readme_excerpt"])
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"✅ Done! Saved {len(all_rows)} rows to {RESULTS_FILE}")


if __name__ == "__main__":
    main()
