import requests
import yfinance as yf
import os
from fuzzywuzzy import process

# Cache for country name matching
_COUNTRIES_CACHE = None

def get_closest_country_match(input_country):
    """Find the closest match for country name using fuzzy matching"""
    global _COUNTRIES_CACHE
    
    # Initialize cache if needed
    if _COUNTRIES_CACHE is None:
        try:
            # Get all countries for fuzzy matching
            all_countries_data = requests.get("https://restcountries.com/v3.1/all").json()
            _COUNTRIES_CACHE = [country.get("name", {}).get("common", "") for country in all_countries_data]
        except Exception:
            # Fallback to empty list if API fails
            _COUNTRIES_CACHE = []
    
    # Find closest match using fuzzy string matching
    if _COUNTRIES_CACHE:
        best_match, score = process.extractOne(input_country, _COUNTRIES_CACHE)
        if score > 80:  # Threshold for considering it a good match
            return best_match
    
    # Return original if no good match found
    return input_country

def get_currency_and_exchange_rates(country):
    exchange_api_key = os.getenv("EXCHANGERATE_API_KEY")
    
    # Get closest country name match
    matched_country = get_closest_country_match(country)
    
    # Step 1: Get currency code using RESTCountries API
    url_currency = f"https://restcountries.com/v3.1/name/{matched_country}"
    
    try:
        res = requests.get(url_currency).json()
        
        if isinstance(res, list) and len(res) > 0:
            currencies = res[0].get("currencies", {})
            if currencies:
                currency_code = list(currencies.keys())[0]
                currency_name = currencies[currency_code].get("name", "Unknown")
            else:
                return "No currency data", "XXX", {"USD": "N/A", "INR": "N/A", "GBP": "N/A", "EUR": "N/A"}
        else:
            return "Country not found", "XXX", {"USD": "N/A", "INR": "N/A", "GBP": "N/A", "EUR": "N/A"}
    except Exception as e:
        return f"Error: {str(e)}", "XXX", {"USD": "N/A", "INR": "N/A", "GBP": "N/A", "EUR": "N/A"}

    # Step 2: Get exchange rates using ExchangeRate API
    try:
        exchange_url = f"https://v6.exchangerate-api.com/v6/{exchange_api_key}/latest/{currency_code}"
        res2 = requests.get(exchange_url).json()
        rates = res2.get("conversion_rates", {})

        return currency_name, currency_code, {
            "USD": rates.get("USD", "N/A"),
            "INR": rates.get("INR", "N/A"),
            "GBP": rates.get("GBP", "N/A"),
            "EUR": rates.get("EUR", "N/A"),
        }
    except Exception:
        return currency_name, currency_code, {"USD": "N/A", "INR": "N/A", "GBP": "N/A", "EUR": "N/A"}

