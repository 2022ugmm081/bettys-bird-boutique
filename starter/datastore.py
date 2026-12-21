import os
from typing import List
from google.api_core.client_options import ClientOptions
from google.cloud import discoveryengine_v1 as discoveryengine


def search(
    project_id: str,
    location: str,
    engine_id: str,
    search_query: str,
) -> List[str]:
    """
    Query Vertex AI Search datastore and return extracted document snippets/content.
    Based on the official Google Cloud Discovery Engine Python sample.
    """
    client_options = (
        ClientOptions(api_endpoint=f"{location}-discoveryengine.googleapis.com")
        if location != "global"
        else None
    )

    client = discoveryengine.SearchServiceClient(client_options=client_options)

    serving_config = (
        f"projects/{project_id}/locations/{location}"
        f"/collections/default_collection/engines/{engine_id}"
        f"/servingConfigs/default_config"
    )

    content_search_spec = discoveryengine.SearchRequest.ContentSearchSpec(
        snippet_spec=discoveryengine.SearchRequest.ContentSearchSpec.SnippetSpec(
            return_snippet=True
        ),
        extractive_content_spec=discoveryengine.SearchRequest.ContentSearchSpec.ExtractiveContentSpec(
            max_extractive_answer_count=3,
            max_extractive_segment_count=3,
        ),
    )

    request = discoveryengine.SearchRequest(
        serving_config=serving_config,
        query=search_query,
        page_size=5,
        content_search_spec=content_search_spec,
    )

    response = client.search(request)

    results: List[str] = []
    for result in response.results:
        doc_data = result.document.derived_struct_data
        title = doc_data.get("title", "Store Document")

        segments = doc_data.get("extractive_segments", [])
        answers = doc_data.get("extractive_answers", [])
        snippets = doc_data.get("snippets", [])

        extracted_texts = []
        for seg in segments:
            if "content" in seg:
                extracted_texts.append(seg["content"])
        for ans in answers:
            if "content" in ans:
                extracted_texts.append(ans["content"])
        if not extracted_texts:
            for snip in snippets:
                if "snippet" in snip:
                    extracted_texts.append(snip["snippet"])

        if extracted_texts:
            results.append(f"[{title}]: " + " | ".join(extracted_texts))

    return results


def search_store_documents(query: str) -> str:
    """
    Search Betty's Bird Boutique internal PDF documents for store hours, location,
    store history, founder Betty, staff bios, and store policies.

    Args:
        query: The customer's question or keywords about Betty's Bird Boutique.

    Returns:
        Relevant excerpts from store documents or a message if nothing was found.
    """
    project_id = os.environ.get("DATASTORE_PROJECT_ID", os.environ.get("GOOGLE_CLOUD_PROJECT", ""))
    location = os.environ.get("DATASTORE_LOCATION", "global")
    engine_id = os.environ.get("DATASTORE_ENGINE_ID", "")

    if not project_id or not engine_id:
        return "Datastore configuration is missing. Please check DATASTORE_PROJECT_ID and DATASTORE_ENGINE_ID."

    matches = search(
        project_id=project_id,
        location=location,
        engine_id=engine_id,
        search_query=query,
    )

    if not matches:
        return "No matching information was found in the store documents."

    return "\n\n".join(matches)
