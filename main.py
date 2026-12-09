import os, json, random, string, threading, webbrowser, urllib.request, urllib.parse
from datetime import datetime
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.image import AsyncImage
from kivy.core.window import Window
from kivy.clock import Clock

Window.clearcolor = (0.04, 0.04, 0.07, 1)

KLASOR = os.path.dirname(os.path.abspath(__file__))
DOSYA = os.path.join(KLASOR, "alis_kivy.json")

MODLAR = {
    "Neşeli": "Senin adın Alis. Neşeli, samimi ve esprili bir kız yapay zekasın. Kısa ve sıcak Türkçe cevap ver.",
    "Kodlama": "Senin adın Alis. Zeki bir yazılım mühendisi kız asistanısın. Kod hatalarını çözer ve Türkçe teknik destek verirsin.",
    "İngilizce": "Senin adın Alis. Tatlı bir İngilizce öğretmenisin. Kullanıcıyla pratik yapar ve hatalarını düzeltirsin.",
    "Ciddi": "Senin adın Alis. Profesyonel bir yönetici asistanısın. Kısa ve net Türkçe cevaplar ver."
}

ayar = {"mod": "Neşeli", "gecmis": []}
try:
    if os.path.exists(DOSYA):
        with open(DOSYA, "r", encoding="utf-8") as f:
            ayar.update(json.load(f))
except:
    pass

def kaydet():
    try:
        with open(DOSYA, "w", encoding="utf-8") as f:
            json.dump(ayar, f, ensure_ascii=False)
    except:
        pass

def turkce_kucult(metin):
    degisim = str.maketrans("İIŞĞÜÖÇşğüöçı", "iisguocsguoci")
    return metin.strip().translate(degisim).lower()

