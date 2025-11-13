from langchain.chat_models import ChatOpenAI
from langchain.agents import initialize_agent, Tool
from langchain.agents.agent_types import AgentType
from dotenv import load_dotenv

from utils import get_currency_and_exchange_rates, get_stock_indices, get_map_link, get_closest_country_match, get_major_stock_exchange_locations

load_dotenv()

llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

def currency_tool_func(country: str):
    # Find closest country match
    matched_country = get_closest_country_match(country)
    
    currency_name, currency_code, rates = get_currency_and_exchange_rates(matched_country)
    
    if currency_name.startswith("Error") or currency_name == "Country not found":
        return f"Error: Could not find currency information for {country}"
    
    if currency_name == "No currency data":
        return f"This country may not have its own currency or the data is unavailable."
    
    return f"""
Currency: {currency_name} ({currency_code})
Exchange Rates:
1 {currency_code} → {rates['USD']} USD
1 {currency_code} → {rates['INR']} INR
1 {currency_code} → {rates['GBP']} GBP
1 {currency_code} → {rates['EUR']} EUR
"""

def stock_tool_func(country: str):
    # Find closest country match
    matched_country = get_closest_country_match(country)
    
    indices = get_stock_indices(matched_country)
    if not indices:
        return "No stock data found for this country."
    
    out = "Stock Indices:\n"
    for name, value in indices.items():
        out += f"{name}: {value}\n"
    return out

def exchange_location_func(country: str):
    # Find closest country match
    matched_country = get_closest_country_match(country)
    
    locations = get_major_stock_exchange_locations(matched_country)
    if not locations:
        return f"No stock exchange location data found for {country}."
    
    out = "Major Stock Exchanges:\n"
    for loc in locations:
        out += f"- {loc['name']}\n"
        out += f"  Address: {loc['address']}\n"
        out += f"  Postal Code: {loc['postal_code']}\n"
        out += f"  Country: {loc['country']}\n\n"
    
    return out

tools = [
    Tool(name="CurrencyTool", func=currency_tool_func, description="Get currency and exchange rate for a country"),
    Tool(name="StockTool", func=stock_tool_func, description="Get stock indices and their values for a country"),
    Tool(name="ExchangeLocationTool", func=exchange_location_func, description="Get major stock exchange locations with addresses and postal codes")
]

agent = initialize_agent(tools, llm, agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION, verbose=True)