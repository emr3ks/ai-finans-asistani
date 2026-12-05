import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from database.db_manager import (
    islem_ekle, islem_listele, islem_sil,
    kart_borc_ekle, kart_borc_listele, kart_borc_sil,
)
from parsers.file_parser import dosya_metni_oku


st.set_page_config(page_title="AI Finans & Borç Asistanı", layout="wide", page_icon="💳")

st.markdown("""
<style>
[data-testid="stMetric"] { background: #f7f9fc; border-radius: 12px; padding: 16px; }
.block-container { max-width: 1200px; }
</style>
""", unsafe_allow_html=True)

st.title("💳 Kişisel AI Finans ve Borç Yönetimi Asistanı")

sekme1, sekme2, sekme3 = st.tabs([
    "📄 Belge & Ekran Görüntüsü Yükle",
    "📊 Konsolide Finans Paneli",
    "🗺️ AI Yol Haritası & Strateji",
])


with sekme1:
    st.subheader("Belge yükle ve verileri düzenle")
    dosyalar = st.file_uploader(
        "Banka ekstresi, ekran görüntüsü, Excel veya CSV seçin",
        type=["png", "jpg", "jpeg", "pdf", "xlsx", "csv"],
        accept_multiple_files=True,
    )

    if st.button("🤖 Dosyaları AI ile Analiz Et", disabled=not dosyalar):
        tum_metin = []
        progress = st.progress(0, text="Dosyalar okunuyor...")
        for i, dosya in enumerate(dosyalar):
            try:
                tum_metin.append(f"DOSYA: {dosya.name}\n" + dosya_metni_oku(dosya))
            except Exception as exc:
                st.warning(f"{dosya.name} okunamadı: {exc}")
            progress.progress((i + 1) / len(dosyalar))

        ham_metin = "\n\n".join(tum_metin)
        if ham_metin:
            try:
                from ai_engine.deepseek_analyzer import metni_yapilandir
                sonuc = metni_yapilandir(ham_metin)
                st.session_state["analiz_sonucu"] = sonuc
                st.success("Analiz tamamlandı. Aşağıdaki verileri kontrol edip düzenleyebilirsiniz.")
            except Exception as exc:
                st.error(f"AI analiz hatası: {exc}")

    if "analiz_sonucu" in st.session_state:
        sonuc = st.session_state["analiz_sonucu"]
        kart = sonuc.get("kart_ozeti", {})
        st.markdown("### Kart özeti")

        c1, c2, c3 = st.columns(3)
        with c1:
            kart["banka_adi"] = st.text_input("Banka adı", kart.get("banka_adi", ""), key="banka")
            kart["kart_adi"] = st.text_input("Kart adı", kart.get("kart_adi", ""), key="kart")
        with c2:
            kart["donem_borcu"] = st.number_input("Dönem borcu", value=float(kart.get("donem_borcu") or 0))
            kart["kalan_borc"] = st.number_input("Kalan borç", value=float(kart.get("kalan_borc") or 0))
            kart["gecmis_borc"] = st.number_input("Gecmiş borç", value=float(kart.get("gecmis_borc") or 0))
        with c3:
            kart["asgari_odeme"] = st.number_input("Asgari ödeme", value=float(kart.get("asgari_odeme") or 0))
            kart["son_odeme_tarihi"] = st.text_input("Son ödeme tarihi", kart.get("son_odeme_tarihi", ""))

        islemler = pd.DataFrame(sonuc.get("islemler", []))
        kolonlar = ["banka_adi", "tarih", "aciklama", "tutar", "kategori", "taksit_durumu"]
        if not islemler.empty:
            islemler = islemler.reindex(columns=kolonlar)
        else:
            islemler = pd.DataFrame(columns=kolonlar)

        st.markdown("### İşlem listesi")
        duzenlenen_islemler = st.data_editor(islemler, num_rows="dynamic", use_container_width=True, key="islem_editor")

        if st.button("💾 Veritabanına Kaydet", type="primary"):
            kart_borc_ekle(kart)
            for _, satir in duzenlenen_islemler.iterrows():
                kayit = satir.to_dict()
                if str(kayit.get("aciklama", "")).strip():
                    islem_ekle(kayit)
            st.success("Kart özeti ve işlemler veritabanına kaydedildi.")


