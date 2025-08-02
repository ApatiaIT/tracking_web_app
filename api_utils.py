import requests
from datetime import datetime
import json

def get_container_data(container_number, company):
    url = ''
    headers = {}
    company = company.lower()

    print(f"Requesting data for container: {container_number}, company: {company}")

    if 'hapag' in company:
        url = f'http://172.17.46.193:5001/api/track/{container_number}'
        print(f"Hapag-Lloyd URL: {url}")
    elif 'maersk' in company:
        url = f'http://172.17.46.227:5000/api/track/{container_number}'
        headers = {"Authorization": "d31006446c3c1b4a35863265ba6a21c1f2cf"}
        print(f"Maersk URL: {url}, with Authorization header")
    elif 'oocl' in company:
        url = f'http://172.17.46.167:5000/track?containers={container_number}'
        headers = {"Authorization": "78dfa361fea500c066c7ee5b45d59ab782a5"}
        print(f"OOCL URL: {url}, with Authorization header")
    else:
        print(f"Unknown company: {company}")
        return '', '', None, {}

    try:
        print(f"Sending request to {company}: {url}")
        print(f"Headers: {headers}")
        
        response = requests.get(url, headers=headers, timeout=60)
        print(f"Response status: {response.status_code}")
        
        response.raise_for_status()
        
        print(f"Successfully received response from {company}")
        
        data = response.json()
        print(f"Response data type: {type(data)}")
        print("API Response:")
        print(json.dumps(data, indent=2))

        from_city = ''
        to_city = ''
        arrival_date = None

        if 'hapag' in company and 'Movements' in data:
            movements = data['Movements']
            if movements:
                from_city = movements[0].get('Place of Activity', '')
                to_city = movements[-1].get('Place of Activity', '')
                date_str = movements[-1].get('Date', '')
                if date_str:
                    try:
                        arrival_date = datetime.strptime(date_str, '%Y-%m-%d')
                    except Exception as e:
                        print(f"Error parsing Hapag date: {date_str} -> {e}")

        elif 'maersk' in company:
            from_city = data.get('from_city', '')
            to_city = data.get('to_city', '')
            arrival_str = data.get('arrival_date', '')
            if arrival_str:
                try:
                    arrival_date = datetime.strptime(arrival_str, '%d %b %Y %H:%M')
                except Exception as e:
                    print(f"Error parsing Maersk date: {arrival_str} -> {e}")
                    
        elif 'oocl' in company:
            print(f"Processing OOCL data: {data}")
            
            if isinstance(data, list) and len(data) > 0:
                container_data = data[0]
                print(f"OOCL container data: {container_data}")
                
                from_city = container_data.get('from_city', '')
                to_city = container_data.get('to_city', '')
                arrival_str = container_data.get('arrival_date', '')
                
                print(f"OOCL fields: from_city={from_city}, to_city={to_city}, arrival_date={arrival_str}")
                
                if arrival_str:
                    try:
                        arrival_date = datetime.strptime(arrival_str, '%Y-%m-%d %H:%M:%S')
                        print(f"OOCL arrival date successfully processed: {arrival_date}")
                    except Exception as e:
                        print(f"Error parsing OOCL date: {arrival_str} -> {e}")
                        try:
                            arrival_date = datetime.strptime(arrival_str.split()[0], '%Y-%m-%d')
                            print(f"OOCL arrival date processed with alternative format: {arrival_date}")
                        except Exception as e2:
                            print(f"Error parsing alternative OOCL date format: {arrival_str} -> {e2}")
            else:
                print(f"Invalid OOCL data format: {data}")

        print("From:", from_city)
        print("To:", to_city)
        print("Arrival:", arrival_date)

        return from_city, to_city, arrival_date, data

    except requests.exceptions.RequestException as e:
        print(f"Request error to {company}: {e}")
        print(f"Request URL: {url}")
        print(f"Headers: {headers}")
        return '', '', None, {}
    except Exception as e:
        print(f"General error processing {company} data: {e}")
        return '', '', None, {}