def get_major_stock_exchange_locations(country):
    """Get the main stock exchange locations for a given country with addresses and postal codes"""
    
    # Database of major stock exchanges with addresses and postal codes
    exchange_locations = {
        "india": [
            {
                "name": "National Stock Exchange of India (NSE)",
                "address": "Exchange Plaza, C-1, Block G, Bandra Kurla Complex, Bandra East, Mumbai",
                "postal_code": "400051",
                "country": "India"
            },
            {
                "name": "Bombay Stock Exchange (BSE)",
                "address": "Phiroze Jeejeebhoy Towers, Dalal Street, Fort, Mumbai",
                "postal_code": "400001",
                "country": "India"
            }
        ],
        "united states": [
            {
                "name": "New York Stock Exchange (NYSE)",
                "address": "11 Wall Street, New York",
                "postal_code": "10005",
                "country": "USA"
            },
            {
                "name": "NASDAQ Stock Market",
                "address": "4 Times Square, New York",
                "postal_code": "10036",
                "country": "USA"
            }
        ],
        "japan": [
            {
                "name": "Tokyo Stock Exchange (TSE)",
                "address": "2-1 Nihonbashi-kabutocho, Chuo City, Tokyo",
                "postal_code": "103-8224",
                "country": "Japan"
            }
        ],
        "united kingdom": [
            {
                "name": "London Stock Exchange (LSE)",
                "address": "10 Paternoster Square, London",
                "postal_code": "EC4M 7LS",
                "country": "UK"
            }
        ],
        "china": [
            {
                "name": "Shanghai Stock Exchange (SSE)",
                "address": "528 Pudong South Road, Shanghai",
                "postal_code": "200120",
                "country": "China"
            },
            {
                "name": "Shenzhen Stock Exchange (SZSE)",
                "address": "2012 Shennan Blvd, Futian District, Shenzhen",
                "postal_code": "518038",
                "country": "China"
            }
        ],
        "hong kong": [
            {
                "name": "Hong Kong Stock Exchange (HKEX)",
                "address": "Exchange Square, 8 Connaught Place, Central",
                "postal_code": "",  # No specific postal code
                "country": "Hong Kong"
            }
        ],
        "germany": [
            {
                "name": "Frankfurt Stock Exchange (FSE)",
                "address": "Börsenplatz, Frankfurt am Main",
                "postal_code": "60313",
                "country": "Germany"
            }
        ],
        "france": [
            {
                "name": "Euronext Paris",
                "address": "14 Place des Reflets, La Défense, Paris",
                "postal_code": "92054",
                "country": "France"
            }
        ],
        "canada": [
            {
                "name": "Toronto Stock Exchange (TSX)",
                "address": "300 - 100 Adelaide St W, Toronto, Ontario",
                "postal_code": "M5H 1S3",
                "country": "Canada"
            }
        ],
        "australia": [
            {
                "name": "Australian Securities Exchange (ASX)",
                "address": "20 Bridge Street, Sydney, NSW",
                "postal_code": "2000",
                "country": "Australia"
            }
        ],
        "brazil": [
            {
                "name": "B3 (Brazil Stock Exchange)",
                "address": "Praça Antônio Prado, 48 - Centro, São Paulo",
                "postal_code": "01010-901",
                "country": "Brazil"
            }
        ],
        "south korea": [
            {
                "name": "Korea Exchange (KRX)",
                "address": "76 Yulgok-ro, Jongno-gu, Seoul",
                "postal_code": "03150",
                "country": "South Korea"
            }
        ],
        "switzerland": [
            {
                "name": "SIX Swiss Exchange",
                "address": "Pfingstweidstrasse 110, Zurich",
                "postal_code": "8005",
                "country": "Switzerland"
            }
        ],
        "spain": [
            {
                "name": "Bolsa de Madrid",
                "address": "Plaza de la Lealtad, 1, Madrid",
                "postal_code": "28014",
                "country": "Spain"
            }
        ],
        "italy": [
            {
                "name": "Borsa Italiana",
                "address": "Piazza degli Affari, 6, Milan",
                "postal_code": "20123",
                "country": "Italy"
            }
        ],
        "netherlands": [
            {
                "name": "Euronext Amsterdam",
                "address": "Beursplein 5, Amsterdam",
                "postal_code": "1012 JW",
                "country": "Netherlands"
            }
        ],
        "singapore": [
            {
                "name": "Singapore Exchange (SGX)",
                "address": "2 Shenton Way, SGX Centre 1",
                "postal_code": "068804",
                "country": "Singapore"
            }
        ],
        "taiwan": [
            {
                "name": "Taiwan Stock Exchange (TWSE)",
                "address": "9-10F, No.7, Sec.5, Xinyi Road, Taipei",
                "postal_code": "11049",
                "country": "Taiwan"
            }
        ],
        "mexico": [
            {
                "name": "Mexican Stock Exchange (BMV)",
                "address": "Paseo de la Reforma 255, Cuauhtémoc, Mexico City",
                "postal_code": "06500",
                "country": "Mexico"
            }
        ],
        "russia": [
            {
                "name": "Moscow Exchange (MOEX)",
                "address": "Bolshoy Kislovsky Lane, 13, Moscow",
                "postal_code": "125009",
                "country": "Russia"
            }
        ],
        "south africa": [
            {
                "name": "Johannesburg Stock Exchange (JSE)",
                "address": "One Exchange Square, Gwen Lane, Sandown, Sandton",
                "postal_code": "2196",
                "country": "South Africa"
            }
        ],
        "turkey": [
            {
                "name": "Borsa Istanbul",
                "address": "Reşitpaşa Mahallesi, Borsa Istanbul Caddesi No:4, Sarıyer, Istanbul",
                "postal_code": "34467",
                "country": "Turkey"
            }
        ],
        "sweden": [
            {
                "name": "Nasdaq Stockholm",
                "address": "Tullvaktsvägen 15, Stockholm",
                "postal_code": "115 56",
                "country": "Sweden"
            }
        ],
        "indonesia": [
            {
                "name": "Indonesia Stock Exchange (IDX)",
                "address": "Jl. Jend. Sudirman Kav 52-53, Jakarta",
                "postal_code": "12190",
                "country": "Indonesia"
            }
        ],
        "malaysia": [
            {
                "name": "Bursa Malaysia",
                "address": "Exchange Square, Bukit Kewangan, Kuala Lumpur",
                "postal_code": "50200",
                "country": "Malaysia"
            }
        ],
        "thailand": [
            {
                "name": "Stock Exchange of Thailand (SET)",
                "address": "93 Ratchadaphisek Road, Din Daeng, Bangkok",
                "postal_code": "10400",
                "country": "Thailand"
            }
        ],
        "philippines": [
            {
                "name": "Philippine Stock Exchange (PSE)",
                "address": "PSE Tower, 5th Avenue Corner 28th Street, Bonifacio Global City, Taguig",
                "postal_code": "1634",
                "country": "Philippines"
            }
        ],
        "nigeria": [
            {
                "name": "Nigerian Exchange Group (NGX)",
                "address": "2/4 Customs Street, Marina, Lagos",
                "postal_code": "101001",
                "country": "Nigeria"
            }
        ],
        "saudi arabia": [
            {
                "name": "Saudi Stock Exchange (Tadawul)",
                "address": "King Fahd Road, Al Olaya, Riyadh",
                "postal_code": "12211",
                "country": "Saudi Arabia"
            }
        ],
        "united arab emirates": [
            {
                "name": "Dubai Financial Market (DFM)",
                "address": "World Trade Centre, Dubai",
                "postal_code": "9700",
                "country": "UAE"
            },
            {
                "name": "Abu Dhabi Securities Exchange (ADX)",
                "address": "Al Ghaith Tower, Hamdan Bin Mohammed Street, Abu Dhabi",
                "postal_code": "54500",
                "country": "UAE"
            }
        ]
        # Add more countries as needed
    }
    
    country_lower = country.lower()
    
    # Direct match first
    if country_lower in exchange_locations:
        return exchange_locations[country_lower]
    
    # Try fuzzy matching
    highest_score = 0
    best_match = None
    
    for mapped_country in exchange_locations.keys():
        score = process.fuzz.token_sort_ratio(country_lower, mapped_country)
        if score > highest_score:
            highest_score = score
            best_match = mapped_country
    
    # Return the best match if score is high enough
    if highest_score > 80 and best_match:
        return exchange_locations[best_match]
    
    # Fallback for countries not in our database
    return [{
        "name": f"Main Stock Exchange of {country.title()}",
        "address": f"Financial District, Capital City",
        "postal_code": "Unknown",
        "country": country.title()
    }]