with sekme2:
    st.subheader("Finansal konsolidasyon")
    borclar = pd.DataFrame(kart_borc_listele())
    islemler = pd.DataFrame(islem_listele())

    if not borclar.empty:
        toplam_kalan = pd.to_numeric(borclar["kalan_borc"], errors="coerce").fillna(0).sum()
        toplam_donem = pd.to_numeric(borclar["donem_borcu"], errors="coerce").fillna(0).sum()
        toplam_asgari = pd.to_numeric(borclar["asgari_odeme"], errors="coerce").fillna(0).sum()
        toplam_gecmis = pd.to_numeric(borclar["gecmis_borc"], errors="coerce").fillna(0).sum()
    else:
        toplam_kalan = toplam_donem = toplam_asgari = toplam_gecmis = 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Toplam kalan borç", f"{toplam_kalan:,.2f} TL")
    m2.metric("Toplam dönem borcu", f"{toplam_donem:,.2f} TL")
    m3.metric("Asgari ödeme", f"{toplam_asgari:,.2f} TL")
    m4.metric("Gecikmiş borç", f"{toplam_gecmis:,.2f} TL")

    sol, sag = st.columns([2, 1])
    with sol:
        st.markdown("#### Banka bazlı borçlar")
        if not borclar.empty:
            gorunum = borclar[["id", "banka_adi", "kart_adi", "donem_borcu", "kalan_borc",
                               "gecmis_borc", "asgari_odeme", "son_odeme_tarihi"]]
            st.dataframe(gorunum, use_container_width=True)
            secilen_id = st.selectbox("Silinecek kayıt", gorunum["id"], format_func=lambda x:
                                      f"{gorunum.loc[gorunum['id']==x, 'banka_adi'].iloc[0]} - {x}")
            if st.button("🗑️ Seçili Borcu Sil"):
                kart_borc_sil(int(secilen_id))
                st.rerun()
        else:
            st.info("Henüz kart borcu kaydı bulunmuyor.")

    with sag:
        st.markdown("#### Borç dağılımı")
        if not borclar.empty:
            fig = px.pie(borclar, values="kalan_borc", names="banka_adi", hole=.45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("Pasta grafik için veri yok.")

    st.markdown("#### Kategori bazlı harcamalar")
    if not islemler.empty:
        islemler["tutar"] = pd.to_numeric(islemler["tutar"], errors="coerce").fillna(0)
        kategori = islemler.groupby("kategori", as_index=False)["tutar"].sum()
        st.plotly_chart(px.bar(kategori, x="kategori", y="tutar", text_auto=".2f", title="Kategorilere Göre Harcama"), use_container_width=True)
    else:
        st.info("Henüz işlem kaydı bulunmuyor.")


with sekme3:
    st.subheader("30 gün için kişiselleştirilmiş yol haritası")
    c1, c2 = st.columns(2)
    with c1:
        aylik_gelir = st.number_input("Aylık net gelir (TL)", min_value=0.0, step=500.0)
    with c2:
        mevcut_nakit = st.number_input("Eldeki hazır nakit (TL)", min_value=0.0, step=500.0)

    kullanici_notu = st.text_area("Hedef ve özel notlarınız", placeholder="Örn. Araba taksitimi sürdürmek istiyorum, asgari gereksiz harcama yapmayacağım...")

    if st.button("🧭 AI Yol Haritası Oluştur", type="primary"):
        borclar = pd.DataFrame(kart_borc_listele())
        islemler = pd.DataFrame(islem_listele())
        borclar_json = borclar.to_json(orient="records", force_ascii=False) if not borclar.empty else "[]"
        islemler_json = islemler.to_json(orient="records", force_ascii=False) if not islemler.empty else "[]"
        try:
            from ai_engine.deepseek_analyzer import yol_haritasi_olustur
            yol_haritasi = yol_haritasi_olustur(
                borclar_json, islemler_json, aylik_gelir, mevcut_nakit, kullanici_notu
            )
            st.markdown("### Kişisel öneri")
            st.markdown(yol_haritasi)
        except Exception as exc:
            st.error(f"Yol haritası oluşturulamadı: {exc}")
