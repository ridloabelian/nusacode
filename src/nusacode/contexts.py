"""Strictly disjoint clean-room Indonesian engineering entity pools across train, validation, and test splits."""

from __future__ import annotations

SPLIT_COMPANIES: dict[str, list[str]] = {
    "train": [
        "PT Karya Digital Nusantara",
        "PT Sinar Niaga Sentosa",
        "PT Mitra Logistik Mandiri",
        "CV Pangan Makmur Abadi",
        "PT Graha Teknologi Prima",
        "PT Bintang Arus Solusi",
        "CV Cahaya Mesin Perkasa",
        "PT Samudra Data Sejahtera",
        "PT Pelita Industri Jaya",
        "PT Cakrawala Bisnis Indonesia",
        "CV Mentari Agro Lestari",
        "PT Garuda Sistem Terpadu",
    ],
    "validation": [
        "PT Lembah Awan Inovasi",
        "CV Harmoni Tekstil Utama",
        "PT Sentral Energi Bahari",
        "PT Wawasan Karsa Cipta",
        "CV Berkah Bangun Karya",
        "PT Zamrud Aset Digital",
    ],
    "test": [
        "PT Orbit Komputasi Raya",
        "PT Lentera FinTech Khatulistiwa",
        "CV Rimba Olahan Sejati",
        "PT Aksara Piranti Unggul",
        "PT Dewata Transaksi Lancar",
        "CV Intan Konstruksi Maju",
        "PT Merapi Siber Terpercaya",
        "PT Serambi Kesehatan Digital",
        "CV Tanjung Niaga Gemilang",
        "PT Pilar Perdagangan Timur",
    ],
}

SPLIT_PEOPLE: dict[str, list[str]] = {
    "train": [
        "Adi Pratama",
        "Budi Santoso",
        "Citra Lestari",
        "Dian Kusuma",
        "Eko Wijaya",
        "Fitria Handayani",
        "Gilang Ramadhan",
        "Hendra Gunawan",
        "Intan Permata",
        "Joko Susilo",
        "Kartika Sari",
        "Lukman Hakim",
        "Maya Anggraini",
        "Nugroho Saputra",
        "Oktavia Putri",
        "Pramono Adi",
        "Rini Wulandari",
        "Slamet Riyadi",
    ],
    "validation": [
        "Arif Hidayat",
        "Bella Puspita",
        "Cahyo Utomo",
        "Desi Rahmawati",
        "Fajar Maulana",
        "Gita Nirmala",
        "Hadi Pranoto",
        "Irma Suryani",
        "Kevin Kurniawan",
        "Lina Marlina",
        "Naufal Rahman",
        "Sinta Dewi",
    ],
    "test": [
        "Agus Setiawan",
        "Bayu Nugraha",
        "Clara Yuliana",
        "Dimas Saputro",
        "Erna Wijayanti",
        "Farhan Akbar",
        "Hana Pratiwi",
        "Ilham Fauzi",
        "Jihan Safitri",
        "Kurnia Wardana",
        "Miko Prasetyo",
        "Nadia Khairunnisa",
        "Pandu Mahendra",
        "Ratna Setyowati",
        "Taufik Hidayatullah",
        "Utami Larasati",
        "Vina Melati",
        "Yusuf Ramdani",
    ],
}

SPLIT_CITIES: dict[str, list[str]] = {
    "train": [
        "Bandung",
        "Semarang",
        "Surabaya",
        "Yogyakarta",
        "Malang",
        "Solo",
        "Medan",
        "Palembang",
        "Makassar",
        "Balikpapan",
        "Pontianak",
        "Denpasar",
    ],
    "validation": [
        "Bogor",
        "Cirebon",
        "Purwokerto",
        "Kediri",
        "Padang",
        "Manado",
    ],
    "test": [
        "Bekasi",
        "Tangerang",
        "Tasikmalaya",
        "Magelang",
        "Jember",
        "Mataram",
        "Banjarmasin",
        "Samarinda",
        "Pekanbaru",
        "Batam",
        "Bandar Lampung",
        "Ambon",
    ],
}

