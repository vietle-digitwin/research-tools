from typing import Any, List, Dict, Optional, Union
import asyncio
import logging
import sys
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from google_scholar_web_search import google_scholar_search, advanced_google_scholar_search
from scholarly import scholarly

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tim_tai_lieu.py nằm cùng thư mục
from tim_tai_lieu import tim_openalex

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Initialize FastMCP server for PubMed and Google Scholar
mcp = FastMCP("scholar_pubmed")

@mcp.tool()
async def search_google_scholar_key_words(query: str, num_results: int = 5) -> List[Dict[str, Any]]:
    """
    Search for articles on Google Scholar using key words.

    Args:
        query: Search query string
        num_results: Number of results to return (default: 5)

    Returns:
        List of dictionaries containing article information
    """
    logging.info(f"Searching Google Scholar for articles with query: {query}, num_results: {num_results}")
    try:
        results = await asyncio.to_thread(google_scholar_search, query, num_results)
        return results
    except Exception as e:
        return [{"error": f"An error occurred while searching Google Scholar: {str(e)}"}]

@mcp.tool()
async def search_google_scholar_advanced(query: str, author: Optional[str] = None, year_range: Optional[tuple] = None, num_results: int = 5) -> List[Dict[str, Any]]:
    """
    Search for articles on Google Scholar using advanced filters.

    Args:
        query: General search query
        author: Author name
        year_range: tuple containing (start_year, end_year)
        num_results: Number of results to return (default: 5)

    Returns:
        List of dictionaries containing article information
    """
    logging.info(f"Performing advanced search with parameters: {locals()}")
    try:
        results = await asyncio.to_thread(
            advanced_google_scholar_search,
            query, author, year_range, num_results
        )
        return results
    except Exception as e:
        return [{"error": f"An error occurred while performing advanced search on Google Scholar: {str(e)}"}]

@mcp.tool()
async def search_openalex(query: str, year_from: Optional[int] = None, year_to: Optional[int] = None,
                          author: Optional[str] = None, num_results: int = 10,
                          sort_by_citations: bool = False) -> List[Dict[str, Any]]:
    """
    Search OpenAlex (official free API, not blocked like Google Scholar) in titles + abstracts.
    Every keyword must appear, so use few, specific English words. Use this when Google Scholar returns HTTP 429/CAPTCHA.

    Args:
        query: Search keywords
        year_from: Earliest publication year (optional)
        year_to: Latest publication year (optional)
        author: Author name filter (optional)
        num_results: Number of results, 1-200 (default: 10)
        sort_by_citations: True = most cited first, False = most relevant first

    Returns:
        List of papers: Tieu_de (title), Tac_gia (authors), Noi_dang (venue), Nam (year),
        Trich_dan (citations), DOI, Tom_tat (abstract), URL,
        Toan_van (free full-text PDF/page link, empty if not open access; fetch it to read the paper)
    """
    logging.info(f"Searching OpenAlex with parameters: {locals()}")
    years = (year_from or 1900, year_to or 2100) if (year_from or year_to) else None
    try:
        return await asyncio.to_thread(tim_openalex, query, author, years,
                                       max(1, min(int(num_results), 200)), sort_by_citations)
    except Exception as e:
        return [{"error": f"An error occurred while searching OpenAlex: {str(e)}"}]

@mcp.tool()
async def get_author_info(author_name: str) -> Dict[str, Any]:
    """
    Get detailed information about an author from Google Scholar.

    Args:
        author_name: Name of the author to search for

    Returns:
        Dictionary containing author information
    """
    logging.info(f"Retrieving author information for: {author_name}")
    try:
        search_query = scholarly.search_author(author_name)
        author = await asyncio.to_thread(next, search_query)
        filled_author = await asyncio.to_thread(scholarly.fill, author)
        
        # Extract relevant information
        author_info = {
            "name": filled_author.get("name", "N/A"),
            "affiliation": filled_author.get("affiliation", "N/A"),
            "interests": filled_author.get("interests", []),
            "citedby": filled_author.get("citedby", 0),
            "publications": [
                {
                    "title": pub.get("bib", {}).get("title", "N/A"),
                    "year": pub.get("bib", {}).get("pub_year", "N/A"),
                    "citations": pub.get("num_citations", 0)
                }
                for pub in filled_author.get("publications", [])[:5]  # Limit to top 5 publications
            ]
        }
        return author_info
    except Exception as e:
        return {"error": f"An error occurred while retrieving author information: {str(e)}"}

if __name__ == "__main__":
    mcp.run()
