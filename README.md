# githubgetter


# 🌍 GitHub Regional README Scraper

A Python tool to automatically discover **GitHub users by location**, list their repositories, and **download README files**.

---

## 🚀 Features

- Searches users by **region** (using the `location:` qualifier).
- Collects **all repositories** owned by each user.
- Fetches **README.md** contents (decoded from base64).
- Exports results to a **CSV** file:



## 🔑 Setup

1. Create a **GitHub Personal Access Token** (classic or fine-grained)
   → [https://github.com/settings/tokens](https://github.com/settings/tokens)
   Give it `public_repo` and `read:user` scopes.
2. Edit the script:
   <pre class="overflow-visible!" data-start="6096" data-end="6210"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre! language-python"><span><span>TOKEN = </span><span>"ghp_your_personal_access_token_here"</span><span>
   LOCATIONS = [</span><span>"Morocco"</span><span>, </span><span>"Tunisia"</span><span>, </span><span>"Algeria"</span><span>]
   </span></span></code></div></div></pre>
3. Run it:
   <pre class="overflow-visible!" data-start="6226" data-end="6277"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre! language-bash"><span><span>python regional_readme_scraper.py</span></span></code></div></div></pre>


## 🧩 Output

* CSV file: `regional_readmes.csv`
* Each row contains:


  | Column          | Description                             |
  | --------------- | --------------------------------------- |
  | location        | The searched region                     |
  | username        | GitHub username                         |
  | repo\_name      | Repository name                         |
  | repo\_url       | Link to the repository                  |
  | language        | Primary language                        |
  | readme\_excerpt | First 1000 characters of README content |
  |                 |                                         |

  ## ⚠️ Notes


  * GitHub **rate limits** apply (30 search req/min, 5,000 API req/hour per token).
  * The script waits politely between requests (`SLEEP_BETWEEN_REQUESTS`).
  * README content is truncated to the first 1000 characters to keep file size manageable.
  * The “location” field is **user-entered**, so spelling or emoji differences can affect search results.

## 🧭 Example Query Flow

For `location:Morocco`, the script will:

1. `GET /search/users?q=location:Morocco`
2. For each user:
   * `GET /users/<username>/repos`
   * `GET /repos/<username>/<repo>/readme`
3. Save the results in CSV.