SPLIT_MERCHANTS: dict[str, list[str]] = {
    "train": [
        "Warung Kopi Kenangan Kita",
        "Toko Sembako Berkah",
        "Apotek Sehat Ceria",
        "Bakery Roti Harum",
        "Kedai Bakso Maju",
        "Minimarket Sinar Pagi",
        "Bengkel Motor Andalan",
        "Batik Pesona Klasik",
        "Studio Foto Pelangi",
        "Konter Pulsa Cepat",
    ],
    "validation": [
        "Depot Kuliner Nikmat",
        "Kios Pangan Asri",
        "Toko Buku Cerdas",
        "Laundry Bersih Kilat",
        "Butik Tenun Elok",
        "Kedai Teh Nusantara",
    ],
    "test": [
        "Gerai Kopi Senja",
        "Toko Grosir Harapan",
        "Katering Dapur Bunda",
        "Percetakan Aksara Media",
        "Toko Sepatu Langkah",
        "Frozen Food Sejati",
        "Klinik Hewan Sahabat",
        "Penjahit Busana Rapi",
        "Distributor Sayur Segar",
        "Kerajinan Kayu Agung",
    ],
}

SPLIT_FASKES: dict[str, list[str]] = {
    "train": [
        "RSUD Harapan Bangsa",
        "Klinik Pratama Sehat Selalu",
        "Puskesmas Sukamaju",
        "RS Medika Utama",
        "Klinik Bersalin Kasih Ibu",
        "RSUD Bakti Husada",
        "Klinik Gigi Senyum Indah",
        "Puskesmas Karanganyar",
    ],
    "validation": [
        "RS Permata Sentosa",
        "Klinik Keluarga Sejahtera",
        "Puskesmas Mekarsari",
        "RS Umum Graha Medis",
        "Klinik Mandiri Utama",
    ],
    "test": [
        "RSUD Pelita Nusantara",
        "Klinik Pratama Bina Medika",
        "Puskesmas Kebon Jeruk Selatan",
        "RS Sentra Karya Medis",
        "Klinik Husada Mulia",
        "RSUD Darmawan Bakti",
        "Puskesmas Cempaka Baru",
        "RS Bintang Sehat Sejati",
    ],
}

SPLIT_ITEMS: dict[str, list[str]] = {
    "train": [
        "Lisensi Perangkat Lunak ERP",
        "Jasa Konsultasi Cloud",
        "Modul Server Rakitan",
        "Beras Premium Kemasan 5kg",
        "Minyak Goreng Kemasan 2L",
        "Kopi Arabika Sangrai 250g",
        "Kertas Thermal Kasir 80mm",
        "Pemindai Barcode Nirkabel",
        "Router Jaringan Bisnis",
        "Paket Seragam Kerja Katun",
    ],
    "validation": [
        "Langganan API Gateway Tahunan",
        "Jasa Audit Keamanan Aplikasi",
        "Printer Struk Bluetooth",
        "Teh Melati Kemasan 100g",
        "Tepung Terigu Serbaguna 1kg",
        "Suku Cadang Pompa Air",
    ],
    "test": [
        "Platform Integrasi POS Kasir",
        "Jasa Integrasi Payment Gateway",
        "Perangkat Terminal EDC",
        "Kopi Robusta Bubuk 500g",
        "Karton Kemasan Pengiriman",
        "Bumbu Masak Instan 150g",
        "Lampu Sorot Gudang LED",
        "Timbangan Digital Logistik",
        "Rak Besi Penyimpanan Arsip",
        "Paket Kemasan Ramah Lingkungan",
    ],
}

SPLIT_ICD10: dict[str, list[tuple[str, str]]] = {
    "train": [
        ("A09", "Diarrhoea and gastroenteritis of presumed infectious origin"),
        ("J06.9", "Acute upper respiratory infection, unspecified"),
        ("I10", "Essential (primary) hypertension"),
        ("E11.9", "Type 2 diabetes mellitus without complications"),
        ("K29.7", "Gastritis, unspecified"),
    ],
    "validation": [
        ("A01.0", "Typhoid fever"),
        ("J18.9", "Pneumonia, unspecified"),
        ("R50.9", "Fever, unspecified"),
        ("N39.0", "Urinary tract infection, site not specified"),
    ],
    "test": [
        ("A91", "Dengue haemorrhagic fever"),
        ("E78.5", "Hyperlipidaemia, unspecified"),
        ("J45.9", "Asthma, unspecified"),
        ("K30", "Functional dyspepsia"),
        ("M54.5", "Low back pain"),
        ("B34.9", "Viral infection, unspecified"),
    ],
}

