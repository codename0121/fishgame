# Eğitsel Balık Tutma Oyunu

Pygame ile yazılmış, çoktan seçmeli sorulara dayalı eğitsel bir balık tutma oyunu.
Ekranın üstünde bir soru çıkar; balıkların üzerinde cevap seçenekleri yazar.
Oyuncu doğru cevabı taşıyan balığı oltayla yakalayıp yüzeye çıkarır.

## Kurulum

Python 3.10 veya üstü gerekir.

```
pip install -r requirements.txt
python fish.py
```

## Kontroller

| Tuş | Görevi |
|---|---|
| SPACE | Oyunu başlatır |
| Yukarı / Aşağı ok | Oltayı çeker / salar |
| Sol / Sağ ok veya farenin sol / sağ tuşu | Oltayı sağa-sola götürür |
| N | Sıradaki oyuncu (sınıfta sırayla oynarken) |
| ESC | Oyunu bitirir, skor kaydını kaydeder ve menüye döner |

## Sorular

Sorular `questions.txt` dosyasından okunur. Her satıra bir soru yazılır:

```
SORU:Soru metni?|CEVAP:Doğru cevap|YANCILAR:Yanlış1,Yanlış2,Yanlış3,Yanlış4
```

Soru ve cevaplarda `|` ve `:`, cevaplarda `,` kullanmayın.
Sorular karışık sırayla, ama her biri eşit sıklıkta gelir: bütün sorular bir kez çıkmadan hiçbir soru tekrar gelmez.

## Skor kaydı

Her oyunun özeti `kayitlar/` klasörüne CSV olarak yazılır: gösterilen soru sayısı, doğru ve yanlış yakalama,
oyuncu sayısı ve süre. Oyuncu adı tutulmaz. Dosya Excel'de doğrudan açılabilir.

## Testler

```
python test_oyun.py
```

## Sürüm notları

**2.0** – Soruların eşit sıklıkta gösterilmesi, skor kaydı (CSV), N ve ESC tuşları, testler.
Oyun yalnızca klavye ve fare ile oynanır; ek kütüphane olarak sadece `pygame` gerekir.

**1.0** – İlk sürüm.

## Lisans

MIT Lisansı – bkz. [LICENSE](LICENSE).
