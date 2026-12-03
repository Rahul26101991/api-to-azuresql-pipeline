import requests

URL = "https://jsonplaceholder.typicode.com/posts"


def fetch_posts(limit: int = 5) -> list[dict]:
    response = requests.get(URL, timeout=10)
    response.raise_for_status()
    posts = response.json()

    cleaned_rows = []
    for post in posts[:limit]:
        user_id = post.get("user_id") if "user_id" in post else post.get("userId")
        post_id = post.get("post_id") if "post_id" in post else post.get("id")

        if user_id == 1 and post_id is not None:
            cleaned_rows.append({
                "user_id": user_id,
                "post_id": post_id,
                "title": post["title"].strip(),
                "body": post["body"].strip(),
            })

    return cleaned_rows


if __name__ == "__main__":
    try:
        rows = fetch_posts(limit=5)
        print(f"Fetched {len(rows)} posts successfully.\n")
        for row in rows:
            print(f"[{row['post_id']}] (User {row['user_id']}) -> {row['title']}")
    except requests.RequestException as exc:
        print(f"API request failed: {exc}")