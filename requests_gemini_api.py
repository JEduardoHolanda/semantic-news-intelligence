from __future__ import annotations as _annotations

from json import JSONDecodeError as _JSONDecodeError, loads as _loads

from typing import (
    Any as _Any, 
    Dict as _Dict, 
    List as _List, 
    Optional as _Optional, 
    Union as _Union
)

from google import genai
from google.genai import types

from logging import getLogger as _getLogger

_logger = _getLogger(__name__)


class Gemini_Client:

    def __init__(
        self,
        api_key: str,
        gemini_client: _Optional[genai.Client] = None,
    ) -> None:
        
        self.api_key = api_key
        self.gemini_client = gemini_client or genai.Client(api_key=self.api_key)

    def generate_response_text(
        self,
        prompt: str,
        model: str = "gemini-2.5-flash",
        temperature: float = 0.7,
        max_output_tokens: int = 2048,
    ) -> str:

        response = self.gemini_client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            ),
        )

        return response.text

    def generate_response_json(
        self,
        prompt: str,
        model: str = "gemini-2.0-flash",
        temperature: float = 0.7,
        max_output_tokens: int = 2048,
    ) -> _Dict[str, _Any]:

        response = self.gemini_client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_output_tokens,
                response_mime_type="application/json",
            ),
        )

        return _loads(response.text)

    def extract_knowledge_graph(
        self,
        text: str,
        model: str = "gemini-2.5-flash",
        temperature: float = 0.7,
        max_output_tokens: int = 2048,
    ) -> _Dict[str, _Any]:
        """
        Uses Gemini to extract a knowledge graph from news text,
        returning a structured JSON with 'nodes' and 'edges'.
        """

        prompt = f"""
        You are an expert Data Scientist and linguist. Analyze the following news text and extract a Knowledge Graph.
        
        Rules:
        1. Identify key entities (Companies, People, Products, Locations) as 'nodes'.
        2. Identify relationships between these entities as 'edges'.
        3. Keep node labels concise (e.g., "Nvidia", "Jensen Huang").
        4. Keep relationships concise (e.g., "CEO_OF", "COMPETES_WITH", "INVESTED_IN").
        
        Return EXACTLY this JSON structure and nothing else:
        {{
        "nodes": [
            {{"id": "node_1", "label": "Entity Name", "type": "Company/Person/Etc"}}
        ],
        "edges": [
            {{"source": "node_1", "target": "node_2", "relation": "RELATIONSHIP_TYPE"}}
        ]
        }}
        
        Text to analyze:
        {text}
        """

        try:
            return self.generate_response_json(
                prompt=prompt,
                model=model,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )
        
        except _JSONDecodeError as e:
            _logger.error(f"Failed to decode JSON from Gemini: {str(e)}")
            return {"nodes": [], "edges": []}
