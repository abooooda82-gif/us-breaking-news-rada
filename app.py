import os,time,threading,logging
from http.server import HTTPServer,BaseHTTPRequestHandler
import feedparser,requests
logging.basicConfig(level=logging.INFO)
FEEDS={"Federal Reserve":"https://www.federalreserve.gov/feeds/press_all.xml","CNBC":"https://www.cnbc.com/id/100003114/device/rss/rss.html","SEC":"https://www.sec.gov/news/pressreleases.rss","BBC World":"https://feeds.bbci.co.uk/news/world/rss.xml"}
TOKEN=os.getenv("TELEGRAM_BOT_TOKEN")
CHAT=os.getenv("TELEGRAM_CHAT_ID")
seen=set()
def scan():
    initialized=set()
    while True:
        for source,url in FEEDS.items():
            try:
                response=requests.get(url,timeout=12,headers={"User-Agent":"NewsRadar/1.0 contact "+os.getenv("CONTACT_EMAIL","")})
                response.raise_for_status()
                feed=feedparser.parse(response.content)
                if not feed.entries: continue
                for entry in reversed(feed.entries):
                    key=(source,entry.get("id",entry.get("link",entry.title)))
                    if key in seen: continue
                    if source in initialized and TOKEN and CHAT:
                        msg="📰 خبر جديد | "+source+"\n"+entry.title+"\n"+entry.get("link","")
                        r=requests.post("https://api.telegram.org/bot"+TOKEN+"/sendMessage",json={"chat_id":CHAT,"text":msg},timeout=12)
                        if not r.ok:
                            logging.warning("Telegram delivery failed: %s",r.status_code)
                            continue
                    seen.add(key)
                initialized.add(source)
                logging.info("Feed checked: %s",source)
            except Exception:
                logging.warning("Feed check failed: %s",source)
        time.sleep(60)
class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"News radar prototype running")
if __name__=="__main__":
    threading.Thread(target=scan,daemon=True).start()
    HTTPServer(("0.0.0.0",int(os.getenv("PORT","10000"))),Health).serve_forever()
