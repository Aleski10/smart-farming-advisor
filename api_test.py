import requests

# Open-Meteo Geocoding API
url = "https://geocoding-api.open-meteo.com/v1/search"

# Parameters for our request
params = {
    "name": "Kano",
    "count": 10,
    "language": "en",
    "format": "json"
}

# Send request to the API
response = requests.get(url, params=params)

# Check whether the request was successful
response.raise_for_status()

# Convert JSON response into Python data
data = response.json()

# Display the result
# Extract the search results
results = data.get("results", [])

# Find Kano in Nigeria
location = None

for result in results:

    if result["country_code"] == "NG":

        location = result
        break

# Display the selected location
if location:

    print("LOCATION FOUND!")

    print("City:", location["name"])
    print("Country:", location["country"])
    print("State:", location["admin1"])
    print("Latitude:", location["latitude"])
    print("Longitude:", location["longitude"])
    print("Timezone:", location["timezone"])

else:

    print("Location not found in Nigeria.")
