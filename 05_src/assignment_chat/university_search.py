import requests

def get_university_info(university_name: str = None, country: str = None) -> list:
    url = "http://universities.hipolabs.com/search"
    
    # Construct query parameters
    params = {}
    if university_name:
        params["name"] = university_name
    if country:
        params["country"] = country

    # Make the request with query parameters
    response = requests.get(url, params=params)
    
    if response.status_code == 200:
        universities = response.json()
        return universities
    else:
        return []

if __name__ == "__main__":
    university_name = "Harvard"
    country = "United States"
    info = get_university_info(university_name, country)
    print(info)