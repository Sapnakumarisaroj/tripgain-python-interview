import json
from datetime import datetime, timedelta
import pytz
from playwright.sync_api import sync_playwright
import re

def scrape_flights(origin="Bangalore", destination="Delhi", journey_date=None):
    """Scrape flights from budgetticket.in and save to JSON"""
    
    flights_data = []
    if journey_date is None:
        journey_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    
    print(f"\n{'='*60}")
    print(f"Flight Search: {origin} → {destination} on {journey_date}")
    print(f"{'='*60}\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_default_timeout(30000)

        try:
            # Navigate to website
            page.goto("https://www.budgetticket.in")
            page.wait_for_timeout(3000)
            
            # Fill origin
            origin_selectors = ["input[placeholder*='From' i]", "input[placeholder*='Origin' i]"]
            for selector in origin_selectors:
                try:
                    field = page.wait_for_selector(selector, timeout=5000)
                    field.fill(origin)
                    page.keyboard.press("ArrowDown")
                    page.keyboard.press("Enter")
                    page.wait_for_timeout(1000)
                    break
                except:
                    continue
            
            # Fill destination
            dest_selectors = ["input[placeholder*='To' i]", "input[placeholder*='Destination' i]"]
            for selector in dest_selectors:
                try:
                    field = page.wait_for_selector(selector, timeout=5000)
                    field.fill(destination)
                    page.keyboard.press("ArrowDown")
                    page.keyboard.press("Enter")
                    page.wait_for_timeout(1000)
                    break
                except:
                    continue
            
            # Fill date
            date_selectors = ["input[placeholder*='Date' i]", "input[type='date']"]
            for selector in date_selectors:
                try:
                    field = page.wait_for_selector(selector, timeout=5000)
                    field.fill(journey_date)
                    page.wait_for_timeout(1000)
                    break
                except:
                    continue
            
            # Submit search
            search_selectors = ["button:has-text('Search')", "input[type='submit']"]
            for selector in search_selectors:
                try:
                    btn = page.wait_for_selector(selector, timeout=5000)
                    btn.click()
                    break
                except:
                    continue
            
            # Wait for results
            page.wait_for_timeout(8000)
            
            # Extract flights
            flight_selectors = [".flight-listing", ".flight-card", "[class*='flight']"]
            flights = []
            
            for selector in flight_selectors:
                flights = page.query_selector_all(selector)
                if len(flights) > 0:
                    break
            
            if flights:
                print(f"Found {len(flights)} flight elements")
                current_utc = datetime.now(pytz.UTC).isoformat()
                
                for idx, flight in enumerate(flights[:25], 1):
                    try:
                        text = flight.inner_text()
                        
                        # Extract using regex
                        airline_match = re.search(r'(IndiGo|Air India|SpiceJet|Vistara|AirAsia|Go First)', text)
                        airline = airline_match.group(1) if airline_match else "N/A"
                        
                        flight_num_match = re.search(r'([A-Z0-9]{2}-\d{3,4}|[A-Z]{2}\d{3,4})', text)
                        flight_number = flight_num_match.group(1) if flight_num_match else "N/A"
                        
                        times = re.findall(r'\d{2}:\d{2}', text)
                        departure = times[0] if len(times) >= 1 else "N/A"
                        arrival = times[1] if len(times) >= 2 else "N/A"
                        
                        price_match = re.search(r'₹[\d,]+', text)
                        price = price_match.group(0) if price_match else "N/A"
                        
                        if airline != "N/A" or price != "N/A":
                            flights_data.append({
                                "airline": airline,
                                "flight_number": flight_number,
                                "departure": departure,
                                "arrival": arrival,
                                "price": price,
                                "origin": origin,
                                "destination": destination,
                                "searchdatetime": current_utc
                            })
                            print(f"  [{idx}] {airline} {flight_number} | {departure}→{arrival} | {price}")
                    except:
                        continue
            else:
                print("No flights found")

        except Exception as e:
            print(f"Error: {str(e)}")
        
        finally:
            browser.close()

    # Save to JSON
    output_file = "c:\\Iween\\flight_results.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(flights_data, f, indent=4, ensure_ascii=False)
    
    print(f"\n{'='*60}")
    print(f"Total Flights: {len(flights_data)}")
    print(f"Saved to: {output_file}")
    print(f"{'='*60}\n")
    
    return flights_data


if __name__ == "__main__":
    scrape_flights()
