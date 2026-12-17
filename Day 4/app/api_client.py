import requests

url = "https://jsonplaceholder.typicode.com/posts/999999"

try:
    response = requests.get(url, timeout=10)

    print("Status Code:", response.status_code)

    response.raise_for_status()

    data = response.json()

    print("Post:", data)

except requests.exceptions.HTTPError as error:
    print("HTTP Error:", error)

except requests.exceptions.Timeout:
    print("The API request timed out.")

except requests.exceptions.ConnectionError:
    print("Unable to connect to the API server.")

except requests.exceptions.RequestException as error:
    print("Unexpected API error:", error)