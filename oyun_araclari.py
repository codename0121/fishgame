"""Eğitsel Balık Tutma Oyunu için yardımcı sınıflar.

- SoruDestesi: soruları karışık ama eşit sıklıkta gösterir
- OturumKaydi: her oyunun skor özetini CSV olarak kaydeder
"""
import csv
import os
import random
import time
from datetime import datetime


class SoruDestesi:
    """Soruları karıştırıp sırayla verir; deste bitmeden hiçbir soru tekrar gelmez.

    Böylece her soru sınıfta eşit sayıda gösterilir. Yeni deste, bir önceki
    destenin son sorusuyla başlamaz.
    """

    def __init__(self, sorular, rastgele=None):
        self.sorular = list(sorular)
        self.rnd = rastgele or random.Random()
        self.deste = []
        self.son = None

    def siradaki(self):
        if not self.sorular:
            return None
        if not self.deste:
            self.deste = list(range(len(self.sorular)))
            self.rnd.shuffle(self.deste)
            if len(self.deste) > 1 and self.deste[-1] == self.son:
                self.deste[0], self.deste[-1] = self.deste[-1], self.deste[0]
        i = self.deste.pop()
        self.son = i
        return self.sorular[i]


class OturumKaydi:
    """Oturum boyunca olanları 'kayitlar' klasörüne CSV olarak yazar.

    Oyuncu adı tutulmaz; yalnızca oyuncu sıra numarası tutulur.
    """

    ALANLAR = ["zaman", "gecen_sn", "mod", "oyuncu_no", "olay", "soru", "yakalanan_cevap", "dogru_mu"]

    def __init__(self, mod, klasor="kayitlar", simdi=datetime.now, saat=time.monotonic):
        self.mod = mod
        self.simdi = simdi
        self.saat = saat
        self.baslangic = saat()
        os.makedirs(klasor, exist_ok=True)
        kok = f"oturum_{simdi().strftime('%Y%m%d_%H%M%S')}_{mod}"
        self.yol = os.path.join(klasor, kok + ".csv")
        sira = 2
        while os.path.exists(self.yol):  # aynı saniyede ikinci oturum eskisinin üstüne yazmasın
            self.yol = os.path.join(klasor, f"{kok}_{sira}.csv")
            sira += 1
        self.dosya = open(self.yol, "w", newline="", encoding="utf-8-sig")  # Excel Türkçe karakterleri doğru açsın
        self.yazici = csv.writer(self.dosya, delimiter=";")
        self.yazici.writerow(self.ALANLAR)
        self.oyuncu_no = 1
        self.gosterilen = 0
        self.dogru = 0
        self.yanlis = 0
        self._yaz("oturum_basladi")

    def _yaz(self, olay, soru="", cevap="", dogru=""):
        self.yazici.writerow([self.simdi().strftime("%H:%M:%S"), round(self.saat() - self.baslangic, 1),
                              self.mod, self.oyuncu_no, olay, soru, cevap, dogru])
        self.dosya.flush()  # oyun kapanırsa veri kaybolmasın

    def soru_gosterildi(self, soru):
        self.gosterilen += 1
        self._yaz("soru_gosterildi", soru)

    def yakalandi(self, soru, cevap, dogru_mu):
        if dogru_mu:
            self.dogru += 1
        else:
            self.yanlis += 1
        self._yaz("yakalandi", soru, cevap, "evet" if dogru_mu else "hayir")

    def oyuncu_degisti(self):
        self.oyuncu_no += 1
        self._yaz("oyuncu_degisti")

    def ozet(self):
        sure = self.saat() - self.baslangic
        return {
            "mod": self.mod,
            "sure_dk": round(sure / 60, 1),
            "oyuncu_sayisi": self.oyuncu_no,
            "gosterilen_soru": self.gosterilen,
            "dogru_yakalama": self.dogru,
            "yanlis_yakalama": self.yanlis,
        }

    def kapat(self):
        if self.dosya.closed:
            return
        self._yaz("oturum_bitti")
        self.yazici.writerow([])
        for k, v in self.ozet().items():
            self.yazici.writerow([k, v])
        self.dosya.close()
