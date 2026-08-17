import requests


def get_external_information(item_id=1):
    """
    Connects to an external REST API and retrieves information.

    Demonstrates:
    - External API integration
    - HTTP requests
    - JSON response handling
    - Timeout handling
    - Error handling
    """

    url = f"https://jsonplaceholder.typicode.com/posts/{item_id}"

    try:
        response = requests.get(url, timeout=10)

        # Raise an error for unsuccessful HTTP responses
        response.raise_for_status()

        data = response.json()

        return {"success": True, "source": "External REST API", "data": data}

    except requests.exceptions.Timeout:
        return {"success": False, "error": "External API request timed out."}

    except requests.exceptions.RequestException as e:
        return {"success": False, "error": f"External API error: {str(e)}"}