def get_stock_indices(country):
    # Dictionary mapping countries to their major stock indices
    mapping = {
        "japan": {"Nikkei 225": "^N225", "TOPIX": "^TPX"},
        "india": {"Nifty 50": "^NSEI", "Sensex": "^BSESN", "Nifty Bank": "^NSEBANK"},
        "united states": {"Dow Jones": "^DJI", "Nasdaq": "^IXIC", "S&P 500": "^GSPC"},
        "china": {"Shanghai Composite": "000001.SS", "Shenzhen Component": "399001.SZ"},
        "united kingdom": {"FTSE 100": "^FTSE", "FTSE 250": "^FTMC"},
        "hong kong": {"Hang Seng": "^HSI"},
        "south korea": {"KOSPI": "^KS11", "KOSDAQ": "^KQ11"},
        "australia": {"ASX 200": "^AXJO"},
        "canada": {"TSX Composite": "^GSPTSE"},
        "germany": {"DAX": "^GDAXI"},
        "france": {"CAC 40": "^FCHI"},
        "brazil": {"Bovespa": "^BVSP"},
        "mexico": {"IPC": "^MXX"},
        "spain": {"IBEX 35": "^IBEX"},
        "italy": {"FTSE MIB": "FTSEMIB.MI"},
        "switzerland": {"SMI": "^SSMI"},
        "netherlands": {"AEX": "^AEX"},
        "sweden": {"OMX Stockholm 30": "^OMX"},
        "singapore": {"Straits Times": "^STI"},
        "taiwan": {"TAIEX": "^TWII"},
        "russia": {"MOEX": "IMOEX.ME"},
        "thailand": {"SET": "^SET.BK"},
        "malaysia": {"KLCI": "^KLSE"},
        "indonesia": {"Jakarta Composite": "^JKSE"},
        "philippines": {"PSEi": "PSEI.PS"},
        "turkey": {"BIST 100": "XU100.IS"},
        "south africa": {"JSE Top 40": "^JN0U.JO"},
        "nigeria": {"NGX All Share": "NGXINDX.LG", "NGX 30": "NGX30.LG"}
    }

    indices = {}
    country_lower = country.lower()
    
    # Try the direct mapping first
    if country_lower in mapping:
        for name, symbol in mapping[country_lower].items():
            try:
                data = yf.Ticker(symbol).info
                indices[name] = data.get("regularMarketPrice", "N/A")
            except Exception:
                indices[name] = "Error fetching data"
    else:
        # Try fuzzy matching
        highest_score = 0
        best_match = None
        
        for mapped_country in mapping.keys():
            score = process.fuzz.token_sort_ratio(country_lower, mapped_country)
            if score > highest_score:
                highest_score = score
                best_match = mapped_country
        
        # Use the best match if score is high enough
        if highest_score > 80 and best_match:
            for name, symbol in mapping[best_match].items():
                try:
                    data = yf.Ticker(symbol).info
                    indices[name] = data.get("regularMarketPrice", "N/A")
                except Exception:
                    indices[name] = "Error fetching data"
    
    return indices

def get_map_link(exchange_info):
    """Generate a Google Maps link for a stock exchange based on its details"""
    if isinstance(exchange_info, dict):
        query = f"{exchange_info['name']}, {exchange_info['address']}, {exchange_info['postal_code']}, {exchange_info['country']}"
    else:
        query = exchange_info
    
    return f"https://www.google.com/maps/search/?api=1&query={query.replace(' ', '+')}"