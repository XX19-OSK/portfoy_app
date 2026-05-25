import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Trading Panel", layout="wide")

st.title("📊 Trading Panel - v9 (Full Engine)")

# ---------------- DATA ----------------
if "data" not in st.session_state:
    st.session_state.data = []

# ---------------- INPUT ----------------
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("➕ İşlem Ekle")

    tarih = st.date_input("Tarih", value=datetime.today())

    hisse = st.text_input("Hisse")

    islem = st.selectbox(
        "İşlem",
        ["AL", "SAT", "PARA GİRİŞ", "PARA ÇIKIŞ", "TEMETTÜ", "DİĞER(+)","DİĞER(-)"]
    )

    pozisyon = st.selectbox(
        "Pozisyon",
        ["AKTİF", "PASİF", "PARA GİRİŞİ", "PARA ÇIKIŞI", "DİĞER"]
    )

    adet = st.number_input("Adet (Lot)", min_value=0.0)
    fiyat = st.number_input("Birim Fiyat", min_value=0.0)
    komisyon = st.number_input("Komisyon", min_value=0.0)

    if st.button("Kaydet"):

        st.session_state.data.append({
            "Hisse": hisse,
            "İşlem": islem,
            "Pozisyon": pozisyon,
            "Adet": adet,
            "Fiyat": fiyat,
            "Komisyon": komisyon,

            "Tarih": str(tarih),
            "Alış Tarihi": str(tarih) if islem == "AL" else None,
            "Satış Tarihi": str(tarih) if islem == "SAT" else None
        })

        st.success("İşlem eklendi!")

# ---------------- DATAFRAME ----------------
df = pd.DataFrame(st.session_state.data)

# ---------------- ENGINE ----------------
def portfolio_engine(df):
    results = []

    df_active = df[df["Pozisyon"] == "AKTİF"]

    for hisse in df_active["Hisse"].unique():
        h = df_active[df_active["Hisse"] == hisse]

        alis = h[h["İşlem"] == "AL"]
        satis = h[h["İşlem"] == "SAT"]

        # 📊 ALIŞ
        toplam_alis_adet = alis["Adet"].sum()
        toplam_alis_tutar = (alis["Adet"] * alis["Fiyat"]).sum()

        # 📊 SATIŞ
        toplam_satis_adet = satis["Adet"].sum()
        toplam_satis_tutar = (satis["Adet"] * satis["Fiyat"]).sum()

        # 📊 KALAN LOT
        kalan = toplam_alis_adet - toplam_satis_adet

        # 📊 ORTALAMA MALİYET
        ort_maliyet = (toplam_alis_tutar / toplam_alis_adet) if toplam_alis_adet > 0 else 0

        # 📊 PnL
        maliyet_cikis = toplam_satis_adet * ort_maliyet
        pnl = toplam_satis_tutar - maliyet_cikis

        # 📅 HOLDING GÜN
        if not alis.empty:
            ilk_alis = pd.to_datetime(alis["Alış Tarihi"]).min()
            bugun = pd.to_datetime(datetime.today().date())
            holding_gun = (bugun - ilk_alis).days
        else:
            holding_gun = 0

        results.append({
            "Hisse": hisse,
            "Kalan Lot": kalan,
            "Ort. Maliyet": round(ort_maliyet, 2),
            "Toplam Alış": round(toplam_alis_tutar, 2),
            "Toplam Satış": round(toplam_satis_tutar, 2),
            "PnL": round(pnl, 2),
            "Holding Gün": holding_gun
        })

    return pd.DataFrame(results)

# ---------------- DASHBOARD ----------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Portföy (Gerçek Motor)")

    if df.empty:
        st.info("Henüz veri yok")
    else:
        st.dataframe(portfolio_engine(df), use_container_width=True)

with col2:
    st.subheader("💰 Özet")

    if not df.empty:
        st.metric("Toplam İşlem", len(df))

        alis = df[df["İşlem"] == "AL"]
        satis = df[df["İşlem"] == "SAT"]

        toplam_alis = (alis["Adet"] * alis["Fiyat"]).sum()
        toplam_satis = (satis["Adet"] * satis["Fiyat"]).sum()

        st.metric("Toplam Alış", f"{toplam_alis:.2f}")
        st.metric("Toplam Satış", f"{toplam_satis:.2f}")

# ---------------- TABLE ----------------
st.subheader("🧾 İşlem Defteri")
st.dataframe(df, use_container_width=True)