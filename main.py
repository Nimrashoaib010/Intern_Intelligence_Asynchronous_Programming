import streamlit as st
import asyncio
import aiohttp
from bs4 import BeautifulSoup
import json
from io import BytesIO

# Async function to extract title and content
def extract_data(html):
    soup = BeautifulSoup(html, 'html.parser')
    title = soup.title.string.strip() if soup.title else "No Title Found"
    paragraphs = soup.find_all('p')
    content = ' '.join(p.get_text().strip() for p in paragraphs[:5])  # first 5 paragraphs
    return {"title": title, "content": content}

# Async function to fetch one URL
async def fetch(session, url):
    try:
        async with session.get(url, timeout=10) as response:
            if response.status == 200:
                html = await response.text()
                return extract_data(html)
            else:
                return {"title": f"Failed ({response.status})", "content": "N/A"}
    except Exception as e:
        return {"title": "Error", "content": str(e)}

# Async function to handle all fetch tasks
async def scrape_all(urls):
    async with aiohttp.ClientSession() as session:
        tasks = [fetch(session, url.strip()) for url in urls if url.strip()]
        return await asyncio.gather(*tasks)

# Convert list to downloadable JSON bytes
def convert_to_json(data):
    return BytesIO(json.dumps(data, indent=2, ensure_ascii=False).encode('utf-8'))

# Streamlit UI
st.title("🌐 Async Web Scraper with Streamlit")
st.markdown("Paste multiple URLs (one per line), click **Scrape**, and view results!")

user_input = st.text_area("Enter URLs (one per line)", height=200)

if st.button("🚀 Scrape"):
    urls = user_input.strip().split('\n')
    if not urls or urls == ['']:
        st.warning("⚠️ Please enter at least one URL.")
    else:
        with st.spinner("Scraping in progress..."):
            results = asyncio.run(scrape_all(urls))
            st.success("✅ Scraping completed!")

            # Display results
            for i, result in enumerate(results):
                st.subheader(f"{i+1}. {result['title']}")
                st.write(result["content"][:500] + "..." if result["content"] != "N/A" else "No content.")

            # Download button
            json_bytes = convert_to_json(results)
            st.download_button(
                label="📁 Download JSON",
                data=json_bytes,
                file_name="scraped_data.json",
                mime="application/json"
            )
