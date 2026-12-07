"""Eğitsel Balık Tutma Oyunu testleri. Çalıştırma: python test_oyun.py"""
import csv
import glob
import os
import shutil
import sys
import tempfile
import types
import unittest
from unittest import mock

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
from oyun_araclari import SoruDestesi, OturumKaydi


class SahteSaat:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class SoruDestesiTestleri(unittest.TestCase):
    def test_her_soru_esit_sayida_ve_art_arda_tekrar_yok(self):
        import random
        sorular = list(range(30))
        d = SoruDestesi(sorular, random.Random(1))
        cikan = [d.siradaki() for _ in range(300)]
        for s in sorular:
            self.assertEqual(cikan.count(s), 10)
        self.assertFalse(any(a == b for a, b in zip(cikan, cikan[1:])))

    def test_bos_liste(self):
        self.assertIsNone(SoruDestesi([]).siradaki())


class OturumKaydiTestleri(unittest.TestCase):
    def test_csv_ve_ozet(self):
        klasor = tempfile.mkdtemp()
        saat = SahteSaat()
        k = OturumKaydi("oyun", klasor=klasor, saat=saat)
        k.soru_gosterildi("S1"); saat.t = 30
        k.yakalandi("S1", "LAN", True); k.oyuncu_degisti()
        k.soru_gosterildi("S2"); k.yakalandi("S2", "Fiber", False); saat.t = 120
        k.kapat(); k.kapat()  # iki kez kapatmak sorun çıkarmaz
        with open(k.yol, encoding="utf-8-sig") as f:
            satirlar = list(csv.reader(f, delimiter=";"))
        self.assertEqual(satirlar[0], OturumKaydi.ALANLAR)
        self.assertIn(["gosterilen_soru", "2"], satirlar)
        self.assertIn(["dogru_yakalama", "1"], satirlar)
        self.assertIn(["oyuncu_sayisi", "2"], satirlar)
        self.assertIn(["sure_dk", "2.0"], satirlar)
        shutil.rmtree(klasor)


class Rect:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    @property
    def topleft(self):
        return (self.x, self.y)

    @topleft.setter
    def topleft(self, v):
        self.x, self.y = v

    def colliderect(self, o):
        return self.x < o.x + o.w and o.x < self.x + self.w and self.y < o.y + o.h and o.y < self.y + self.h

    def __getattr__(self, ad):
        return mock.MagicMock()


class Yuzey(mock.MagicMock):
    def get_size(self): return (40, 40)
    def get_width(self): return 40
    def get_height(self): return 40
    def get_rect(self, **kw): return Rect(0, 0, 40, 40)


def sahte_pygame(olay_senaryosu, tuslar):
    pg = types.ModuleType("pygame")
    pg.QUIT, pg.KEYDOWN = 1, 2
    pg.K_SPACE, pg.K_r, pg.K_n, pg.K_ESCAPE, pg.K_UP, pg.K_DOWN, pg.K_LEFT, pg.K_RIGHT = range(10, 18)
    pg.SRCALPHA = 0
    pg.error = Exception
    pg.Rect = Rect
    pg.Surface = lambda *a, **k: Yuzey()
    pg.init = lambda: None
    pg.quit = lambda: None
    pg.display = types.SimpleNamespace(set_mode=lambda *a: Yuzey(), set_caption=lambda *a: None, update=lambda: None)
    pg.time = types.SimpleNamespace(Clock=lambda: types.SimpleNamespace(tick=lambda f: None))
    font = types.SimpleNamespace(render=lambda *a, **k: Yuzey())
    pg.font = types.SimpleNamespace(SysFont=lambda *a, **k: font)
    pg.image = types.SimpleNamespace(load=lambda p: Yuzey())
    pg.transform = types.SimpleNamespace(scale=lambda s, size: s)
    pg.draw = types.SimpleNamespace(polygon=lambda *a: None, circle=lambda *a: None, lines=lambda *a: None, rect=lambda *a: None)
    pg.mouse = types.SimpleNamespace(get_pressed=lambda: (0, 0, 0))
    pg.key = types.SimpleNamespace(get_pressed=lambda: tuslar)
    kare = {"no": 0}
    def olaylar():
        kare["no"] += 1
        return [types.SimpleNamespace(type=t, key=k) for (t, k) in olay_senaryosu.get(kare["no"], [])]
    pg.event = types.SimpleNamespace(get=olaylar)
    return pg, kare


class TusDurumu(dict):
    def __getitem__(self, k):
        return self.get(k, False)


class OyunCalistirmaTesti(unittest.TestCase):
    def calistir(self, senaryo, tuslar_kare=None):
        klasor = tempfile.mkdtemp()
        for f in ("fish.py", "oyun_araclari.py", "questions.txt"):
            shutil.copy(os.path.join(BURASI, f), klasor)
        tuslar = TusDurumu()
        pg, kare = sahte_pygame(senaryo, tuslar)
        if tuslar_kare:
            eski = pg.event.get
            def olaylar():
                sonuc = eski()
                tuslar.clear()
                tuslar.update(tuslar_kare.get(kare["no"], {}))
                return sonuc
            pg.event.get = olaylar
        cikti = []
        with mock.patch.dict(sys.modules, {"pygame": pg}), \
             mock.patch("builtins.print", lambda *a, **k: cikti.append(" ".join(map(str, a)))), \
             mock.patch.object(sys, "argv", ["fish.py"]):
            sys.modules.pop("oyun_araclari", None)
            sys.path.insert(0, klasor)
            try:
                with self.assertRaises(SystemExit):
                    yol = os.path.join(klasor, "fish.py")
                    exec(compile(open(yol, encoding="utf-8").read(), yol, "exec"),
                         {"__file__": yol, "__name__": "__main__"})
            finally:
                sys.path.remove(klasor)
                sys.modules.pop("oyun_araclari", None)
                os.chdir(BURASI)
        kayitlar = sorted(glob.glob(os.path.join(klasor, "kayitlar", "*.csv")))
        icerik = [list(csv.reader(open(k, encoding="utf-8-sig"), delimiter=";")) for k in kayitlar]
        shutil.rmtree(klasor)
        return cikti, kayitlar, icerik

    def test_klavye_ile_tam_senaryo(self):
        S = lambda k: (2, k)
        senaryo = {3: [S(10)], 20: [S(12)], 40: [S(13)], 41: [S(10)], 60: [(1, None)]}
        # 5-15. karelerde aşağı ve sola, 15-19 yukarı
        tuslar = {k: {15: True, 16: True} for k in range(5, 15)}  # DOWN + LEFT
        tuslar.update({k: {14: True} for k in range(15, 19)})  # UP
        cikti, kayitlar, icerik = self.calistir(senaryo, tuslar)
        self.assertEqual([c for c in cikti if "kritik" in c], [])
        self.assertEqual(len(kayitlar), 2)
        ilk = icerik[0]
        self.assertIn(["oyuncu_sayisi", "2"], ilk)
        olaylar = [r[4] for r in ilk[1:] if len(r) > 4]
        self.assertEqual(olaylar[0], "oturum_basladi")
        self.assertIn("soru_gosterildi", olaylar)
        self.assertEqual(olaylar[-1], "oturum_bitti")

    def test_pencere_menude_kapatilinca_kayit_acilmaz(self):
        cikti, kayitlar, _ = self.calistir({5: [(1, None)]})
        self.assertEqual([c for c in cikti if "kritik" in c], [])
        self.assertEqual(kayitlar, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
