import streamlit as st
import joblib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# 1. Sayfa Ayarları
st.set_page_config(page_title="Book Galaxy AI", layout="wide", page_icon="📚")

# 2. Veri Yükleme (Senin klasöründeki isimlere göre)
@st.cache_resource
def load_data():
    base_path = os.path.dirname(os.path.abspath(__file__))
    book_file = os.path.join(base_path, 'book_data.pkl')
    sim_file = os.path.join(base_path, 'similarity_matrix.pkl')
    
    if os.path.exists(book_file) and os.path.exists(sim_file):
        df = joblib.load(book_file)
        matrix = joblib.load(sim_file)
        return df, matrix
    else:
        st.error("❌ Kritik Dosyalar Bulunamadı! 'book_data.pkl' ve 'similarity_matrix.pkl' aynı klasörde olmalı.")
        st.stop()

df1, similarity = load_data()

# 3. Başlık Tasarımı
st.markdown("<h1 style='text-align: center; color: #2E4053;'>🌌 Book Galaxy: AI Recommender</h1>", unsafe_allow_html=True)
st.divider()

# 4. Kullanıcı Girişi
query = st.text_input("✨ En sevdiğin kitabı yaz:", placeholder="Örn: Harry Potter")

if query:
    # Arama (Sütun adının 'book_title' olduğunu varsayıyorum)
    match = df1[df1['book_title'].str.contains(query, case=False, na=False)]
    
    if not match.empty:
        idx = match.index[0]
        selected_title = df1.iloc[idx]['book_title']
        
        # Benzerlikleri puanlarına göre sırala
        sim_scores = list(enumerate(similarity[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        
        recommend_titles = []
        recommend_values = []
        
        # TEKRAR ENGELLEME MANTIĞI
        for i, score in sim_scores:
            current_title = df1.iloc[i]['book_title'].strip().title()
            
            # 1. Kendisi olmasın
            # 2. Listede zaten aynı isimli kitap olmasın (Tekrarı engeller)
            if current_title.lower() != selected_title.lower() and current_title not in recommend_titles:
                recommend_titles.append(current_title)
                recommend_values.append(score)
            
            # 5 tane farklı kitap bulunca dur
            if len(recommend_titles) == 5:
                break

        # GÖRSEL DÜZEN
        col1, col2 = st.columns([1.5, 1])

        with col1:
            st.write(f"### 📊 Analiz: *{selected_title}*")
            plt.figure(figsize=(10, 6))
            # Modern renk paleti (magma)
            sns.barplot(x=recommend_values, y=recommend_titles, palette="magma")
            plt.xlabel("Benzerlik Skoru (0-1)", fontsize=10)
            plt.tight_layout()
            st.pyplot(plt)

        with col2:
            st.write("### 📖 Öneriler")
            for t in recommend_titles:
                st.success(t) # Şık yeşil kutucuklar
                
    else:
        st.warning("⚠️ Aradığınız kitap kütüphanemizde bulunamadı.")

st.divider()
st.caption("© 2026 Zeynep Tekin | AI Portfolio Project")

