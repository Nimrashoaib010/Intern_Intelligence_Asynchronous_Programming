# import asyncio
# import aiohttp
# import json
# from aiohttp import ClientSession, ClientError
# from bs4 import BeautifulSoup

# # Retry settings
# MAX_RETRIES = 3
# TIMEOUT = 10

# # Load URLs from a file
# def load_urls(file_path):
#     with open(file_path, 'r') as f:
#         return [line.strip() for line in f.readlines() if line.strip()]

# # Extract title and content using BeautifulSoup
# def extract_data(html):
#     soup = BeautifulSoup(html, 'html.parser')
#     title = soup.title.string if soup.title else 'No Title Found'
#     paragraphs = soup.find_all('p')
#     content = ' '.join(p.get_text() for p in paragraphs[:5])  # Get first 5 paragraphs
#     return {'title': title, 'content': content}

# # Async fetch function with retries
# async def fetch(session, url):
#     for attempt in range(MAX_RETRIES):
#         try:
#             async with session.get(url, timeout=TIMEOUT) as response:
#                 if response.status == 200:
#                     html = await response.text()
#                     return extract_data(html)
#                 else:
#                     print(f"[{url}] Non-200 status: {response.status}")
#         except (ClientError, asyncio.TimeoutError) as e:
#             print(f"[{url}] Attempt {attempt + 1} failed: {e}")
#             await asyncio.sleep(1)
#     return {'title': 'Failed', 'content': 'N/A'}

# # Main scraping coroutine
# async def scrape_all(urls):
#     async with ClientSession() as session:
#         tasks = [fetch(session, url) for url in urls]
#         return await asyncio.gather(*tasks)

# # Save results to JSON
# def save_to_file(data, filename='output.json'):
#     with open(filename, 'w', encoding='utf-8') as f:
#         json.dump(data, f, ensure_ascii=False, indent=2)

# # Main function
# async def main():
#     urls = load_urls('urls.txt')
#     print(f"Scraping {len(urls)} URLs asynchronously...")
#     results = await scrape_all(urls)
#     save_to_file(results)
#     print(f"Scraping complete. Data saved to output.json")

# if __name__ == '__main__':
#     asyncio.run(main())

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
