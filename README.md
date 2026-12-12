# README – Final Project Data Mining

## IDENTITAS KELOMPOK

**Kelompok: 5**

| No. | Nama | NPM |
|---|---|---|
| 1. | Sisilia Roudhotun N. | 24082010009 |
| 2. | Vera Putri Priandini | 24082010010 |
| 3. | Ainur Rohmah | 24082010030 |
| 4. | Balqis Safira | 24082010037 |

## 1. Deskripsi
Folder ini berisi file program untuk analisis pola pembelian produk menggunakan algoritma Apriori pada dataset Online Retail, serta implementasi dashboard interaktif menggunakan Streamlit.

## 2. Daftar File

1. `analisis_apriori.ipynb`  
   Berisi proses analisis data secara lengkap, mulai dari Data Understanding, Data Preparation, penerapan algoritma Apriori, pembentukan Association Rules, hingga Evaluation.

2. `app.py`  
   Berisi kode program untuk membangun dan menjalankan aplikasi dashboard menggunakan Streamlit.

3. `rules.csv`  
   Berisi hasil aturan asosiasi yang digunakan oleh aplikasi Streamlit.

4. `frequent_itemsets.csv`  
   Berisi hasil frequent itemsets yang digunakan sebagai data pendukung aplikasi.

5. `data_visualisasi.csv`  
   Berisi data pendukung visualisasi pada dashboard, apabila digunakan.

6. `requirements.txt`  
   Berisi daftar library Python yang dibutuhkan untuk menjalankan program.

## 3. Cara Menjalankan Program

1. Pastikan Python dan library yang dibutuhkan telah terpasang.
2. Jalankan notebook `analisis_apriori.ipynb` untuk melihat atau mengulang proses analisis.
3. Pastikan file CSV hasil pengolahan tersedia di dalam folder aplikasi.
4. Jalankan aplikasi Streamlit menggunakan perintah:

`streamlit run app.py`

## 4. Catatan
File notebook digunakan untuk proses analisis dan pemodelan, sedangkan file `app.py` digunakan untuk menjalankan dashboard Streamlit. File CSV berfungsi sebagai data pendukung yang dibaca oleh aplikasi.
