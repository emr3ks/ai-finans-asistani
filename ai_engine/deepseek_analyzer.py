import json
import os
from typing import Any, Dict

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


def istemci_olustur() -> OpenAI:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY bulunamadı. .env dosyasını veya ortam değişkenini ayarlayın.")
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")


def _json_icerigi(metin: str) -> Dict[str, Any]:
    metin = metin.strip()
    if metin.startswith("```"):
        satirlar = metin.splitlines()
        satirlar = satirlar[1:] if satirlar and satirlar[0].startswith("```") else satirlar
        satirlar = satirlar[:-1] if satirlar and satirlar[-1].strip() == "```" else satirlar
        metin = "\n".join(satirlar).strip()
    return json.loads(metin)


def metni_yapilandir(ham_metin: str) -> Dict[str, Any]:
    sistem = """Banka ekstreleri ve ekran görüntülerinden Türkçe finans verisi çıkar.
Yalnızca JSON döndür. Şema:
{
  "kart_ozeti": {
    "banka_adi": "",
    "kart_adi": "",
    "donem_borcu": 0,
    "kalan_borc": 0,
    "gecmis_borc": 0,
    "asgari_odeme": 0,
    "son_odeme_tarihi": "YYYY-AA-GG"
  },
  "islemler": [
    {"banka_adi":"", "tarih":"YYYY-AA-GG", "aciklama":"", "tutar":0,
     "kategori":"Genel", "taksit_durumu":""}
  ]
}
Sayısal alanlarda para sembolü ve TL kullanma. Tarih yoksa boş bırak. Harcamaları pozitif tutarla ver."""

    cevap = istemci_olustur().chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "system", "content": sistem},
                  {"role": "user", "content": ham_metin[:30000]}],
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    return _json_icerigi(cevap.choices[0].message.content)


def yol_haritasi_olustur(borclar_ozeti: str, islemler_ozeti: str,
                        aylik_gelir: float, mevcut_nakit: float,
                        kullanici_notu: str) -> str:
    istem = f"""Aşağıdaki kişisel finans verilerini analiz et ve Türkçe, uygulanabilir bir borç azaltma yol haritası yaz.

Borç özeti: {borclar_ozeti}
İşlem özeti: {islemler_ozeti}
Aylık net gelir: {aylik_gelir}
Mevcut nakit: {mevcut_nakit}
Kullanıcı hedefleri/notları: {kullanici_notu}

Şunları mutlaka içersin:
1. Gecikme faizinden kaçınma planı ve acil ödeme öncelikleri
2. Çığ (yüksek faizden başlayarak) ve Kartopu (küçük bakiyeden başlayarak) stratejileri
3. 30 günlük aksiyon planı
4. Gerçekçi bütçe dağılımı ve risk uyarıları
"""
    cevap = istemci_olustur().chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "system", "content": "Sen kişisel finans ve borç yönetimi uzmanısın. Kesin yatırım tavsiyesi verme; tahmini fakat pratik öneriler sun."},
                  {"role": "user", "content": istem}],
        temperature=0.4,
    )
    return cevap.choices[0].message.content
