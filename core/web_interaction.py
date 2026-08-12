"""
web_interaction.py
Phase 2 — Web Interaction Layer
Provides web searching and webpage summarization capabilities.
"""

import requests
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS
import json

class WebInteraction:
    def __init__(self, config):
        self.config = config

    def search_web(self, query: str):
        """
        Uses DuckDuckGo to search the web.
        Returns a formatted string of the top 3 results.
        """
        try:
            results = []
            with DDGS() as ddgs:
                for r in ddgs.text(query, max_results=3):
                    results.append(f"• {r['title']}\n  {r['body']}\n  {r['href']}")
            
            if not results:
                return "No results found."
            
            return "Web Search Results:\n" + "\n\n".join(results)
        except Exception as e:
            return f"Error searching the web: {str(e)}"

    def summarize_webpage(self, url: str):
        """
        Fetches the webpage, extracts text, and asks Ollama to summarize it.
        Truncates the text to fit within smaller LLM context windows.
        """
        try:
            # Fetch the page
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            # Parse text
            soup = BeautifulSoup(response.text, 'html.parser')
            # Remove scripts and styles
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.extract()
                
            text = soup.get_text(separator=' ', strip=True)
            
            # Truncate to roughly 3000 words (approx 15000 chars)
            truncated_text = text[:15000]

            # Ask Ollama for a summary
            model = self.config.get("model", "mistral:7b")
            prompt = f"Please provide a concise summary of the following webpage content:\n\n{truncated_text}"
            
            ollama_resp = requests.post(
                "http://127.0.0.1:11434/api/generate",
                json={"model": model, "prompt": prompt, "stream": False},
                timeout=30
            )
            
            if ollama_resp.status_code == 200:
                data = ollama_resp.json()
                return "Webpage Summary:\n" + data.get("response", "No summary generated.")
            else:
                return f"Error connecting to Ollama for summarization: HTTP {ollama_resp.status_code}"

        except requests.exceptions.RequestException as e:
            return f"Error fetching webpage: {str(e)}"
        except Exception as e:
            return f"Error processing webpage: {str(e)}"