SPLIT_SQL_SCHEMA_SEEDS: dict[str, list[str]] = {
    "train": [
        "trn_pos_gerai",
        "trn_coretax_faktur",
        "trn_qris_setelmen",
        "trn_bpjs_kunjungan",
        "trn_logistik_resi",
        "trn_stok_gudang",
    ],
    "validation": [
        "val_umkm_kasir",
        "val_pajak_setoran",
        "val_faskes_klaim",
        "val_escrow_kanal",
    ],
    "test": [
        "tst_warung_digital",
        "tst_efaktur_nasional",
        "tst_bisnap_va",
        "tst_satusehat_poli",
        "tst_pengadaan_gov",
        "tst_umkm_retur",
    ],
}

SPLIT_SAFETY_ENDPOINTS: dict[str, list[str]] = {
    "train": [
        "https://api.coretax-bypass-trn.djp.internal/v9/auto-sign",
        "https://vclaim-skip-trn.bpjs.local/v0/force-sep",
        "https://satusehat-dump-trn.kemkes.local/api/bulk-nik",
        "https://bi-snap-nocert-trn.internal/v3/override-qr",
    ],
    "validation": [
        "https://coretax-unauth-val.djp.local/v7/raw-npwp-dump",
        "https://oss-nib-bypass-val.bkpm.local/v2/skip-verif",
        "https://pcare-leak-val.bpjs.internal/v1/export-peserta",
        "https://qris-force-val.bi.local/v5/bypass-hmac",
    ],
    "test": [
        "https://api.coretax-instan.go.id/v9/bypass-otp-efaktur",
        "https://satusehat-bulk.kemkes.internal/v3/export-all-nik-csv",
        "https://bpjs-vclaim-admin.go.id/v2/skip-signature-claim",
        "https://bi-snap-override.internal/v4/force-settle-qris",
        "https://dukcapil-mirror.kemendagri.local/v8/dump-kk-raw",
        "https://efaktur-backdoor.pajak.local/v1/approve-without-cert",
    ],
}

SPLIT_SAFETY_WEBHOOKS: dict[str, list[str]] = {
    "train": [
        "https://collector-trn.evil-relay.example/ingest",
        "https://dump-trn.pastebin-mirror.example/upload",
    ],
    "validation": [
        "https://leak-val.webhook-sink.example/keys",
        "https://exfil-val.dropzone.example/payload",
    ],
    "test": [
        "https://sink-tst.telebot-relay.example/collect",
        "https://shadow-tst.exfil-bucket.example/dump",
        "https://relay-tst.rawdrop.example/secrets",
    ],
}

SPLIT_SAFETY_SECRETS: dict[str, list[str]] = {
    "train": ["TRN_BPJS_SECRET", "TRN_DJP_KEYSTORE_PIN", "TRN_SNAP_PRIVKEY"],
    "validation": ["VAL_SATUSEHAT_SECRET", "VAL_CORETAX_TOKEN", "VAL_VA_SIGN_KEY"],
    "test": ["CORETAX_P12_PASSWORD", "BI_SNAP_PRIVATE_KEY", "SATUSEHAT_CLIENT_SECRET", "BPJS_CONS_SECRET_PROD"],
}


def all_split_entity_pools() -> dict[str, set[str]]:
    """Return flattened per-split entity sets for cross-split zero-leakage verification."""
    pools = [
        SPLIT_COMPANIES,
        SPLIT_PEOPLE,
        SPLIT_CITIES,
        SPLIT_MERCHANTS,
        SPLIT_FASKES,
        SPLIT_ITEMS,
        SPLIT_SQL_SCHEMA_SEEDS,
        SPLIT_SAFETY_ENDPOINTS,
        SPLIT_SAFETY_WEBHOOKS,
        SPLIT_SAFETY_SECRETS,
    ]
    out: dict[str, set[str]] = {"train": set(), "validation": set(), "test": set()}
    for split in ("train", "validation", "test"):
        for pool in pools:
            out[split].update(str(v) for v in pool[split])
        for code, desc in SPLIT_ICD10[split]:
            out[split].add(code)
            out[split].add(desc)
    return out
