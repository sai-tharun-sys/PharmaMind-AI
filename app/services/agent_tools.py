from app.services.permission_service import check_document_permission


def search_documents_tool(query: str):
    """
    Search for documents using the supplied query.
    """

    return {
        "tool": "search_documents",
        "query": query,
        "message": "Document search requested."
    }


def read_document_tool(document_id: int, user_id: int):
    """
    Read a document only after checking user permissions.
    """

    has_permission = check_document_permission(
        user_id=user_id,
        document_id=document_id,
        required_access="read"
    )

    if not has_permission:
        return {
            "success": False,
            "message": "Access denied."
        }

    return {
        "success": True,
        "document_id": document_id,
        "message": "Document access authorized."
    }


RESEARCH_ASSISTANT_TOOLS = [
    search_documents_tool,
    read_document_tool
]