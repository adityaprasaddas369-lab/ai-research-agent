import requests
import re
import html
import unicodedata


def clean_abstract(text):

    text = re.sub(r"<[^>]*>", " ", text)
    text = html.unescape(text)

    return " ".join(text.split())


def normalize_title(title):

    title = unicodedata.normalize("NFKC", title)
    title = html.unescape(title).casefold()

    return re.sub(r"\W+", " ", title).strip()


def search_papers(query, limit=5, require_abstract=False):

    limit = min(max(limit, 1), 10)

    url = "https://api.crossref.org/works"

    params = {
        "query": query,
        "rows": limit * 4
    }

    if require_abstract:
        params["filter"] = "has-abstract:true"

    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    items = response.json()["message"]["items"]

    papers = []

    seen_dois = set()
    seen_titles = set()

    for item in items:

        title = (item.get("title") or [""])[0]
        doi = item.get("DOI", "")

        normalized_title = normalize_title(title)

        if not doi or not normalized_title:
            continue

        if doi.lower() in seen_dois:
            continue

        if normalized_title in seen_titles:
            continue

        abstract = clean_abstract(
            item.get("abstract") or ""
        )

        if require_abstract and not abstract:
            continue

        date_parts = item.get(
            "published", {}
        ).get("date-parts", [[None]])

        year = date_parts[0][0]

        papers.append({
            "title": title,
            "year": year,
            "doi": doi,
            "url": f"https://doi.org/{doi}",
            "type": item.get("type", "Unknown"),
            "abstract": abstract
        })

        seen_dois.add(doi.lower())
        seen_titles.add(normalized_title)

        if len(papers) >= limit:
            break

    return papers


if __name__ == "__main__":

    query = input("Enter research topic: ")

    try:

        papers = search_papers(
            query,
            limit=5,
            require_abstract=True
        )

        print("\n--- UNIQUE ACADEMIC SOURCES ---\n")

        for index, paper in enumerate(papers, 1):

            print(f"[{index}] {paper['title']}")
            print(f"Year: {paper['year']}")
            print(f"Type: {paper['type']}")
            print(f"Abstract words: {len(paper['abstract'].split())}")
            print(f"Link: {paper['url']}\n")

        print(f"Unique sources collected: {len(papers)}")

    except requests.RequestException as error:

        print(f"Research API error: {error}")