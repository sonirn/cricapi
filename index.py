import requests
from bs4 import BeautifulSoup as bs
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
# Ensures JSON output matches the order of the README example
app.json.sort_keys = False 
CORS(app)

# Standard headers to bypass basic scraping blocks
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Cache-Control': 'no-cache'
}

@app.route('/')
def home():
    return jsonify({'Code': 200, 'message': 'Automation API Online'})

@app.route('/live_matches')
@app.route('/matches')
def live_matches():
    try:
        # Fetches IDs and Titles for currently live matches
        res = requests.get("https://www.cricbuzz.com/cricket-match/live-scores", headers=headers, timeout=10)
        soup = bs(res.content, 'lxml')
        matches = []
        
        for match in soup.find_all('div', class_='cb-mtch-lst'):
            link = match.find('a', href=True)
            if link and '/live-cricket-scores/' in link['href']:
                m_id = link['href'].split('/')[2]
                title = match.find('h3').text.strip() if match.find('h3') else "Live Match"
                matches.append({"id": m_id, "title": title})
        
        return jsonify(matches)
    except Exception as e:
        return jsonify([])

@app.route('/score', methods=['GET'])
def score():
    match_id = request.args.get('id')
    if not match_id:
        return jsonify({"error": "No ID provided"}), 400
        
    try:
        r = requests.get(f'https://www.cricbuzz.com/live-cricket-scores/{match_id}', headers=headers, timeout=10)
        soup = bs(r.content, 'lxml')
        
        # Selectors updated based on the "Breaking Changes" note in the README
        title = soup.find("h1", class_="cb-nav-hdr").text.strip().replace(", Commentary", "") if soup.find("h1") else "Data Not Found"
        status = soup.find("div", class_="cb-text-inprogress").text.strip() if soup.find("div", class_="cb-text-inprogress") else "Live"
        live_score = soup.find("span", class_="cb-font-20 text-bold").text.strip() if soup.find("span", class_="cb-font-20 text-bold") else "Scores updating..."
        
        # Returning a clean JSON object for your dashboard automation
        return jsonify({
            "title": title,
            "update": status,
            "livescore": live_score
        })
    except:
        return jsonify({"title": "Data not Found", "update": "Offline", "livescore": "-"})

if __name__ == '__main__':
    # For local testing; Vercel will ignore this and use its own runner
    app.run(host='0.0.0.0', port=5000)
