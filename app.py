import streamlit as st
from agent import currency_tool_func, stock_tool_func
from utils import get_map_link, get_closest_country_match, get_major_stock_exchange_locations

st.set_page_config(page_title="Country Currency & Stock Market Explorer", layout="centered")

st.title("🌍 Country Currency & Stock Market Explorer")

st.markdown("""
This app provides currency and stock market information for countries around the world.
Enter any country name to get started.
""")

country = st.text_input("Enter a country name", "")

if country:
    with st.spinner(f"Searching for information about {country}..."):
        # Try to find closest match for entered country
        suggested_country = get_closest_country_match(country)
        
        # If we found a different match, show a message
        if suggested_country.lower() != country.lower():
            st.info(f"Showing results for '{suggested_country}' instead of '{country}'")
            country = suggested_country
        
        # Currency information section
        st.subheader(f"💱 Currency & Exchange Rates for {country}")
        currency_info = currency_tool_func(country)
        
        if "Error" in currency_info or "not found" in currency_info:
            st.error(f"Could not find currency information for {country}")
        else:
            st.code(currency_info)

        # Stock indices section
        st.subheader(f"📈 Stock Indices in {country}")
        stock_info = stock_tool_func(country)
        
        if stock_info == "No stock data found for this country." or not stock_info:
            st.warning(f"No stock market indices found for {country}. Major stock markets might be operating in neighboring countries or regional financial hubs.")
        else:
            st.code(stock_info)

        # Stock Exchange Locations section
        st.subheader("📍 Main Stock Exchange Locations")
        exchange_locations = get_major_stock_exchange_locations(country)
        
        if exchange_locations:
            for idx, location in enumerate(exchange_locations):
                with st.expander(f"{location['name']}", expanded=True if idx==0 else False):
                    st.markdown(f"**Address:** {location['address']}")
                    st.markdown(f"**Postal Code:** {location['postal_code']}")
                    st.markdown(f"**Country:** {location['country']}")
                    
                    # Generate map link for this specific exchange
                    map_query = f"{location['name']}, {location['address']}, {location['postal_code']}, {location['country']}"
                    map_link = get_map_link(map_query)
                    st.markdown(f"[View on Google Maps 🗺️]({map_link})", unsafe_allow_html=True)
        else:
            st.warning(f"No stock exchange location information available for {country}.")
        
        # Additional information section
        st.markdown("---")
        st.info("""
        **Note:** Stock market data availability varies by country. 
        Some nations may not have their own exchanges or may use regional markets.
        Exchange rates are shown against major world currencies (USD, EUR, GBP, INR).
        """)