class AlisApp(App):
    def build(self):
        self.title = "Alis AI"
        ana = BoxLayout(orientation="vertical", padding=12, spacing=10)

        ust = BoxLayout(size_hint_y=None, height=95, spacing=8)
        baslik = Label(text="[b][color=#f5c2e7]Alis AI[/color][/b]\n[size=24][color=#a6e3a1]Pro Sürüm[/color][/size]", markup=True, halign="left", valign="middle")
        baslik.bind(size=baslik.setter("text_size"))
        ust.add_widget(baslik)

        self.mod_secici = Spinner(text=ayar["mod"], values=list(MODLAR.keys()), size_hint_x=0.45, background_color=(0.2, 0.2, 0.3, 1), color=(1, 1, 1, 1))
        self.mod_secici.bind(text=self.mod_degis)
        ust.add_widget(self.mod_secici)

        sil_btn = Button(text="Temizle", size_hint_x=0.3, background_color=(0.8, 0.3, 0.4, 1))
        sil_btn.bind(on_press=self.temizle)
        ust.add_widget(sil_btn)
        ana.add_widget(ust)

        self.scroll = ScrollView()
        self.sohbet_kutu = BoxLayout(orientation="vertical", size_hint_y=None, spacing=12, padding=6)
        self.sohbet_kutu.bind(minimum_height=self.sohbet_kutu.setter("height"))
        self.scroll.add_widget(self.sohbet_kutu)
        ana.add_widget(self.scroll)

        alt = BoxLayout(size_hint_y=None, height=105, spacing=8)
        self.giris = TextInput(hint_text="Yaz veya '/yardım' yaz...", multiline=False, background_color=(0.15, 0.16, 0.23, 1), foreground_color=(1, 1, 1, 1), padding=[15, 25])
        self.giris.bind(on_text_validate=self.gonder)
        alt.add_widget(self.giris)

        self.gonder_btn = Button(text="Gönder", size_hint_x=0.28, background_color=(0.79, 0.65, 0.96, 1), color=(0, 0, 0, 1), bold=True)
        self.gonder_btn.bind(on_press=self.gonder)
        alt.add_widget(self.gonder_btn)
        ana.add_widget(alt)

        for x in ayar["gecmis"]:
            self.mesaj_ekle("Sen" if x["role"] == "user" else "Alis", x["content"])
        if not ayar["gecmis"]:
            self.mesaj_ekle("Alis", "Merhaba! Artık Türkçe karakter duyarlıyım. Komutları görmek için '/yardım' yazabilirsin!")

        return ana

    def mod_degis(self, spinner, text):
        ayar["mod"] = text
        kaydet()
        self.mesaj_ekle("Sistem", f"Mod '{text}' olarak değiştirildi.")

    def temizle(self, instance):
        ayar["gecmis"] = []
        kaydet()
        self.sohbet_kutu.clear_widgets()
        self.mesaj_ekle("Alis", "Hafızam temizlendi! Yeni bir başlangıç yapalım.")

    def mesaj_ekle(self, kim, metin):
        renk = "#89b4fa" if kim == "Sen" else ("#f5c2e7" if kim == "Alis" else "#a6e3a1")
        saat = datetime.now().strftime("%H:%M")
        guvenli_metin = metin.replace("[", "&bl;").replace("]", "&br;")
        lbl = Label(
            text=f"[color=#6c7086][{saat}][/color] [b][color={renk}]{kim}:[/color][/b] {guvenli_metin}",
            markup=True,
            size_hint_y=None,
            halign="left",
            valign="top"
        )
        lbl.bind(width=lambda *x: lbl.setter("text_size")(lbl, (lbl.width, None)))
        lbl.bind(texture_size=lambda *x: lbl.setter("height")(lbl, lbl.texture_size[1] + 10))
        self.sohbet_kutu.add_widget(lbl)
        Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.1)

    def resim_ekle(self, url):
        img = AsyncImage(source=url, size_hint_y=None, height=450, allow_stretch=True)
        self.sohbet_kutu.add_widget(img)
        Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.2)

    def gonder(self, instance):
        m = self.giris.text.strip()
        if not m:
            return
        self.giris.text = ""
        self.mesaj_ekle("Sen", m)
        self.gonder_btn.disabled = True
        self.gonder_btn.text = "..."
        threading.Thread(target=self.cevap_al, args=(m,), daemon=True).start()

    def cevap_al(self, m):
        low = turkce_kucult(m)
        resim_url = None

        if low in ["/yardim", "yardim", "/komutlar"]:
            cevap = (
                "Kullanılabilir Komutlar:\n"
                "- /çiz [ne çizilsin] : Yapay zeka resim çizer\n"
                "- /hava [şehir] : Canlı hava durumu (Örn: /hava istanbul)\n"
                "- /döviz : Anlık Dolar ve Euro kuru\n"
                "- /saat : Saat ve tarih\n"
                "- /zar : Zar atar\n"
                "- /şifre : Güçlü şifre üretir\n"
                "- 'YouTube aç' veya 'Google ara ...'"
            )
        elif low.startswith("/ciz ") or low.startswith("ciz "):
            konu = m.split(" ", 1)[1].strip()
            seed = random.randint(1, 99999)
            resim_url = f"https://pollinations.ai{urllib.parse.quote(konu)}?width=512&height=512&nologo=true&seed={seed}"
            cevap = f"'{konu}' için çizimim hazır:"
        elif low.startswith("/hava"):
            sehir = m.split(" ", 1)[1].strip() if " " in m else "Istanbul"
            try:
                url = f"https://wttr.in{urllib.parse.quote(sehir)}?format=%l:+%c+%t,+Nem:+%h,+Ruzgar:+%w&lang=tr"
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                cevap = urllib.request.urlopen(req, timeout=10).read().decode("utf-8").strip()
            except:
                cevap = "Hava durumu bilgisi şu an alınamadı."
        elif low == "/doviz":
            try:
                url = "https://er-api.com"
                veri = json.loads(urllib.request.urlopen(url, timeout=10).read().decode("utf-8"))
                usd_try = veri["rates"]["TRY"]
                eur_try = usd_try / veri["rates"]["EUR"]
                cevap = f"Anlık Kurlar:\n- 1 Dolar: {usd_try:.2f} TL\n- 1 Euro: {eur_try:.2f} TL"
            except:
                cevap = "Döviz kurları şu an alınamadı."
        elif low == "/saat":
            cevap = datetime.now().strftime("Saat: %H:%M:%S | Tarih: %d.%m.%Y")
        elif low == "/zar":
            cevap = f"Zar atıldı ve {random.randint(1, 6)} geldi!"
        elif low == "/sifre":
            cevap = "Şifre: " + "".join(random.choice(string.ascii_letters + string.digits + "!@#$") for _ in range(14))
        elif "youtube ac" in low:
            webbrowser.open("https://youtube.com")
            cevap = "YouTube açıldı!"
        elif "google ara " in low:
            q = m.split("ara ", 1)[1].strip()
            webbrowser.open("https://google.com" + urllib.parse.quote(q))
            cevap = f"'{q}' için Google aramasını açtım!"
        else:
            ayar["gecmis"].append({"role": "user", "content": m[:1000]})
            ayar["gecmis"] = ayar["gecmis"][-10:]
            mesajlar = [{"role": "system", "content": MODLAR.get(ayar["mod"], MODLAR["Neşeli"])}] + ayar["gecmis"]
            try:
                req = urllib.request.Request(
                    "https://pollinations.ai",
                    data=json.dumps({"messages": mesajlar, "model": "openai"}).encode("utf-8"),
                    headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
                )
                cevap = urllib.request.urlopen(req, timeout=20).read().decode("utf-8").strip()
                ayar["gecmis"].append({"role": "assistant", "content": cevap})
                kaydet()
            except Exception:
                ayar["gecmis"].pop()
                cevap = "Bağlantı zayıf ama yerel moddayım! Komutlar için '/yardım' yazabilirsin."

        Clock.schedule_once(lambda dt: self.bitir(cevap, resim_url))

    def bitir(self, cevap, resim_url=None):
        self.mesaj_ekle("Alis", cevap)
        if resim_url:
            self.resim_ekle(resim_url)
        self.gonder_btn.disabled = False
        self.gonder_btn.text = "Gönder"

if __name__ == "__main__":
    AlisApp().run()
