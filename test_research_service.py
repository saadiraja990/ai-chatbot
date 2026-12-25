from research_service import (
    search_research_papers,
    format_research_results
)

print("Testing Research Paper Finder...")

topic = "Artificial Intelligence in Education"

try:
    papers = search_research_papers(
        topic,
        max_results=5
    )

    print("\nResearch Results:")
    print(format_research_results(papers))

    print("\nTotal Free-Access Papers Found:", len(papers))

except Exception as e:
    print("\nResearch Search Failed:")
    print(type(e).__name__)
    print(e)