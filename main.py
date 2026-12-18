import os, json, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}/"
admin_id = None
approved = set()
state = {}

Q = [
("1. Жол белгилери неше топарға бөлинеди?",["4","5","7"],2),
("2. Жүргизиўшиниң миннетлери қайсы ҳүжжетте белгиленген?",["Жол ҳәрекети қағыйдаларында","Конституцияда","Ҳәкимшилик жуўапкершилик кодексинде"],0),
("3. Қайсы ҳәрекет тыйым салынады?",["Қаўипсизлик белбеўин тағыў","Ҳәрекет ўақтында телефоннан пайдаланыў","Айнаны тазалаў"],1),
("4. Тезлик шеклеўи белгиси қайсы топарға киреди?",["Ескертиўши","Тыйым салыўшы","Мәлимлеме"],1),
("5. Пиядалар өтиў орнына жақынлағанда не қылыў керек?",["Тезликти асырыў","Тоқтап жол бериў","Сигнал бериў"],1),
("6. Қызыл шырақ жанғанда не қылынады?",["Өтип кетиледи","Тоқталады","Тезлик азайтылады"],1),
("7. Сары шырақ нени билдиреди?",["Ҳәрекетке таярланыўды","Тоқтаўды","Тез жүриўди"],0),
("8. Жасыл шырақ жанғанда?",["Тоқталады","Ҳәрекетке рухсат бериледи","Тек оңға бурылады"],1),
("9. Қайсы жағдайда сигнал бериўге болады?",["Қалада қәлеген ўақытта","Қаўип туўылғанда","Түнде"],1),
("10. Алдыңғы машинаға жақын жүриў неге қаўипли?",["Жанармай көбейеди","Тоқтаўға ўақыт жетпейди","Шина ескиреди"],1),
("11. Бурылыў алдынан не қылыў керек?",["Сигнал бериў","Тезликти асырыў","Фараны өшириў"],0),
("12. Қайсы жерде тоқтаўға болмайды?",["Тротуарда","Арнаўлы турақта","Кең көшеде"],0),
("13. Түнде қала сыртында қайсы фара жағылады?",["Жақын жарық","Узақ жарық","Тек габарит"],1),
("14. Жол кесилисинде кимге жол бериледи?",["Оң жақтан келгенге","Шеп жақтан келгенге","Үлкен машинаға"],0),
("15. Қайсы ҳүжжет жүргизиўшиде болыўы керек?",["Гүўалық","Диплом","Паспорт көширмеси ғана"],0),
("16. Жолдың қатнаў бөлеги деген не?",["Тротуар","Машиналар жүретуғын бөлек"],1),
("17. Қайсы жағдайда апат шырағы жағылады?",["Машина бузылғанда","Жаңбырда","Қалада"],0),
("18. Пияда қай жерден өтиўи керек?",["Қәлеген жерден","Пиядалар өтиў орнынан","Машиналар арасынан"],1),
("19. Тезлик асырылса не болады?",["Қаўипсизлик артады","Тоқтаў жолы узарады","Жанармай азаяды"],1),
("20. Қайсы белги «Тоқтаў тыйым салынады»?",["Көк дөңгелек","Қызыл шеңберли көк белги","Үшмүйешлик"],1),
("21. Машинаны артқа жүргизгенде неге қараў керек?",["Артта адам бар-жоғына","Радиоға","Спидометрге ғана"],0),
("22. Жаңбырда жол қандай болады?",["Қурғақтай","Тайғақ болады","Қатты болады"],1),
("23. Қаўипсизлик белбеўи ким тағыўы керек?",["Тек жүргизиўши","Ҳәмме","Ҳеш ким"],1),
("24. Балаларды қай жерде отырғызыў қаўипсиз?",["Алдынғы орынға","Артқы орынға арнаўлы орынлықта","Жүргизиўшиниң тизесине"],1),
("25. Апат болғанда биринши не қылынады?",["Қашып кетиледи","Жәрдем шақырылады ҳәм апат шырағы жағылады","Машина жуўылады"],1),
]

def call(method, data):
    req = urllib.request.Request(API+method, data=json.dumps(data).encode(), headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())
    except Exception as e:
        print(method, e)

def send(chat, text, buttons=None):
    d = {"chat_id": chat, "text": text}
    if buttons:
        d["reply_markup"] = {"inline_keyboard": buttons}
    call("sendMessage", d)

def ask(chat, uid):
    i, score = state[uid]
    q, opts, _ = Q[i]
    btns = [[{"text": o, "callback_data": f"a:{j}"}] for j, o in enumerate(opts)]
    send(chat, q, btns)

def handle(u):
    global admin_id
    if "message" in u:
        m = u["message"]; chat = m["chat"]["id"]; uid = m["from"]["id"]; text = m.get("text","")
        name = m["from"].get("first_name","")
        if text.startswith("/admin"):
            if text.strip() == "/admin adilbay2026":
                admin_id = uid; approved.add(uid)
                send(chat, "Сен админ болдың. Енди /start бас.")
            else:
                send(chat, "Код қәте.")
            return
        if text.startswith("/start"):
            if uid in approved:
                send(chat, "Сәлем! Тестти баслаў ушын түймени бас.", [[{"text":"Тестти баслаў","callback_data":"test"}]])
            else:
                send(chat, "Сәлем! Бул жабық тест. Рухсат сораў ушын түймени бас.", [[{"text":"Рухсат сораў","callback_data":"req"}]])
            return
        send(chat, "/start бас.")
    if "callback_query" in u:
        c = u["callback_query"]; chat = c["message"]["chat"]["id"]; uid = c["from"]["id"]; data = c["data"]
        name = c["from"].get("first_name","")
        call("answerCallbackQuery", {"callback_query_id": c["id"]})
        if data == "req":
            if admin_id:
                send(admin_id, f"{name} рухсат сорап атыр.", [[{"text":"Рухсат бериў","callback_data":f"ok:{uid}"},{"text":"Бийкарлаў","callback_data":f"no:{uid}"}]])
                send(chat, "Сораўың жиберилди. Жуўап күт.")
            else:
                send(chat, "Админ ҳәзир жоқ, кейинирек урын.")
        elif data.startswith("ok:") and uid == admin_id:
            target = int(data[3:]); approved.add(target)
            send(chat, "Рухсат берилди.")
            send(target, "Саған рухсат берилди! /start бас.")
        elif data.startswith("no:") and uid == admin_id:
            target = int(data[3:])
            send(chat, "Бийкарланды.")
            send(target, "Кешир, рухсат берилмеди.")
        elif data == "test" and uid in approved:
            state[uid] = (0, 0); ask(chat, uid)
        elif data.startswith("a:") and uid in state:
            i, score = state[uid]
            if int(data[2:]) == Q[i][2]:
                score += 1
            i += 1
            if i >= len(Q):
                del state[uid]
                send(chat, f"Тест питти! Нәтийжең: {score}/{len(Q)}")
                if admin_id and admin_id != uid:
                    send(admin_id, f"{name} тестти питкерди: {score}/{len(Q)}")
            else:
                state[uid] = (i, score); ask(chat, uid)

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        try:
            handle(json.loads(self.rfile.read(n)))
        except Exception as e:
            print(e)
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    url = os.environ.get("RENDER_EXTERNAL_URL")
    if url:
        call("setWebhook", {"url": url})
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()
