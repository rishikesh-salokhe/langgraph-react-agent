from langchain.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults

search_tool = TavilySearchResults(max_results=3)


@tool
def wikipedia_search(query: str) -> str:
    """Search Wikipedia for information about a topic.
    Good for facts, history, people, places, science.
    """
    try:
        import wikipedia
        wikipedia.set_lang("en")
        summary = wikipedia.summary(query, sentences=5, auto_suggest=True)
        return summary
    except Exception as e:
        return f"Wikipedia error: {str(e)}"


@tool
def arxiv_search(query: str) -> str:
    """Search ArXiv for research papers on AI, ML, physics, math, CS.
    Example: 'transformer attention mechanism', 'LoRA fine tuning'
    """
    try:
        import arxiv
        client = arxiv.Client()
        search = arxiv.Search(
            query=query, max_results=3,
            sort_by=arxiv.SortCriterion.Relevance
        )
        results = list(client.results(search))
        if not results:
            return "No papers found."
        output = []
        for r in results:
            authors = ", ".join(a.name for a in r.authors[:3])
            output.append(
                f"Title: {r.title}\n"
                f"Authors: {authors}\n"
                f"Summary: {r.summary[:300]}...\n"
                f"URL: {r.entry_id}"
            )
        return "\n\n".join(output)
    except Exception as e:
        return f"ArXiv error: {str(e)}"


@tool
def dictionary_lookup(word: str) -> str:
    """Look up the definition, pronunciation, and examples of an English word."""
    try:
        import requests
        r = requests.get(
            f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}",
            timeout=5
        )
        data = r.json()
        if isinstance(data, dict) and "title" in data:
            return f"Word '{word}' not found."
        entry = data[0]
        phonetic = entry.get("phonetic", "")
        meanings = entry.get("meanings", [])
        result = [f"Word: {word} {phonetic}"]
        for m in meanings[:2]:
            pos = m.get("partOfSpeech", "")
            defs = m.get("definitions", [])
            if defs:
                result.append(f"{pos}: {defs[0]['definition']}")
                if defs[0].get("example"):
                    result.append(f'  Example: "{defs[0]["example"]}"')
        return "\n".join(result)
    except Exception as e:
        return f"Dictionary error: {str(e)}"


@tool
def stackoverflow_search(query: str) -> str:
    """Search Stack Overflow for programming questions and answers."""
    try:
        import requests
        r = requests.get(
            "https://api.stackexchange.com/2.3/search",
            params={
                "order": "desc", "sort": "votes",
                "intitle": query, "site": "stackoverflow", "pagesize": 3
            },
            timeout=5
        )
        items = r.json().get("items", [])
        if not items:
            return "No results found."
        output = []
        for item in items:
            output.append(
                f"Q: {item['title']}\n"
                f"Votes: {item['score']} | Answers: {item['answer_count']} | "
                f"Link: {item['link']}"
            )
        return "\n\n".join(output)
    except Exception as e:
        return f"Stack Overflow error: {str(e)}"