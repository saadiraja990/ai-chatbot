import json
import urllib.request
import urllib.parse
import urllib.error


# ==========================================
# 1. API CONFIGURATION
# ==========================================

OPENALEX_URL = "https://api.openalex.org/works"
CROSSREF_URL = "https://api.crossref.org/works"

TIMEOUT = 25


# ==========================================
# 2. INTERNET REQUEST FUNCTION
# ==========================================

def fetch_json(url):

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "UniversityHelpdeskAI/1.0"
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=TIMEOUT
    ) as response:

        return json.loads(
            response.read().decode("utf-8")
        )


# ==========================================
# 3. ABSTRACT EXTRACTION
# ==========================================

def extract_abstract(abstract_index):

    if not abstract_index:
        return ""

    words = {}

    for word, positions in abstract_index.items():

        for position in positions:
            words[position] = word

    if not words:
        return ""

    return " ".join(
        words[position]
        for position in sorted(words)
    )

# ==========================================
# DOI NORMALIZATION
# ==========================================

def normalize_doi(doi):

    if not doi:
        return None

    doi = doi.strip().lower()

    prefixes = [
        "https://doi.org/",
        "http://doi.org/",
        "https://dx.doi.org/",
        "http://dx.doi.org/",
        "doi:"
    ]

    for prefix in prefixes:
        if doi.startswith(prefix):
            doi = doi[len(prefix):]
            break

    return doi.strip().rstrip("/")
# ==========================================
# 4. CROSSREF METADATA SEARCH
# ==========================================

def search_crossref(topic):

    params = urllib.parse.urlencode({
        "query.bibliographic": topic,
        "rows": 20,
        "select": "DOI,title,author,published,URL"
    })

    url = f"{CROSSREF_URL}?{params}"

    try:

        data = fetch_json(url)

        items = data.get(
            "message", {}
        ).get("items", [])

        dois = set()

        for item in items:

            doi = item.get("DOI")

            normalized_doi = normalize_doi(doi)

            if normalized_doi:
                dois.add(normalized_doi)
        return dois

    except Exception:
        return set()


# ==========================================
# 5. OPENALEX RESEARCH PAPER SEARCH
# ==========================================

def search_research_papers(topic, max_results=10):

    if not isinstance(topic, str) or not topic.strip():
        return []

    topic = topic.strip()

    max_results = max(
        1,
        min(int(max_results), 20)
    )

    params = urllib.parse.urlencode({

        "search": topic,

        "filter": "is_oa:true",

        "per_page": max_results,

        "select": (
            "id,doi,title,publication_year,"
            "authorships,cited_by_count,"
            "open_access,best_oa_location,"
            "abstract_inverted_index"
        )

    })

    url = f"{OPENALEX_URL}?{params}"

    try:

        data = fetch_json(url)

    except Exception as e:

        raise RuntimeError(
            "Research database is temporarily unavailable. "
            "Please try again later."
        ) from e

    # Crossref metadata for DOI verification
    crossref_dois = search_crossref(topic)

    results = []

    for paper in data.get("results", []):

        open_access = paper.get(
            "open_access"
        ) or {}

        best_location = paper.get(
            "best_oa_location"
        ) or {}

        # Find free-access link
        free_link = (
            best_location.get("pdf_url")
            or best_location.get("landing_page_url")
            or open_access.get("oa_url")
        )

        if not free_link:
            continue

        if not free_link.startswith(("https://", "http://")):
            continue

        # Extract authors
        authors = []

        for author_item in paper.get("authorships", []):

            author = author_item.get(
                "author", {}
            ).get("display_name")

            if author:
                authors.append(author)

        # Extract DOI
        doi = paper.get("doi")

        # Extract abstract
        abstract = extract_abstract(
            paper.get("abstract_inverted_index")
        )

        source = (
            best_location.get("source") or {}
        ).get("display_name", "Academic Repository")

        results.append({

            "title": paper.get(
                "title", "Untitled Research Paper"
            ),

            "authors": authors,

            "year": paper.get(
                "publication_year"
            ),

            "doi": doi,

            "abstract": abstract,

            "free_access_url": free_link,

            "source": source,

            "is_open_access": True,

            "crossref_record_found": (
                normalize_doi(doi) in crossref_dois
                if doi else False
            ),

            "citations": paper.get(
                "cited_by_count", 0
            )

        })

    return results


# ==========================================
# 6. FORMAT RESEARCH RESULTS
# ==========================================

def format_research_results(papers):

    if not papers:

        return (
            "Sorry, no relevant free-access "
            "research papers were found for this topic."
        )

    output = []

    for number, paper in enumerate(papers, start=1):

        authors = ", ".join(
            paper["authors"][:5]
        )

        if len(paper["authors"]) > 5:
            authors += " et al."

        output.append(
            f"""
{number}. {paper['title']}

Authors: {authors or 'Not available'}

Publication Year: {paper['year'] or 'Not available'}

Source: {paper['source']}

DOI: {paper['doi'] or 'Not available'}

Crossref Metadata Match: {
    'Yes' if paper['crossref_record_found'] else 'No'
}

Citations: {paper['citations']}

Free Access Link: {paper['free_access_url']}
"""
        )

    return "\n".join(output)