import re
from research_tools import search_papers


STOPWORDS = {
    "a", "an", "the", "is", "are", "how",
    "can", "what", "why", "in", "of", "to",
    "for", "and", "improve", "with", "by",
    "on", "using", "research"
}


def extract_keywords(text):

    text = text.lower()

    # Normalise common AI terminology
    text = re.sub(
        r"\bartificial intelligence\b", "ai", text
    )

    text = re.sub(
        r"\bmachine learning\b", "ml", text
    )

    text = re.sub(
        r"\bcyber security\b", "cybersecurity", text
    )

    words = re.findall(r"[a-z0-9]+", text)

    return set(words) - STOPWORDS


def rank_papers(question, papers):

    query_words = extract_keywords(question)

    if not query_words:
        return []

    ranked = []

    for paper in papers:

        paper_words = extract_keywords(
            paper["title"]
        )

        matched = query_words & paper_words

        score = len(matched) / len(query_words)

        eligible = (
            score >= 0.5
            and len(matched) >= min(2, len(query_words))
        )

        ranked.append({
            **paper,
            "relevance_score": round(score, 3),
            "matched_keywords": sorted(matched),
            "eligible": eligible
        })

    return sorted(
        ranked,
        key=lambda item: item["relevance_score"],
        reverse=True
    )


if __name__ == "__main__":

    question = input("Enter research topic: ")

    papers = search_papers(question)

    ranked_papers = rank_papers(question, papers)

    print("\n--- RANKED ACADEMIC SOURCES ---\n")

    for index, paper in enumerate(ranked_papers, 1):

        print(f"{index}. {paper['title']}")
        print(f"Relevance: {paper['relevance_score']:.0%}")
        print(f"Matched: {paper['matched_keywords']}")
        print(f"Shortlisted: {paper['eligible']}")
        print(f"Link: {paper['url']}\n")