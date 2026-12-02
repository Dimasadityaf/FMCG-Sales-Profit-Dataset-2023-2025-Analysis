# Workflow Portofolio Data Analyst

Alur kerja proyek analisis data dari identifikasi masalah bisnis hingga
dokumentasi hasil di GitHub.

## Diagram alur

``` mermaid
flowchart TD
    A["Tujuan bisnis<br/>Problem"] --> B["Pahami data<br/>Kolom dan tipe"]
    B --> C["Cleaning<br/>Catat di log"]
    C --> D["Transformasi<br/>Kolom bantu"]
    D --> E["Analisis<br/>Pivot table"]
    E --> F["Visualisasi<br/>Chart dan dashboard"]
    F --> G["Insight<br/>Temuan dan bukti"]
    G --> H["Rekomendasi<br/>Langkah untuk bisnis"]
    H --> I["README GitHub<br/>Problem, proses, insight, dan rekomendasi"]

    style A fill:#eef2f7,stroke:#64748b,color:#172554
    style B fill:#eaf2ff,stroke:#3b82f6,color:#172554
    style C fill:#e5f7f1,stroke:#10b981,color:#064e3b
    style D fill:#e5f7f8,stroke:#06b6d4,color:#164e63
    style E fill:#edf8e8,stroke:#65a30d,color:#365314
    style F fill:#f1edff,stroke:#8b5cf6,color:#4c1d95
    style G fill:#f1edff,stroke:#6366f1,color:#312e81
    style H fill:#fff0e5,stroke:#f97316,color:#7c2d12
    style I fill:#eef2ff,stroke:#1e3a8a,color:#172554
```

## Tahapan workflow

1.  **Tujuan bisnis** --- tentukan masalah (*problem*) yang ingin
    dijawab.
2.  **Pahami data** --- kenali kolom, tipe data, dan isi dataset.
3.  **Cleaning** --- bersihkan data dan catat setiap perubahan dalam
    log.
4.  **Transformasi** --- buat kolom bantu atau sesuaikan format data
    bila diperlukan.
5.  **Analisis** --- lakukan analisis menggunakan Pivot Table.
6.  **Visualisasi** --- sajikan hasil analisis melalui chart atau
    dashboard.
7.  **Insight** --- tuliskan temuan penting beserta bukti pendukung.
8.  **Rekomendasi** --- susun langkah yang dapat dilakukan bisnis
    berdasarkan temuan.
9.  **README GitHub** --- dokumentasikan problem, proses, insight, dan
    rekomendasi di bagian akhir proyek.

## Catatan

Urutan ini dapat digunakan sebagai panduan umum proyek portofolio Data
Analyst. Sesuaikan teknik analisis dan visualisasi dengan masalah bisnis
serta karakteristik dataset.
