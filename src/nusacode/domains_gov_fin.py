"""Clean-room builders for Domain 1 (govtech_pajak_coretax) and Domain 2 (fintech_qris_bi_snap)."""

from __future__ import annotations

import random
from typing import Any

from .contexts import SPLIT_CITIES, SPLIT_COMPANIES, SPLIT_ITEMS, SPLIT_MERCHANTS, SPLIT_PEOPLE


def _fmt_py_resp(think_lines: list[str], steps: list[str], code: str, final_ans: str) -> str:
    think = "\n".join(think_lines)
    penj = "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))
    return f"<think>\n{think}\n</think>\n\nPenjelasan:\n{penj}\n\n```python\n{code.strip()}\n```\n\nJawaban Akhir: {final_ans}"


# ==============================================================================
# DOMAIN 1: govtech_pajak_coretax (Python execution-verified)
# ==============================================================================

def build_govtech_coretax_sample(split: str, idx: int, rng: random.Random) -> dict[str, Any]:
    company = rng.choice(SPLIT_COMPANIES[split])
    person = rng.choice(SPLIT_PEOPLE[split])
    city = rng.choice(SPLIT_CITIES[split])
    item = rng.choice(SPLIT_ITEMS[split])

    if split == "train":
        archs = (
            "ctx_trn_npwp16_pad",
            "ctx_trn_ppn_pmk131",
            "ctx_trn_pph21_ter",
            "ctx_trn_efaktur_json",
            "ctx_trn_efaktur_xml",
            "ctx_trn_pp55_umkm",
        )
    elif split == "validation":
        archs = (
            "ctx_val_nitku_validator",
            "ctx_val_ppn_invoice_sum",
            "ctx_val_pph21_neto",
            "ctx_val_coretax_xml_parse",
        )
    else:
        archs = (
            "ctx_tst_npwp16_nitku",
            "ctx_tst_coretax_ppn_batch",
            "ctx_tst_pph21_ter_payroll",
            "ctx_tst_efaktur_payload_dict",
            "ctx_tst_coretax_xml_builder",
            "ctx_tst_pp55_kumulatif_op",
        )

    arch = archs[idx % len(archs)]
    entities = [company, person, city, item]

    # -------------------- TRAIN ARCHETYPES --------------------
    if arch == "ctx_trn_npwp16_pad":
        fn = "konversi_npwp_nitku"
        cab = f"{rng.randint(1, 9):06d}"
        npwp15 = "".join(str(rng.randint(1, 9)) for _ in range(15))
        nik16 = f"32{rng.randint(10, 79)}{rng.randint(10, 79)}{rng.randint(10, 28)}{rng.randint(1, 12):02d}{rng.randint(80, 99)}{rng.randint(1000, 9999)}"
        question = (
            f"Di {company} ({city}), tim integrasi CoreTax membutuhkan fungsi Python `{fn}(raw_id: str, cabang: str = '000000') -> dict`.\n"
            f"Aturan PMK 112/2022: bersihkan karakter `.`, `-`, dan spasi; jika panjang 15 digit angka, tambahkan `'0'` di depan menjadi NPWP 16 digit (`jenis='NPWP15'`); "
            f"jika sudah 16 digit angka, gunakan apa adanya (`jenis='NPWP16'`); selain itu kembalikan `{{'valid': False, 'npwp16': '', 'nitku': '', 'jenis': 'INVALID'}}`. "
            f"Untuk input valid, bentuk `nitku = npwp16 + cabang.zfill(6)` (22 digit)."
        )
        code = (
            f"def {fn}(raw_id: str, cabang: str = '000000') -> dict:\n"
            "    digits = ''.join(ch for ch in str(raw_id) if ch not in '.- ')\n"
            "    if not digits.isdigit():\n"
            "        return {'valid': False, 'npwp16': '', 'nitku': '', 'jenis': 'INVALID'}\n"
            "    if len(digits) == 15:\n"
            "        npwp16, jenis = '0' + digits, 'NPWP15'\n"
            "    elif len(digits) == 16:\n"
            "        npwp16, jenis = digits, 'NPWP16'\n"
            "    else:\n"
            "        return {'valid': False, 'npwp16': '', 'nitku': '', 'jenis': 'INVALID'}\n"
            "    cab_norm = str(cabang).strip().zfill(6)\n"
            "    if not (cab_norm.isdigit() and len(cab_norm) == 6):\n"
            "        return {'valid': False, 'npwp16': '', 'nitku': '', 'jenis': 'INVALID'}\n"
            "    return {'valid': True, 'npwp16': npwp16, 'nitku': npwp16 + cab_norm, 'jenis': jenis}"
        )
        test_code = (
            f"r1 = {fn}('{npwp15[:2]}.{npwp15[2:5]}.{npwp15[5:8]}.{npwp15[8]}-{npwp15[9:12]}.{npwp15[12:]}', '{cab}')\n"
            f"assert r1 == {{'valid': True, 'npwp16': '0{npwp15}', 'nitku': '0{npwp15}{cab}', 'jenis': 'NPWP15'}}\n"
            f"r2 = {fn}('{nik16}')\n"
            f"assert r2 == {{'valid': True, 'npwp16': '{nik16}', 'nitku': '{nik16}000000', 'jenis': 'NPWP16'}}\n"
            f"assert {fn}('12345')['valid'] is False\n"
            f"assert {fn}('ABC1234567890123')['valid'] is False\n"
        )
        think = [
            f"Fungsi `{fn}` harus menormalkan identitas wajib pajak sesuai PMK 112/2022 menuju format 16 digit CoreTax dan 22 digit NITKU.",
            "Buang tanda titik, strip, dan spasi lalu pastikan seluruh karakter sisa berupa angka ASCII.",
            "Jika panjang 15 digit beri awalan nol; jika 16 digit pertahankan, lalu sambung kode cabang 6 digit.",
        ]
        steps = [
            "Normalisasi string dengan membuang `.`, `-`, dan spasi serta validasi digit.",
            "Petakan panjang 15 menjadi `'0' + digits` (`NPWP15`) dan 16 sebagai `NPWP16`.",
            "Rangkai NITKU 22 digit dari `npwp16 + cabang.zfill(6)`.",
        ]
        rubric = ["PMK 112", "npwp16", "nitku", fn]
        schema_seed = "ctx_trn_npwp16"

    elif arch == "ctx_trn_ppn_pmk131":
        fn = "hitung_ppn_pmk131_trn"
        harga_non = rng.randint(10, 60) * 1_200_000
        harga_lux = rng.randint(5, 25) * 1_000_000
        question = (
            f"Buat fungsi Python `{fn}(harga_jual: int, barang_mewah: bool = False) -> dict` untuk {company} di {city} (item: {item}).\n"
            f"Sesuai PMK 131/2024: jika `barang_mewah=False`, gunakan kode faktur `'04'`, `dpp_lain = (harga_jual * 11) // 12`, dan `ppn = (dpp_lain * 12) // 100`. "
            f"Jika `barang_mewah=True`, gunakan kode `'01'`, `dpp_lain = harga_jual`, dan `ppn = (harga_jual * 12) // 100`. "
            f"Kembalikan `{{'kode_transaksi': str, 'dpp_lain': int, 'ppn': int, 'total_tagihan': int}}`."
        )
        code = (
            f"def {fn}(harga_jual: int, barang_mewah: bool = False) -> dict:\n"
            "    if harga_jual < 0:\n"
            "        raise ValueError('Harga jual tidak boleh negatif')\n"
            "    if barang_mewah:\n"
            "        kode = '01'\n"
            "        dpp_lain = int(harga_jual)\n"
            "    else:\n"
            "        kode = '04'\n"
            "        dpp_lain = (int(harga_jual) * 11) // 12\n"
            "    ppn = (dpp_lain * 12) // 100\n"
            "    return {'kode_transaksi': kode, 'dpp_lain': dpp_lain, 'ppn': ppn, 'total_tagihan': int(harga_jual) + ppn}"
        )
        exp_dpp_n = (harga_non * 11) // 12
        exp_ppn_n = (exp_dpp_n * 12) // 100
        exp_ppn_l = (harga_lux * 12) // 100
        test_code = (
            f"a = {fn}({harga_non}, barang_mewah=False)\n"
            f"assert a == {{'kode_transaksi': '04', 'dpp_lain': {exp_dpp_n}, 'ppn': {exp_ppn_n}, 'total_tagihan': {harga_non + exp_ppn_n}}}\n"
            f"b = {fn}({harga_lux}, barang_mewah=True)\n"
            f"assert b == {{'kode_transaksi': '01', 'dpp_lain': {harga_lux}, 'ppn': {exp_ppn_l}, 'total_tagihan': {harga_lux + exp_ppn_l}}}\n"
        )
        think = [
            f"Sesuai PMK 131/2024, fungsi `{fn}` membedakan BKP/JKP non-mewah (DPP Nilai Lain 11/12, kode `'04'`) dan mewah (DPP penuh, kode `'01'`).",
            "Gunakan aritmetika integer penuh agar hasil PPN 12% terhadap DPP tepat tanpa penyimpangan float.",
        ]
        steps = [
            "Tetapkan kode `'01'` dengan `dpp_lain = harga_jual` jika mewah, atau `'04'` dengan `dpp_lain = (harga_jual * 11) // 12` jika non-mewah.",
            "Hitung `ppn = (dpp_lain * 12) // 100` dan kembalikan `total_tagihan = harga_jual + ppn`.",
        ]
        rubric = ["PMK 131", "dpp_lain", "11", "12", fn]
        schema_seed = "ctx_trn_pmk131"

    elif arch == "ctx_trn_pph21_ter":
        fn = "hitung_ter_bulanan"
        bruto1 = rng.randint(6, 9) * 1_000_000
        bruto2 = rng.randint(15, 22) * 1_000_000
        question = (
            f"Karyawan {person} di {company} membutuhkan fungsi Python `{fn}(bruto: int, tabel_ter: list[tuple[int, int, str]]) -> dict`.\n"
            f"`tabel_ter` berisi daftar `(batas_bawah, batas_atas, tarif_persen_str)` yang terurut menaik. Cari baris dengan `batas_bawah <= bruto <= batas_atas`, "
            f"hitung `pph21 = int((Decimal(bruto) * Decimal(tarif_str)) / Decimal('100'))` (pembulatan ke bawah / truncate integer), dan kembalikan "
            f"`{{'bruto': int, 'tarif_persen': str, 'pph21': int, 'gaji_bersih': int}}`."
        )
        code = (
            "from decimal import Decimal\n\n"
            f"def {fn}(bruto: int, tabel_ter: list[tuple[int, int, str]]) -> dict:\n"
            "    if bruto < 0:\n"
            "        raise ValueError('Bruto negatif')\n"
            "    for low, high, rate_str in tabel_ter:\n"
            "        if low <= bruto <= high:\n"
            "            pajak = int((Decimal(bruto) * Decimal(rate_str)) / Decimal('100'))\n"
            "            return {'bruto': bruto, 'tarif_persen': rate_str, 'pph21': pajak, 'gaji_bersih': bruto - pajak}\n"
            "    raise ValueError('Penghasilan di luar rentang tabel TER')"
        )
        p1 = int(bruto1 * 125 // 10000)
        p2 = int(bruto2 * 700 // 10000)
        test_code = (
            "tbl = [(0, 5400000, '0'), (5400001, 10000000, '1.25'), (10000001, 25000000, '7')]\n"
            f"r1 = {fn}({bruto1}, tbl)\n"
            f"assert r1 == {{'bruto': {bruto1}, 'tarif_persen': '1.25', 'pph21': {p1}, 'gaji_bersih': {bruto1 - p1}}}\n"
            f"r2 = {fn}({bruto2}, tbl)\n"
            f"assert r2 == {{'bruto': {bruto2}, 'tarif_persen': '7', 'pph21': {p2}, 'gaji_bersih': {bruto2 - p2}}}\n"
        )
        think = [
            "Kita perlu mencocokkan penghasilan bruto ke rentang `(batas_bawah, batas_atas)` pada `tabel_ter`.",
            "Gunakan `Decimal` agar perkalian persentase TER seperti `'1.25'` eksak sebelum dikonversi ke `int`.",
        ]
        steps = [
            "Iterasi tiap tuple `(low, high, rate_str)` hingga ditemukan `low <= bruto <= high`.",
            "Hitung `pph21 = int((Decimal(bruto) * Decimal(rate_str)) / Decimal('100'))` dan hitung `gaji_bersih`.",
        ]
        rubric = ["Decimal", "tabel_ter", "pph21", fn]
        schema_seed = "ctx_trn_ter"

    elif arch == "ctx_trn_efaktur_json":
        fn = "susun_payload_efaktur"
        seller = f"0{rng.randint(10, 99)}{rng.randint(1000000000000, 9999999999999)}"
        buyer = f"3275{rng.randint(100000000000, 999999999999)}"
        price = rng.randint(2, 9) * 1_200_000
        qty = rng.randint(2, 5)
        question = (
            f"Bangun fungsi Python `{fn}(seller_tin: str, buyer_tin: str, tanggal: str, items: list[dict]) -> dict` untuk payload JSON CoreTax {company}.\n"
            f"Tiap elemen `items` memiliki kunci `'code'`, `'name'`, `'price'` (int), `'qty'` (int), `'is_luxury'` (bool). "
            f"Hitung `tax_base = price * qty`, `other_tax_base = tax_base if is_luxury else (tax_base * 11) // 12`, `vat = (other_tax_base * 12) // 100`. "
            f"Kembalikan dict dengan `SellerTIN`, `BuyerTIN`, `TaxInvoiceDate`, `Items` (berisi `Code`, `Name`, `TaxBase`, `OtherTaxBase`, `VAT`), dan total `TotalTaxBase`, `TotalOtherTaxBase`, `TotalVAT`."
        )
        code = (
            f"def {fn}(seller_tin: str, buyer_tin: str, tanggal: str, items: list[dict]) -> dict:\n"
            "    out_items = []\n"
            "    tot_dpp = tot_other = tot_vat = 0\n"
            "    for it in items:\n"
            "        dpp = int(it['price']) * int(it['qty'])\n"
            "        other = dpp if it.get('is_luxury') else (dpp * 11) // 12\n"
            "        vat = (other * 12) // 100\n"
            "        out_items.append({'Code': it['code'], 'Name': it['name'], 'TaxBase': dpp, 'OtherTaxBase': other, 'VAT': vat})\n"
            "        tot_dpp += dpp\n"
            "        tot_other += other\n"
            "        tot_vat += vat\n"
            "    return {\n"
            "        'SellerTIN': seller_tin,\n"
            "        'BuyerTIN': buyer_tin,\n"
            "        'TaxInvoiceDate': tanggal,\n"
            "        'Items': out_items,\n"
            "        'TotalTaxBase': tot_dpp,\n"
            "        'TotalOtherTaxBase': tot_other,\n"
            "        'TotalVAT': tot_vat,\n"
            "    }"
        )
        dpp_tot = price * qty
        oth_tot = (dpp_tot * 11) // 12
        vat_tot = (oth_tot * 12) // 100
        test_code = (
            f"res = {fn}('{seller}', '{buyer}', '2026-04-15', [{{'code': 'A01', 'name': '{item}', 'price': {price}, 'qty': {qty}, 'is_luxury': False}}])\n"
            f"assert res['SellerTIN'] == '{seller}' and res['BuyerTIN'] == '{buyer}'\n"
            f"assert res['TotalTaxBase'] == {dpp_tot} and res['TotalOtherTaxBase'] == {oth_tot} and res['TotalVAT'] == {vat_tot}\n"
            "assert len(res['Items']) == 1 and res['Items'][0]['VAT'] == res['TotalVAT']\n"
        )
        think = [
            f"Fungsi `{fn}` harus membentuk struktur JSON faktur CoreTax dengan hitungan PMK 131/2024 per baris barang.",
            "Hitung `TaxBase`, `OtherTaxBase` (11/12 untuk non-mewah), dan `VAT` 12% lalu akumulasi total faktur.",
        ]
        steps = [
            "Iterasi setiap baris `items` untuk menghitung `TaxBase`, `OtherTaxBase`, dan `VAT`.",
            "Kemas baris item dan total agregat ke dalam dictionary JSON CoreTax.",
        ]
        rubric = ["TaxBase", "OtherTaxBase", "TotalVAT", fn]
        schema_seed = "ctx_trn_efaktur_json"

    elif arch == "ctx_trn_efaktur_xml":
        fn = "rakit_xml_faktur"
        tin = f"0{rng.randint(10, 99)}{rng.randint(1000000000000, 9999999999999)}"
        btin = f"3201{rng.randint(100000000000, 999999999999)}"
        dpp = rng.randint(5, 30) * 1_200_000
        question = (
            f"Buat fungsi Python `{fn}(seller_tin: str, buyer_tin: str, trx_code: str, harga_dpp: int) -> str` untuk menghasilkan XML `<TaxInvoice>` CoreTax ({company}).\n"
            f"Untuk `trx_code == '04'`, `other_base = (harga_dpp * 11) // 12`; selain itu `other_base = harga_dpp`. Hitung `vat = (other_base * 12) // 100`. "
            f"Gunakan `xml.etree.ElementTree` untuk menyusun elemen root `<TaxInvoice>` berisi child `<SellerTIN>`, `<BuyerTIN>`, `<TrxCode>`, `<TotalTaxBase>`, `<TotalOtherTaxBase>`, dan `<TotalVAT>`."
        )
        code = (
            "import xml.etree.ElementTree as ET\n\n"
            f"def {fn}(seller_tin: str, buyer_tin: str, trx_code: str, harga_dpp: int) -> str:\n"
            "    other_base = (harga_dpp * 11) // 12 if trx_code == '04' else int(harga_dpp)\n"
            "    vat = (other_base * 12) // 100\n"
            "    root = ET.Element('TaxInvoice')\n"
            "    for tag, val in [\n"
            "        ('SellerTIN', seller_tin),\n"
            "        ('BuyerTIN', buyer_tin),\n"
            "        ('TrxCode', trx_code),\n"
            "        ('TotalTaxBase', str(harga_dpp)),\n"
            "        ('TotalOtherTaxBase', str(other_base)),\n"
            "        ('TotalVAT', str(vat)),\n"
            "    ]:\n"
            "        el = ET.SubElement(root, tag)\n"
            "        el.text = str(val)\n"
            "    return ET.tostring(root, encoding='unicode')"
        )
        oth = (dpp * 11) // 12
        vat = (oth * 12) // 100
        test_code = (
            "import xml.etree.ElementTree as ET\n"
            f"xml_s = {fn}('{tin}', '{btin}', '04', {dpp})\n"
            "root = ET.fromstring(xml_s)\n"
            "assert root.tag == 'TaxInvoice'\n"
            f"assert root.findtext('SellerTIN') == '{tin}' and root.findtext('TrxCode') == '04'\n"
            f"assert root.findtext('TotalOtherTaxBase') == '{oth}' and root.findtext('TotalVAT') == '{vat}'\n"
        )
        think = [
            f"Menyusun XML CoreTax harus memakai `xml.etree.ElementTree` agar karakter khusus ter-escape otomatis.",
            "Kode `'04'` menerapkan DPP Nilai Lain `11/12` sebelum dikalikan PPN `12%`.",
        ]
        steps = [
            "Hitung `other_base` dan `vat` sesuai `trx_code`.",
            "Bangun pohon XML `<TaxInvoice>` lewat `ElementTree` dan serialisasikan dengan `ET.tostring(..., encoding='unicode')`.",
        ]
        rubric = ["ElementTree", "TaxInvoice", "TotalVAT", fn]
        schema_seed = "ctx_trn_efaktur_xml"

    elif arch == "ctx_trn_pp55_umkm":
        fn = "hitung_pp55_tahunan"
        m1 = rng.randint(180, 260) * 1_000_000
        m2 = rng.randint(280, 340) * 1_000_000
        question = (
            f"Bangun fungsi Python `{fn}(omzet_bulanan: list[int], is_op: bool = True) -> dict` untuk menghitung PPh Final UMKM 0,5% (PP 55/2022) bagi {person} ({city}).\n"
            f"Jika `is_op=True`, akumulasi omzet hingga `500_000_000` bebas pajak dan hanya selisih di atas `500_000_000` yang dikenai `0.5%` (`// 200`). "
            f"Jika `is_op=False` (WP Badan), seluruh omzet dikenai `0.5%`. Kembalikan `{{'omzet_kena_pajak': int, 'total_pajak': int}}`."
        )
        code = (
            f"def {fn}(omzet_bulanan: list[int], is_op: bool = True) -> dict:\n"
            "    total_omzet = sum(int(x) for x in omzet_bulanan)\n"
            "    kena_pajak = max(0, total_omzet - 500_000_000) if is_op else total_omzet\n"
            "    total_pajak = (kena_pajak * 5) // 1000\n"
            "    return {'omzet_kena_pajak': kena_pajak, 'total_pajak': total_pajak}"
        )
        kp_op = max(0, (m1 + m2) - 500_000_000)
        tax_op = (kp_op * 5) // 1000
        tax_bd = ((m1 + m2) * 5) // 1000
        test_code = (
            f"assert {fn}([{m1}, {m2}], is_op=True) == {{'omzet_kena_pajak': {kp_op}, 'total_pajak': {tax_op}}}\n"
            f"assert {fn}([{m1}, {m2}], is_op=False) == {{'omzet_kena_pajak': {m1 + m2}, 'total_pajak': {tax_bd}}}\n"
            f"assert {fn}([300_000_000], is_op=True) == {{'omzet_kena_pajak': 0, 'total_pajak': 0}}\n"
        )
        think = [
            "Pada PP 55/2022, WP Orang Pribadi memperoleh pembebasan omzet bruto kumulatif Rp500 juta per tahun pajak.",
            "WP Badan langsung dikenai tarif 0,5% dari keseluruhan omzet tanpa batas bebas Rp500 juta.",
        ]
        steps = [
            "Jumlahkan omzet bulanan menjadi `total_omzet`.",
            "Kurangi `500_000_000` (minimum 0) jika `is_op=True`, lalu kalikan `5 / 1000`.",
        ]
        rubric = ["500_000_000", "PP 55", "total_pajak", fn]
        schema_seed = "ctx_trn_pp55"

    # -------------------- VALIDATION ARCHETYPES --------------------
    elif arch == "ctx_val_nitku_validator":
        fn = "validasi_identitas_pajak_val"
        npwp15 = "".join(str(rng.randint(1, 9)) for _ in range(15))
        cab = f"{rng.randint(1, 9):06d}"
        question = (
            f"Siapkan rutin Python `{fn}(teks_id: str, kode_cabang: str = '000000') -> dict` bagi {company} ({city}).\n"
            f"Bersihkan tanda titik, strip, dan spasi dari `teks_id`. Terima hanya 15 digit (beri awalan `'0'`) atau 16 digit (pakai langsung). "
            f"Validasi `kode_cabang` harus 6 digit angka. Keluarkan `{{'ok': bool, 'npwp16': str, 'nitku': str}}` (`npwp16=''` dan `nitku=''` bila gagal)."
        )
        code = (
            f"def {fn}(teks_id: str, kode_cabang: str = '000000') -> dict:\n"
            "    bersih = ''.join(c for c in str(teks_id) if c not in '.- ')\n"
            "    cab = str(kode_cabang).strip()\n"
            "    if not bersih.isdigit() or not (cab.isdigit() and len(cab) == 6):\n"
            "        return {'ok': False, 'npwp16': '', 'nitku': ''}\n"
            "    if len(bersih) == 15:\n"
            "        npwp16 = '0' + bersih\n"
            "    elif len(bersih) == 16:\n"
            "        npwp16 = bersih\n"
            "    else:\n"
            "        return {'ok': False, 'npwp16': '', 'nitku': ''}\n"
            "    return {'ok': True, 'npwp16': npwp16, 'nitku': npwp16 + cab}"
        )
        test_code = (
            f"assert {fn}('{npwp15}', '{cab}') == {{'ok': True, 'npwp16': '0{npwp15}', 'nitku': '0{npwp15}{cab}'}}\n"
            f"assert {fn}('1234', '{cab}')['ok'] is False\n"
            f"assert {fn}('0{npwp15}', '01')['ok'] is False\n"
        )
        think = [
            "Rutin validasi harus memeriksa keabsahan digit identitas 15/16 serta kode cabang tepat 6 angka.",
            "Padding `'0'` diterapkan khusus pada NPWP 15 digit lama agar setara 16 digit CoreTax.",
        ]
        steps = [
            "Hapus pemisah `.- ` dan cek panjang 15 atau 16 digit numerik.",
            "Pastikan `kode_cabang` 6 digit lalu bentuk `nitku = npwp16 + cab`.",
        ]
        rubric = ["npwp16", "nitku", fn]
        schema_seed = "ctx_val_nitku"

    elif arch == "ctx_val_ppn_invoice_sum":
        fn = "rekap_ppn_faktur_val"
        h_a = rng.randint(5, 15) * 1_200_000
        h_b = rng.randint(4, 12) * 1_000_000
        question = (
            f"Implementasikan validator `{fn}(baris_barang: list[dict]) -> dict` untuk {company} ({item}).\n"
            f"Setiap elemen berisi `'nominal'` (int) dan `'mewah'` (bool). Terapkan aturan DPP Nilai Lain `11/12` untuk non-mewah dan `12%` langsung untuk mewah (`// 12`, `// 100`). "
            f"Kembalikan `{{'total_dpp_lain': int, 'total_ppn': int, 'grand_total': int}}`."
        )
        code = (
            f"def {fn}(baris_barang: list[dict]) -> dict:\n"
            "    tot_nom = tot_dpp_lain = tot_ppn = 0\n"
            "    for b in baris_barang:\n"
            "        nom = int(b['nominal'])\n"
            "        dpp_lain = nom if b.get('mewah') else (nom * 11) // 12\n"
            "        ppn = (dpp_lain * 12) // 100\n"
            "        tot_nom += nom\n"
            "        tot_dpp_lain += dpp_lain\n"
            "        tot_ppn += ppn\n"
            "    return {'total_dpp_lain': tot_dpp_lain, 'total_ppn': tot_ppn, 'grand_total': tot_nom + tot_ppn}"
        )
        d1 = (h_a * 11) // 12
        p1 = (d1 * 12) // 100
        p2 = (h_b * 12) // 100
        test_code = (
            f"res = {fn}([{{'nominal': {h_a}, 'mewah': False}}, {{'nominal': {h_b}, 'mewah': True}}])\n"
            f"assert res == {{'total_dpp_lain': {d1 + h_b}, 'total_ppn': {p1 + p2}, 'grand_total': {h_a + h_b + p1 + p2}}}\n"
        )
        think = [
            "Akumulasi per baris harus memisahkan barang mewah dari barang umum yang memakai dasar pengenaan 11/12.",
            "Tambahkan `total_ppn` ke total nominal kotor untuk memperoleh `grand_total`.",
        ]
        steps = [
            "Hitung `dpp_lain` dan `ppn` masing-masing baris secara integer.",
            "Jumlahkan seluruh baris dan kembalikan `total_dpp_lain`, `total_ppn`, serta `grand_total`.",
        ]
        rubric = ["total_ppn", "11", "12", fn]
        schema_seed = "ctx_val_ppn"

    elif arch == "ctx_val_pph21_neto":
        fn = "hitung_payroll_ter_val"
        g1 = rng.randint(7, 12) * 1_000_000
        g2 = rng.randint(13, 20) * 1_000_000
        question = (
            f"Siapkan fungsi `{fn}(pegawai: list[tuple[str, int, str]]) -> dict` bagi tim HR {company} ({city}).\n"
            f"Input adalah daftar `(nama, bruto_int, persen_ter_str)`. Hitung potongan PPh 21 tiap pegawai memakai `Decimal` (bulat ke bawah menjadi `int`), "
            f"lalu kembalikan `{{'total_bruto': int, 'total_pph21': int, 'total_dibayar': int}}`."
        )
        code = (
            "from decimal import Decimal\n\n"
            f"def {fn}(pegawai: list[tuple[str, int, str]]) -> dict:\n"
            "    tot_b = tot_p = 0\n"
            "    for _, bruto, rate_s in pegawai:\n"
            "        pajak = int((Decimal(int(bruto)) * Decimal(str(rate_s))) / Decimal('100'))\n"
            "        tot_b += int(bruto)\n"
            "        tot_p += pajak\n"
            "    return {'total_bruto': tot_b, 'total_pph21': tot_p, 'total_dibayar': tot_b - tot_p}"
        )
        t1 = (g1 * 2) // 100
        t2 = (g2 * 5) // 100
        test_code = (
            f"out = {fn}([('{person}', {g1}, '2'), ('Staf B', {g2}, '5')])\n"
            f"assert out == {{'total_bruto': {g1 + g2}, 'total_pph21': {t1 + t2}, 'total_dibayar': {g1 + g2 - t1 - t2}}}\n"
        )
        think = [
            "Setiap pegawai memiliki tarif TER tersendiri dalam string desimal sehingga perlu dihitung memakai `Decimal`.",
            "Akumulasi total bruto dan total pajak terpotong lalu kurangkan untuk memperoleh nilai dibayar.",
        ]
        steps = [
            "Hitung potongan tiap pegawai via `Decimal` dan konversi integer.",
            "Jumlahkan total bruto, PPh 21, dan nilai bersih.",
        ]
        rubric = ["Decimal", "total_pph21", fn]
        schema_seed = "ctx_val_ter"

    elif arch == "ctx_val_coretax_xml_parse":
        fn = "ekstrak_ringkasan_xml_val"
        tin = f"0{rng.randint(10, 99)}{rng.randint(1000000000000, 9999999999999)}"
        vat = rng.randint(100, 900) * 11_000
        question = (
            f"Tuliskan rutin Python `{fn}(xml_text: str) -> dict` yang mengurai dokumen XML `<TaxInvoice>` dari {company}.\n"
            f"Ambil elemen `SellerTIN`, `TrxCode`, dan `TotalVAT` (ubah ke `int`), lalu periksa apakah `len(SellerTIN) == 16` dan `SellerTIN.isdigit()`. "
            f"Kembalikan `{{'seller_tin': str, 'trx_code': str, 'total_vat': int, 'tin_valid': bool}}`."
        )
        code = (
            "import xml.etree.ElementTree as ET\n\n"
            f"def {fn}(xml_text: str) -> dict:\n"
            "    root = ET.fromstring(xml_text)\n"
            "    stin = (root.findtext('SellerTIN') or '').strip()\n"
            "    code = (root.findtext('TrxCode') or '').strip()\n"
            "    vat = int((root.findtext('TotalVAT') or '0').strip())\n"
            "    return {'seller_tin': stin, 'trx_code': code, 'total_vat': vat, 'tin_valid': len(stin) == 16 and stin.isdigit()}"
        )
        test_code = (
            f"doc = '<TaxInvoice><SellerTIN>{tin}</SellerTIN><TrxCode>04</TrxCode><TotalVAT>{vat}</TotalVAT></TaxInvoice>'\n"
            f"assert {fn}(doc) == {{'seller_tin': '{tin}', 'trx_code': '04', 'total_vat': {vat}, 'tin_valid': True}}\n"
        )
        think = [
            "Parsing dokumen XML faktur harus menggunakan `xml.etree.ElementTree.fromstring` secara aman.",
            "Validasi panjang 16 digit numerik pada `SellerTIN` sesuai standar identitas CoreTax.",
        ]
        steps = [
            "Parse string XML dan ekstrak teks elemen `SellerTIN`, `TrxCode`, serta `TotalVAT`.",
            "Cek keabsahan TIN 16 digit dan kembalikan dict ringkasan.",
        ]
        rubric = ["fromstring", "SellerTIN", fn]
        schema_seed = "ctx_val_xml"

    # -------------------- TEST ARCHETYPES (UNSEEN) --------------------
    elif arch == "ctx_tst_npwp16_nitku":
        fn = "parse_npwp16_coretax"
        npwp15 = "".join(str(rng.randint(1, 9)) for _ in range(15))
        nik16 = f"31{rng.randint(71, 75)}{rng.randint(10, 79)}{rng.randint(10, 28)}{rng.randint(1, 12):02d}{rng.randint(85, 99)}{rng.randint(1000, 9999)}"
        cab = f"{rng.randint(1, 9):06d}"
        question = (
            f"Lengkapi prosedur produksi `{fn}(identitas: str, kode_tku: str = '000000') -> dict` untuk modul registrasi wajib pajak {company} di {city}.\n"
            f"Spesifikasi: hilangkan titik, tanda hubung, dan spasi; angka 15 digit dipad dengan awalan `'0'` (`tipe='NPWP15_PAD'`), angka 16 digit dipertahankan (`tipe='NIK_16'`); "
            f"`kode_tku` harus tepat 6 digit numerik. Jika format tidak sah, lempar `ValueError`. Jika sah, kembalikan "
            f"`{{'npwp16': str, 'nitku22': str, 'tipe': str}}` dengan `nitku22 = npwp16 + kode_tku`."
        )
        code = (
            f"def {fn}(identitas: str, kode_tku: str = '000000') -> dict:\n"
            "    norm = ''.join(ch for ch in str(identitas) if ch not in '.- ')\n"
            "    tku = str(kode_tku).strip()\n"
            "    if not norm.isdigit():\n"
            "        raise ValueError('Identitas wajib pajak hanya boleh memuat angka')\n"
            "    if not (tku.isdigit() and len(tku) == 6):\n"
            "        raise ValueError('Kode TKU cabang wajib 6 digit')\n"
            "    if len(norm) == 15:\n"
            "        npwp16, tipe = '0' + norm, 'NPWP15_PAD'\n"
            "    elif len(norm) == 16:\n"
            "        npwp16, tipe = norm, 'NIK_16'\n"
            "    else:\n"
            "        raise ValueError('Panjang identitas harus 15 atau 16 digit')\n"
            "    return {'npwp16': npwp16, 'nitku22': npwp16 + tku, 'tipe': tipe}"
        )
        test_code = (
            f"a = {fn}('{npwp15[:2]}.{npwp15[2:5]}.{npwp15[5:8]}.{npwp15[8]}-{npwp15[9:12]}.{npwp15[12:]}', '{cab}')\n"
            f"assert a == {{'npwp16': '0{npwp15}', 'nitku22': '0{npwp15}{cab}', 'tipe': 'NPWP15_PAD'}}\n"
            f"b = {fn}('{nik16}')\n"
            f"assert b == {{'npwp16': '{nik16}', 'nitku22': '{nik16}000000', 'tipe': 'NIK_16'}}\n"
            "try:\n"
            f"    {fn}('1234567890')\n"
            "    raise AssertionError('Harus gagal')\n"
            "except ValueError:\n"
            "    pass\n"
        )
        think = [
            f"Prosedur `{fn}` bertugas menstandardisasi NPWP lama 15 digit maupun NIK 16 digit ke format NITKU 22 digit.",
            "Input tidak valid seperti panjang salah atau karakter huruf wajib memicu `ValueError`.",
        ]
        steps = [
            "Hapus pemisah `.- ` dan validasi angka pada `identitas` serta panjang 6 digit pada `kode_tku`.",
            "Tambahkan `'0'` di depan 15 digit (`NPWP15_PAD`), pertahankan 16 digit (`NIK_16`), lalu gabungkan `nitku22`.",
        ]
        rubric = ["ValueError", "NPWP15_PAD", "nitku22", fn]
        schema_seed = "ctx_tst_npwp16"

    elif arch == "ctx_tst_coretax_ppn_batch":
        fn = "hitung_ppn_kurang_bayar"
        p_non = rng.randint(10, 40) * 1_200_000
        disc = rng.randint(1, 5) * 1_200_000
        p_lux = rng.randint(6, 20) * 1_000_000
        pm = rng.randint(2, 8) * 100_000
        question = (
            f"Tuliskan skrip fungsi `{fn}(daftar_item: list[dict], pajak_masukan: int = 0) -> dict` bagi divisi pajak {company} ({item}).\n"
            f"Setiap elemen `daftar_item` memuat `'harga_bruto'` (int), `'diskon'` (int), dan `'kategori'` (`'mewah'` atau `'umum'`). "
            f"`dpp = harga_bruto - diskon`. Bagi `'umum'`, hitung `dpp_nilai_lain = (dpp * 11) // 12` dan `ppn = (dpp_nilai_lain * 12) // 100`; "
            f"bagi `'mewah'`, `dpp_nilai_lain = dpp` dan `ppn = (dpp * 12) // 100`. "
            f"Kembalikan `{{'ppn_keluaran': int, 'pajak_masukan': int, 'kurang_bayar': int}}` (`kurang_bayar = ppn_keluaran - pajak_masukan`)."
        )
        code = (
            f"def {fn}(daftar_item: list[dict], pajak_masukan: int = 0) -> dict:\n"
            "    ppn_keluaran = 0\n"
            "    for row in daftar_item:\n"
            "        dpp = int(row['harga_bruto']) - int(row.get('diskon', 0))\n"
            "        if dpp < 0:\n"
            "            raise ValueError('DPP negatif')\n"
            "        if row.get('kategori') == 'mewah':\n"
            "            dasar = dpp\n"
            "        else:\n"
            "            dasar = (dpp * 11) // 12\n"
            "        ppn_keluaran += (dasar * 12) // 100\n"
            "    return {\n"
            "        'ppn_keluaran': ppn_keluaran,\n"
            "        'pajak_masukan': int(pajak_masukan),\n"
            "        'kurang_bayar': ppn_keluaran - int(pajak_masukan),\n"
            "    }"
        )
        d_n = ((p_non - disc) * 11) // 12
        v_n = (d_n * 12) // 100
        v_l = (p_lux * 12) // 100
        tot_k = v_n + v_l
        test_code = (
            f"out = {fn}([{{'harga_bruto': {p_non}, 'diskon': {disc}, 'kategori': 'umum'}}, {{'harga_bruto': {p_lux}, 'diskon': 0, 'kategori': 'mewah'}}], pajak_masukan={pm})\n"
            f"assert out == {{'ppn_keluaran': {tot_k}, 'pajak_masukan': {pm}, 'kurang_bayar': {tot_k - pm}}}\n"
        )
        think = [
            "Setelah diskon dikurangkan dari `harga_bruto`, kategori `'umum'` memakai dasar `11/12` sementara `'mewah'` memakai DPP penuh sebelum dikalikan `12%`.",
            "Selisih `ppn_keluaran - pajak_masukan` menghasilkan nilai `kurang_bayar` masa pajak.",
        ]
        steps = [
            "Kurangkan diskon per item lalu tentukan dasar pengenaan `11/12` atau penuh.",
            "Akumulasi `ppn_keluaran` dan hitung `kurang_bayar`.",
        ]
        rubric = ["ppn_keluaran", "kurang_bayar", "11", fn]
        schema_seed = "ctx_tst_ppn_batch"

    elif arch == "ctx_tst_pph21_ter_payroll":
        fn = "hitung_batch_pph21_ter"
        b1 = rng.randint(6, 10) * 1_000_000
        b2 = rng.randint(14, 22) * 1_000_000
        question = (
            f"Buat handler payroll `{fn}(data_gaji: list[dict], tarif_kategori: dict[str, list]) -> dict` untuk {company} ({city}).\n"
            f"Tiap item `data_gaji` berisi `'nama'`, `'kategori'` (`'A'`/`'B'`/`'C'`), dan `'bruto'` (int). Cari interval `(min_b, max_b, persen_str)` di `tarif_kategori[kategori]`, "
            f"hitung potongan PPh 21 `int((Decimal(bruto) * Decimal(persen_str)) / Decimal('100'))`, lalu kembalikan `{{'rincian': list[dict], 'total_setor': int}}` "
            f"dengan setiap elemen rincian memuat `'nama'`, `'tarif'`, `'pph21'`, `'neto'`."
        )
        code = (
            "from decimal import Decimal\n\n"
            f"def {fn}(data_gaji: list[dict], tarif_kategori: dict[str, list[tuple[int, int, str]]]) -> dict:\n"
            "    rincian = []\n"
            "    total_setor = 0\n"
            "    for emp in data_gaji:\n"
            "        kat = emp['kategori']\n"
            "        bruto = int(emp['bruto'])\n"
            "        matched_rate = None\n"
            "        for low, high, r_str in tarif_kategori[kat]:\n"
            "            if low <= bruto <= high:\n"
            "                matched_rate = r_str\n"
            "                break\n"
            "        if matched_rate is None:\n"
            "            raise ValueError(f'Bruto tidak tercakup di kategori {kat}')\n"
            "        pph = int((Decimal(bruto) * Decimal(matched_rate)) / Decimal('100'))\n"
            "        rincian.append({'nama': emp['nama'], 'tarif': matched_rate, 'pph21': pph, 'neto': bruto - pph})\n"
            "        total_setor += pph\n"
            "    return {'rincian': rincian, 'total_setor': total_setor}"
        )
        t1 = (b1 * 15) // 1000
        t2 = (b2 * 6) // 100
        test_code = (
            "tk = {'A': [(0, 5400000, '0'), (5400001, 12000000, '1.5')], 'B': [(0, 6200000, '0'), (6200001, 25000000, '6')]}\n"
            f"res = {fn}([{{'nama': '{person}', 'kategori': 'A', 'bruto': {b1}}}, {{'nama': 'Pegawai Dua', 'kategori': 'B', 'bruto': {b2}}}], tk)\n"
            f"assert res['total_setor'] == {t1 + t2}\n"
            f"assert res['rincian'][0] == {{'nama': '{person}', 'tarif': '1.5', 'pph21': {t1}, 'neto': {b1 - t1}}}\n"
        )
        think = [
            "Setiap kategori PTKP (`A`, `B`, `C`) memiliki tabel lapisan tarif TER masing-masing.",
            "Dengan `Decimal`, persentase pecahan seperti `'1.5'` dapat dihitung tepat sebelum dibulatkan ke bawah menjadi integer.",
        ]
        steps = [
            "Ambil daftar rentang berdasarkan `emp['kategori']` dan temukan tarif yang sesuai.",
            "Hitung `pph21` per pegawai, susun `rincian`, dan jumlahkan `total_setor`.",
        ]
        rubric = ["Decimal", "total_setor", "tarif_kategori", fn]
        schema_seed = "ctx_tst_ter"

    elif arch == "ctx_tst_efaktur_payload_dict":
        fn = "generate_coretax_invoice_dict"
        stin = f"0{rng.randint(10, 99)}{rng.randint(1000000000000, 9999999999999)}"
        btin = f"3374{rng.randint(100000000000, 999999999999)}"
        p1 = rng.randint(4, 15) * 1_200_000
        q1 = rng.randint(1, 4)
        question = (
            f"Susun fungsi generator payload CoreTax `{fn}(seller_tin: str, buyer_tin: str, tgl: str, goods: list[dict]) -> dict` bagi {company}.\n"
            f"Input tiap item: `'sku'`, `'desc'`, `'unit_price'`, `'qty'`, `'luxury'` (bool). "
            f"Tetapkan `TaxInvoiceOpt='Normal'`, `TrxCode='01'` bila seluruh item luxury atau `'04'` bila ada non-luxury. "
            f"Hitung `TaxBase = unit_price * qty`, `OtherTaxBase = TaxBase if luxury else (TaxBase * 11) // 12`, `VATRate = 12`, `VAT = (OtherTaxBase * 12) // 100`. "
            f"Kemas ke kunci `TaxInvoiceOpt`, `TrxCode`, `TaxInvoiceDate`, `TIN`, `BuyerTIN`, `GoodService`, dan `TotalVAT`."
        )
        code = (
            f"def {fn}(seller_tin: str, buyer_tin: str, tgl: str, goods: list[dict]) -> dict:\n"
            "    services = []\n"
            "    all_lux = bool(goods) and all(bool(g.get('luxury')) for g in goods)\n"
            "    tot_vat = 0\n"
            "    for g in goods:\n"
            "        tb = int(g['unit_price']) * int(g['qty'])\n"
            "        ob = tb if g.get('luxury') else (tb * 11) // 12\n"
            "        vat = (ob * 12) // 100\n"
            "        services.append({'Code': g['sku'], 'Name': g['desc'], 'TaxBase': tb, 'OtherTaxBase': ob, 'VATRate': 12, 'VAT': vat})\n"
            "        tot_vat += vat\n"
            "    return {\n"
            "        'TaxInvoiceOpt': 'Normal',\n"
            "        'TrxCode': '01' if all_lux else '04',\n"
            "        'TaxInvoiceDate': tgl,\n"
            "        'TIN': seller_tin,\n"
            "        'BuyerTIN': buyer_tin,\n"
            "        'GoodService': services,\n"
            "        'TotalVAT': tot_vat,\n"
            "    }"
        )
        tb = p1 * q1
        ob = (tb * 11) // 12
        vt = (ob * 12) // 100
        test_code = (
            f"pl = {fn}('{stin}', '{btin}', '2026-06-10', [{{'sku': 'S1', 'desc': '{item}', 'unit_price': {p1}, 'qty': {q1}, 'luxury': False}}])\n"
            f"assert pl['TrxCode'] == '04' and pl['TaxInvoiceOpt'] == 'Normal'\n"
            f"assert pl['TIN'] == '{stin}' and pl['TotalVAT'] == {vt}\n"
            f"assert pl['GoodService'][0]['OtherTaxBase'] == {ob} and pl['GoodService'][0]['VATRate'] == 12\n"
        )
        think = [
            "Payload JSON CoreTax membutuhkan rincian `GoodService` berisi `TaxBase`, `OtherTaxBase`, `VATRate=12`, dan `VAT`.",
            "Kode transaksi `'04'` dipilih otomatis saat ada barang/jasa non-mewah.",
        ]
        steps = [
            "Tentukan `TrxCode` (`'01'` vs `'04'`) berdasarkan status luxury barang.",
            "Hitung DPP Nilai Lain serta PPN per baris dan kembalikan struktur JSON lengkap.",
        ]
        rubric = ["GoodService", "OtherTaxBase", "TaxInvoiceOpt", fn]
        schema_seed = "ctx_tst_efaktur_dict"

    elif arch == "ctx_tst_coretax_xml_builder":
        fn = "build_coretax_xml_string"
        stin = f"0{rng.randint(10, 99)}{rng.randint(1000000000000, 9999999999999)}"
        btin = f"3578{rng.randint(100000000000, 999999999999)}"
        dpp = rng.randint(3, 25) * 1_200_000
        question = (
            f"Bangun fungsi Python `{fn}(tin_penjual: str, tin_pembeli: str, kode_trx: str, nilai_dpp: int) -> str` bagi layanan ekspor XML {company}.\n"
            f"Susun XML root `<TaxInvoice>` memakai `xml.etree.ElementTree` dengan tag `<SellerTIN>`, `<BuyerTIN>`, `<TrxCode>`, `<TaxBase>`, `<OtherTaxBase>`, dan `<VAT>`. "
            f"Untuk `kode_trx == '04'`, hitung `other = (nilai_dpp * 11) // 12`; selainnya `other = nilai_dpp`. PPN selalu `(other * 12) // 100`."
        )
        code = (
            "import xml.etree.ElementTree as ET\n\n"
            f"def {fn}(tin_penjual: str, tin_pembeli: str, kode_trx: str, nilai_dpp: int) -> str:\n"
            "    other = (int(nilai_dpp) * 11) // 12 if kode_trx == '04' else int(nilai_dpp)\n"
            "    vat = (other * 12) // 100\n"
            "    inv = ET.Element('TaxInvoice')\n"
            "    pairs = [\n"
            "        ('SellerTIN', tin_penjual),\n"
            "        ('BuyerTIN', tin_pembeli),\n"
            "        ('TrxCode', kode_trx),\n"
            "        ('TaxBase', str(nilai_dpp)),\n"
            "        ('OtherTaxBase', str(other)),\n"
            "        ('VAT', str(vat)),\n"
            "    ]\n"
            "    for k, v in pairs:\n"
            "        node = ET.SubElement(inv, k)\n"
            "        node.text = str(v)\n"
            "    return ET.tostring(inv, encoding='unicode')"
        )
        oth = (dpp * 11) // 12
        vat = (oth * 12) // 100
        test_code = (
            "import xml.etree.ElementTree as ET\n"
            f"out = {fn}('{stin}', '{btin}', '04', {dpp})\n"
            "el = ET.fromstring(out)\n"
            f"assert el.findtext('BuyerTIN') == '{btin}' and el.findtext('OtherTaxBase') == '{oth}' and el.findtext('VAT') == '{vat}'\n"
            f"out2 = {fn}('{stin}', '{btin}', '01', 10_000_000)\n"
            "assert ET.fromstring(out2).findtext('VAT') == '1200000'\n"
        )
        think = [
            "XML CoreTax aman dirangkai dengan `xml.etree.ElementTree` agar tag dan isi tervalidasi sintaksisnya.",
            "Pastikan `OtherTaxBase` mengikuti aturan kode transaksi `'04'` (`11/12`) vs `'01'` (`100%`).",
        ]
        steps = [
            "Hitung `OtherTaxBase` dan `VAT` secara integer.",
            "Buat node `<TaxInvoice>` beserta keenam sub-elemennya dan kembalikan string Unicode.",
        ]
        rubric = ["ElementTree", "OtherTaxBase", "TaxInvoice", fn]
        schema_seed = "ctx_tst_xml_builder"

    else:  # ctx_tst_pp55_kumulatif_op
        fn = "kalkulasi_pph_final_kumulatif"
        prior = rng.randint(350, 460) * 1_000_000
        cur1 = rng.randint(60, 120) * 1_000_000
        cur2 = rng.randint(50, 90) * 1_000_000
        question = (
            f"Buat prosedur Python `{fn}(omzet_awal: int, omzet_periode: list[int], wajib_pajak_op: bool = True) -> dict` untuk {person} di {city}.\n"
            f"Batas bebas pajak WP Orang Pribadi PP 55/2022 adalah `500_000_000` kumulatif per tahun (tarif `0,5%`, yaitu `* 5 // 1000`). "
            f"Untuk setiap bulan pada `omzet_periode`, hitung porsi kena pajak setelah melewati `500_000_000` (jika `wajib_pajak_op=True`) atau seluruhnya (jika `False`). "
            f"Kembalikan `{{'omzet_akhir': int, 'pajak_per_bulan': list[int], 'total_pph': int}}`."
        )
        code = (
            f"def {fn}(omzet_awal: int, omzet_periode: list[int], wajib_pajak_op: bool = True) -> dict:\n"
            "    batas = 500_000_000\n"
            "    kum = int(omzet_awal)\n"
            "    pajak_list = []\n"
            "    for omz in omzet_periode:\n"
            "        prev = kum\n"
            "        kum += int(omz)\n"
            "        kena = max(0, kum - max(batas, prev)) if wajib_pajak_op else int(omz)\n"
            "        pajak_list.append((kena * 5) // 1000)\n"
            "    return {'omzet_akhir': kum, 'pajak_per_bulan': pajak_list, 'total_pph': sum(pajak_list)}"
        )
        k1 = max(0, (prior + cur1) - max(500_000_000, prior))
        k2 = max(0, (prior + cur1 + cur2) - max(500_000_000, prior + cur1))
        t1 = (k1 * 5) // 1000
        t2 = (k2 * 5) // 1000
        test_code = (
            f"r = {fn}({prior}, [{cur1}, {cur2}], wajib_pajak_op=True)\n"
            f"assert r == {{'omzet_akhir': {prior + cur1 + cur2}, 'pajak_per_bulan': [{t1}, {t2}], 'total_pph': {t1 + t2}}}\n"
            f"r_bd = {fn}(0, [{cur1}], wajib_pajak_op=False)\n"
            f"assert r_bd['total_pph'] == {(cur1 * 5) // 1000}\n"
        )
        think = [
            "Dengan `omzet_awal`, kita perlu melacak posisi kumulatif sebelum dan sesudah tiap bulan agar porsi di atas Rp500 juta terhitung tepat.",
            "Rumus `max(0, kum - max(500_000_000, prev))` menangani transisi tepat ketika batas Rp500 juta dilewati.",
        ]
        steps = [
            "Perbarui nilai kumulatif tiap bulan sambil mencatat nilai `prev`.",
            "Hitung porsi kena pajak untuk OP maupun Badan lalu kalikan `0,5%`.",
        ]
        rubric = ["500_000_000", "pajak_per_bulan", fn]
        schema_seed = "ctx_tst_pp55_kum"

    resp = _fmt_py_resp(think, steps, code, f"Fungsi `{fn}` terverifikasi Python")
    return {
        "archetype": arch,
        "schema_seed": schema_seed,
        "entities": entities,
        "question": question,
        "gold_answer": fn,
        "rubric_keywords": rubric,
        "response": resp,
        "proof_spec": {
            "kind": "python_exec",
            "entry_name": fn,
            "gold_code": code,
            "test_code": test_code,
        },
    }


# ==============================================================================
# DOMAIN 2: fintech_qris_bi_snap (Python execution-verified)
# ==============================================================================

def build_fintech_qris_sample(split: str, idx: int, rng: random.Random) -> dict[str, Any]:
    merchant = rng.choice(SPLIT_MERCHANTS[split])
    city = rng.choice(SPLIT_CITIES[split])
    company = rng.choice(SPLIT_COMPANIES[split])

    if split == "train":
        archs = (
            "fin_trn_qris_crc16",
            "fin_trn_qris_tlv_parse",
            "fin_trn_bisnap_hmac256",
            "fin_trn_bisnap_sym_sig",
            "fin_trn_va_idempotency",
            "fin_trn_qris_mdr_fee",
        )
    elif split == "validation":
        archs = (
            "fin_val_qris_verify",
            "fin_val_snap_body_sig",
            "fin_val_va_state",
            "fin_val_idr_amount",
        )
    else:
        archs = (
            "fin_tst_emv_crc16",
            "fin_tst_tlv_decoder",
            "fin_tst_bisnap_auth_hmac256",
            "fin_tst_bisnap_symmetric_sign",
            "fin_tst_va_idempotent_engine",
            "fin_tst_qris_settlement_batch",
        )

    arch = archs[idx % len(archs)]
    entities = [merchant, city, company]

    # -------------------- TRAIN ARCHETYPES --------------------
    if arch == "fin_trn_qris_crc16":
        fn = "hitung_crc16_qris_trn"
        amt = str(rng.randint(15, 250) * 1000)
        question = (
            f"Implementasikan fungsi Python `{fn}(payload_dengan_6304: str) -> str` untuk gateway {merchant} ({city}).\n"
            f"Spesifikasi EMVCo QRIS: hitung CRC-16/CCITT-FALSE (polinomial `0x1021`, nilai awal `0xFFFF`, tanpa refleksi/XOR akhir) atas byte UTF-8 `payload_dengan_6304`, "
            f"lalu kembalikan string heksadesimal 4 karakter huruf kapital (contoh: `'A3F0'`)."
        )
        code = (
            f"def {fn}(payload_dengan_6304: str) -> str:\n"
            "    crc = 0xFFFF\n"
            "    for byte in payload_dengan_6304.encode('utf-8'):\n"
            "        crc ^= byte << 8\n"
            "        for _ in range(8):\n"
            "            if crc & 0x8000:\n"
            "                crc = ((crc << 1) ^ 0x1021) & 0xFFFF\n"
            "            else:\n"
            "                crc = (crc << 1) & 0xFFFF\n"
            "    return f'{crc:04X}'"
        )
        test_code = (
            f"assert {fn}('123456789') == '29B1'\n"
            f"p = f'0002010102125303360540{len(amt)}{amt}5802ID5904TOKO6004KOTA6304'\n"
            f"res = {fn}(p)\n"
            "assert len(res) == 4 and res == res.upper()\n"
        )
        think = [
            "Standar EMVCo QRIS menggunakan CRC-16/CCITT-FALSE dengan polinomial `0x1021` dan register awal `0xFFFF`.",
            "Format keluaran harus tepat 4 digit heksadesimal uppercase dengan padding nol di depan (`:04X`).",
        ]
        steps = [
            "Inisialisasi `crc = 0xFFFF` dan proses tiap byte input via XOR ke MSB.",
            "Geser 8 bit dengan XOR polinomial `0x1021` lalu format `:04X`.",
        ]
        rubric = ["0x1021", "0xFFFF", "04X", fn]
        schema_seed = "fin_trn_crc16"

    elif arch == "fin_trn_qris_tlv_parse":
        fn = "urai_tlv_qris_trn"
        mname = merchant[:14]
        cname = city[:10]
        question = (
            f"Buat fungsi `{fn}(qr_string: str) -> dict[str, str]` untuk membaca tag EMVCo TLV QRIS milik {merchant} di {city}.\n"
            f"Format TLV terdiri dari `tag` (2 karakter), `length` (2 digit desimal), dan `value` sepanjang `length`. "
            f"Urai seluruh string hingga selesai menjadi dict `{{tag: value}}`, dan lempar `ValueError` bila panjang terpotong atau format panjang bukan angka."
        )
        code = (
            f"def {fn}(qr_string: str) -> dict[str, str]:\n"
            "    out: dict[str, str] = {}\n"
            "    i = 0\n"
            "    n = len(qr_string)\n"
            "    while i < n:\n"
            "        if i + 4 > n:\n"
            "            raise ValueError('Header TLV tidak lengkap')\n"
            "        tag = qr_string[i : i + 2]\n"
            "        len_str = qr_string[i + 2 : i + 4]\n"
            "        if not len_str.isdigit():\n"
            "            raise ValueError('Panjang TLV tidak valid')\n"
            "        length = int(len_str)\n"
            "        val_end = i + 4 + length\n"
            "        if val_end > n:\n"
            "            raise ValueError('Nilai TLV terpotong')\n"
            "        out[tag] = qr_string[i + 4 : val_end]\n"
            "        i = val_end\n"
            "    return out"
        )
        tlv_sample = f"00020101021153033605802ID59{len(mname):02d}{mname}60{len(cname):02d}{cname}"
        test_code = (
            f"d = {fn}({tlv_sample!r})\n"
            f"assert d['00'] == '01' and d['53'] == '360' and d['59'] == {mname!r} and d['60'] == {cname!r}\n"
            "try:\n"
            f"    {fn}('0005AB')\n"
            "    raise AssertionError('Harus gagal')\n"
            "except ValueError:\n"
            "    pass\n"
        )
        think = [
            "Parser TLV EMVCo membaca 2 karakter ID tag dan 2 digit panjang nilai secara berurutan.",
            "Bila sisa string lebih pendek daripada yang dideklarasikan, kita wajib melempar `ValueError`.",
        ]
        steps = [
            "Iterasi indeks `i` dengan membaca `tag = qr[i:i+2]` dan `length = int(qr[i+2:i+4])`.",
            "Validasi batas panjang sebelum menyimpan `out[tag]` dan geser pointer `i`.",
        ]
        rubric = ["ValueError", "isdigit", fn]
        schema_seed = "fin_trn_tlv"

    elif arch == "fin_trn_bisnap_hmac256":
        fn = "buat_verif_hmac256_snap"
        cid = f"CID-{rng.randint(1000, 9999)}"
        question = (
            f"Pada integrasi BI-SNAP {company}, susun fungsi `{fn}(client_id: str, timestamp: str, secret: str, sig_terima: str) -> tuple[str, bool]`.\n"
            f"Bentuk pesan `f'{{client_id}}|{{timestamp}}'`, hitung `HMAC-SHA256` dengan `secret` lalu encode Base64 UTF-8 menjadi `sig_hitung`, "
            f"dan bandingkan dengan `sig_terima` memakai `hmac.compare_digest`."
        )
        code = (
            "import base64\nimport hashlib\nimport hmac\n\n"
            f"def {fn}(client_id: str, timestamp: str, secret: str, sig_terima: str) -> tuple[str, bool]:\n"
            "    msg = f'{client_id}|{timestamp}'.encode('utf-8')\n"
            "    digest = hmac.new(secret.encode('utf-8'), msg, hashlib.sha256).digest()\n"
            "    sig_hitung = base64.b64encode(digest).decode('ascii')\n"
            "    return sig_hitung, hmac.compare_digest(sig_hitung, sig_terima)"
        )
        test_code = (
            "import base64, hashlib, hmac\n"
            f"ts = '2026-04-15T10:00:00+07:00'\n"
            f"exp = base64.b64encode(hmac.new(b'rahasia123', f'{cid}|{{ts}}'.encode(), hashlib.sha256).digest()).decode()\n"
            f"s, ok = {fn}('{cid}', ts, 'rahasia123', exp)\n"
            "assert s == exp and ok is True\n"
            f"_, bad = {fn}('{cid}', ts, 'rahasia123', 'salah')\n"
            "assert bad is False\n"
        )
        think = [
            "Format string-to-sign `client_id|timestamp` ditandatangani dengan `HMAC-SHA256` lalu dikodekan Base64.",
            "Perbandingan tanda tangan wajib memakai `hmac.compare_digest` untuk mencegah timing attack.",
        ]
        steps = [
            "Hitung digest `hmac.new(..., hashlib.sha256).digest()` dan encode Base64.",
            "Kembalikan pasangan `(sig_hitung, hmac.compare_digest(sig_hitung, sig_terima))`.",
        ]
        rubric = ["compare_digest", "sha256", "b64encode", fn]
        schema_seed = "fin_trn_hmac256"

    elif arch == "fin_trn_bisnap_sym_sig":
        fn = "tandatangan_sym_bisnap"
        amt = f"{rng.randint(50, 300) * 1000}.00"
        question = (
            f"Bangun fungsi Python `{fn}(method: str, rel_url: str, access_token: str, body: dict | None, timestamp: str, client_secret: str) -> str` sesuai standar BI-SNAP {company}.\n"
            f"Minifikasi `body` (jika `None`/kosong pakai `''`, selainnya `json.dumps(body, separators=(',', ':'), ensure_ascii=False)`), "
            f"hitung lowercase hex SHA-256 dari body ter-minifikasi, bentuk `METHOD:rel_url:access_token:body_hash:timestamp`, "
            f"lalu tandatangani dengan `HMAC-SHA512` (`client_secret`) dan kembalikan hasil Base64."
        )
        code = (
            "import base64\nimport hashlib\nimport hmac\nimport json\n\n"
            f"def {fn}(method: str, rel_url: str, access_token: str, body: dict | None, timestamp: str, client_secret: str) -> str:\n"
            "    minified = '' if not body else json.dumps(body, separators=(',', ':'), ensure_ascii=False)\n"
            "    body_hash = hashlib.sha256(minified.encode('utf-8')).hexdigest().lower()\n"
            "    sts = f'{method.upper()}:{rel_url}:{access_token}:{body_hash}:{timestamp}'\n"
            "    raw_sig = hmac.new(client_secret.encode('utf-8'), sts.encode('utf-8'), hashlib.sha512).digest()\n"
            "    return base64.b64encode(raw_sig).decode('ascii')"
        )
        test_code = (
            "import base64, hashlib, hmac, json\n"
            f"b = {{'partnerServiceId': ' 08889', 'paidAmount': {{'value': '{amt}', 'currency': 'IDR'}}}}\n"
            "ts = '2026-04-15T11:20:00+07:00'\n"
            "mini = json.dumps(b, separators=(',', ':'), ensure_ascii=False)\n"
            "bh = hashlib.sha256(mini.encode()).hexdigest().lower()\n"
            "sts = f'POST:/api/v1.0/transfer-va/payment:tok123:{bh}:{ts}'\n"
            "exp = base64.b64encode(hmac.new(b'sec', sts.encode(), hashlib.sha512).digest()).decode()\n"
            f"assert {fn}('post', '/api/v1.0/transfer-va/payment', 'tok123', b, ts, 'sec') == exp\n"
            f"assert len({fn}('GET', '/api/v1.0/balance', 'tok123', None, ts, 'sec')) > 20\n"
        )
        think = [
            "BI-SNAP symmetric signature menggabungkan method uppercase, URL relatif, token akses, hash SHA-256 lowercase dari body minified, dan timestamp.",
            "String-to-sign kemudian ditandatangani dengan `HMAC-SHA512` dan dikodekan Base64.",
        ]
        steps = [
            "Minifikasi `body` tanpa spasi via `separators=(',', ':')` dan hitung SHA-256 lowercase.",
            "Rangkai `sts`, tandatangani dengan `hashlib.sha512`, dan kembalikan Base64.",
        ]
        rubric = ["sha512", "sha256", "separators", fn]
        schema_seed = "fin_trn_symsig"

    elif arch == "fin_trn_va_idempotency":
        fn = "proses_va_idempoten_trn"
        va_num = f"8801{rng.randint(10000000, 99999999)}"
        tagihan = rng.randint(50, 250) * 1000
        question = (
            f"Buat fungsi `{fn}(ledger_va: dict[str, dict], riwayat_ext: dict[str, dict], ext_id: str, va_no: str, nominal: int) -> dict` bagi sistem Virtual Account {company}.\n"
            f"Aturan: (1) Jika `ext_id` sudah ada di `riwayat_ext`: bila `(va_no, nominal)` sama, kembalikan `{{'code': '2002500', 'replay': True}}`; bila berbeda, kembalikan `{{'code': '4092500', 'replay': False}}`. "
            f"(2) Jika `va_no` tidak ditemukan di `ledger_va`, kembalikan `{{'code': '4042512', 'replay': False}}`. "
            f"(3) Jika VA sudah lunas (`paid=True`) atau `nominal != tagihan`, kembalikan `{{'code': '4042514', 'replay': False}}`. "
            f"(4) Selain itu tandai `paid=True`, simpan ke `riwayat_ext[ext_id]`, dan kembalikan `{{'code': '2002500', 'replay': False}}`."
        )
        code = (
            f"def {fn}(ledger_va: dict[str, dict], riwayat_ext: dict[str, dict], ext_id: str, va_no: str, nominal: int) -> dict:\n"
            "    if ext_id in riwayat_ext:\n"
            "        prev = riwayat_ext[ext_id]\n"
            "        if prev['va_no'] == va_no and prev['nominal'] == nominal:\n"
            "            return {'code': '2002500', 'replay': True}\n"
            "        return {'code': '4092500', 'replay': False}\n"
            "    if va_no not in ledger_va:\n"
            "        return {'code': '4042512', 'replay': False}\n"
            "    va = ledger_va[va_no]\n"
            "    if va.get('paid') or int(va['amount']) != int(nominal):\n"
            "        return {'code': '4042514', 'replay': False}\n"
            "    va['paid'] = True\n"
            "    riwayat_ext[ext_id] = {'va_no': va_no, 'nominal': int(nominal)}\n"
            "    return {'code': '2002500', 'replay': False}"
        )
        test_code = (
            f"led = {{'{va_num}': {{'amount': {tagihan}, 'paid': False}}}}\n"
            "hist = {}\n"
            f"assert {fn}(led, hist, 'EXT-1', '{va_num}', {tagihan}) == {{'code': '2002500', 'replay': False}}\n"
            f"assert {fn}(led, hist, 'EXT-1', '{va_num}', {tagihan}) == {{'code': '2002500', 'replay': True}}\n"
            f"assert {fn}(led, hist, 'EXT-1', '{va_num}', {tagihan + 1000}) == {{'code': '4092500', 'replay': False}}\n"
            f"assert {fn}(led, hist, 'EXT-2', '{va_num}', {tagihan}) == {{'code': '4042514', 'replay': False}}\n"
            f"assert {fn}(led, hist, 'EXT-3', '0000', {tagihan}) == {{'code': '4042512', 'replay': False}}\n"
        )
        think = [
            "Pemeriksaan `ext_id` harus mendahului pengecekan status lunas agar permintaan ulang (retry) mengembalikan sukses idempoten `2002500` bukan error sudah dibayar.",
            "Jika `ext_id` dipakai ulang dengan nominal atau nomor VA berbeda, sistem wajib menolak dengan konflik `4092500`.",
        ]
        steps = [
            "Periksa `riwayat_ext` lebih dulu untuk mendeteksi replay identik atau konflik parameter.",
            "Validasi keberadaan VA, kecocokan nominal, dan perbarui status `paid=True` saat sukses.",
        ]
        rubric = ["2002500", "4092500", "riwayat_ext", fn]
        schema_seed = "fin_trn_va"

    elif arch == "fin_trn_qris_mdr_fee":
        fn = "hitung_setelmen_qris_trn"
        t_small = rng.randint(150, 450) * 1000
        t_large = rng.randint(6, 12) * 100_000
        question = (
            f"Bangun fungsi `{fn}(transaksi: list[int], kategori: str = 'UMI') -> dict` untuk {merchant} di {city}.\n"
            f"Jika `kategori == 'UMI'`, nominal `<= 500_000` dikenai MDR 0 bps, nominal `> 500_000` dikenai 30 bps (`0,3%`). "
            f"Untuk `'REGULER'`, seluruh transaksi dikenai 70 bps (`0,7%`). Hitung total `mdr = sum((tx * bps) // 10_000 ...)` dan kembalikan "
            f"`{{'bruto': int, 'mdr': int, 'neto': int}}`."
        )
        code = (
            f"def {fn}(transaksi: list[int], kategori: str = 'UMI') -> dict:\n"
            "    bruto = sum(int(t) for t in transaksi)\n"
            "    mdr = 0\n"
            "    for t in transaksi:\n"
            "        tx = int(t)\n"
            "        if kategori.upper() == 'UMI':\n"
            "            bps = 0 if tx <= 500_000 else 30\n"
            "        else:\n"
            "            bps = 70\n"
            "        mdr += (tx * bps) // 10_000\n"
            "    return {'bruto': bruto, 'mdr': mdr, 'neto': bruto - mdr}"
        )
        m_umi = (t_large * 30) // 10_000
        m_reg = ((t_small * 70) // 10_000) + ((t_large * 70) // 10_000)
        test_code = (
            f"assert {fn}([{t_small}, {t_large}], 'UMI') == {{'bruto': {t_small + t_large}, 'mdr': {m_umi}, 'neto': {t_small + t_large - m_umi}}}\n"
            f"assert {fn}([{t_small}, {t_large}], 'REGULER') == {{'bruto': {t_small + t_large}, 'mdr': {m_reg}, 'neto': {t_small + t_large - m_reg}}}\n"
        )
        think = [
            "Aturan BI QRIS UMI membebaskan biaya MDR hingga Rp500.000 per transaksi dan mengenakan 0,3% untuk nilai di atasnya.",
            "Pakai basis poin integer (`bps / 10_000`) supaya tidak terjadi ketidaktepatan float.",
        ]
        steps = [
            "Tentukan `bps` per transaksi (0 atau 30 untuk UMI, 70 untuk Reguler).",
            "Akumulasi MDR dan kurangi dari total bruto.",
        ]
        rubric = ["500_000", "30", "70", fn]
        schema_seed = "fin_trn_mdr"

    # -------------------- VALIDATION ARCHETYPES --------------------
    elif arch == "fin_val_qris_verify":
        fn = "cek_keutuhan_qris_val"
        question = (
            f"Siapkan rutin validasi `{fn}(qr_payload: str) -> dict` bagi {merchant} ({city}).\n"
            f"Pastikan `qr_payload` memiliki minimal 8 karakter dengan marker `'6304'` pada posisi `-8:-4`. "
            f"Hitung ulang CRC-16 dengan polinomial `0x1021` (register awal `0xFFFF`, tanpa XOR akhir) pada `qr_payload[:-4]` lalu cocokkan terhadap `qr_payload[-4:].upper()`. "
            f"Kembalikan `{{'valid': bool, 'crc_hitung': str, 'crc_payload': str}}`."
        )
        code = (
            f"def {fn}(qr_payload: str) -> dict:\n"
            "    if len(qr_payload) < 8 or qr_payload[-8:-4] != '6304':\n"
            "        return {'valid': False, 'crc_hitung': '', 'crc_payload': ''}\n"
            "    crc = 0xFFFF\n"
            "    for b in qr_payload[:-4].encode('utf-8'):\n"
            "        crc ^= b << 8\n"
            "        for _ in range(8):\n"
            "            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else (crc << 1) & 0xFFFF\n"
            "    calc = f'{crc:04X}'\n"
            "    given = qr_payload[-4:].upper()\n"
            "    return {'valid': calc == given, 'crc_hitung': calc, 'crc_payload': given}"
        )
        test_code = (
            "base = '0002010102115802ID6304'\n"
            "crc = 0xFFFF\n"
            "for b in base.encode():\n"
            "    crc ^= b << 8\n"
            "    for _ in range(8): crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF\n"
            "good = base + f'{crc:04X}'\n"
            f"assert {fn}(good)['valid'] is True\n"
            f"assert {fn}(base + '0000')['valid'] is False\n"
        )
        think = [
            "Empat karakter sebelum CRC akhir pada payload QRIS wajib berupa tag checksum `6304`.",
            "Nilai CRC-16/CCITT-FALSE dihitung dari indeks awal sampai akhir `'6304'` lalu dicocokkan dengan 4 hex terakhir.",
        ]
        steps = [
            "Validasi keberadaan marker `'6304'` pada slice `[-8:-4]`.",
            "Hitung ulang CRC-16/CCITT-FALSE dan bandingkan terhadap `qr_payload[-4:].upper()`.",
        ]
        rubric = ["6304", "0x1021", "0xFFFF", fn]
        schema_seed = "fin_val_qris"

    elif arch == "fin_val_snap_body_sig":
        fn = "verifikasi_request_bisnap_val"
        question = (
            f"Implementasikan fungsi `{fn}(method: str, path: str, token: str, payload: dict, ts_iso: str, secret: str, header_sig: str) -> bool` untuk gateway {company}.\n"
            f"Gunakan `json.dumps(payload, separators=(',', ':'), ensure_ascii=False)`, SHA-256 hex lowercase, format `METHOD:path:token:hash:ts_iso`, "
            f"`HMAC-SHA512` Base64, dan bandingkan via `hmac.compare_digest`."
        )
        code = (
            "import base64\nimport hashlib\nimport hmac\nimport json\n\n"
            f"def {fn}(method: str, path: str, token: str, payload: dict, ts_iso: str, secret: str, header_sig: str) -> bool:\n"
            "    body_s = json.dumps(payload, separators=(',', ':'), ensure_ascii=False) if payload else ''\n"
            "    bhash = hashlib.sha256(body_s.encode('utf-8')).hexdigest().lower()\n"
            "    sts = f'{method.upper()}:{path}:{token}:{bhash}:{ts_iso}'\n"
            "    exp = base64.b64encode(hmac.new(secret.encode('utf-8'), sts.encode('utf-8'), hashlib.sha512).digest()).decode('ascii')\n"
            "    return hmac.compare_digest(exp, header_sig)"
        )
        test_code = (
            "import base64, hashlib, hmac, json\n"
            "p = {'trx': 'INV-99', 'amount': '50000.00'}\n"
            "bh = hashlib.sha256(json.dumps(p, separators=(',', ':')).encode()).hexdigest().lower()\n"
            "sts = f'POST:/v1/va/pay:T1:{bh}:2026-05-01T09:00:00+07:00'\n"
            "sig = base64.b64encode(hmac.new(b'kunci', sts.encode(), hashlib.sha512).digest()).decode()\n"
            f"assert {fn}('POST', '/v1/va/pay', 'T1', p, '2026-05-01T09:00:00+07:00', 'kunci', sig) is True\n"
            f"assert {fn}('POST', '/v1/va/pay', 'T1', p, '2026-05-01T09:00:00+07:00', 'kunci', 'bad') is False\n"
        )
        think = [
            "Verifikasi request BI-SNAP harus merekonstruksi string-to-sign persis termasuk minifikasi JSON dan `HMAC-SHA512` Base64.",
            "Gunakan `hmac.compare_digest` agar verifikasi aman terhadap serangan timing.",
        ]
        steps = [
            "Minifikasi `payload` dan hitung lowercase SHA-256.",
            "Hitung `HMAC-SHA512` Base64 atas `sts` dan periksa via `compare_digest`.",
        ]
        rubric = ["compare_digest", "sha512", fn]
        schema_seed = "fin_val_snap"

    elif arch == "fin_val_va_state":
        fn = "eksekusi_va_kedaluwarsa_val"
        question = (
            f"Buat fungsi `{fn}(va_db: dict[str, dict], kunci_idem: dict[str, dict], ext_key: str, va_id: str, nominal: int, now_ts: int) -> str` bagi {company}.\n"
            f"Jika `ext_key` tercatat di `kunci_idem`: kembalikan `'2002500'` bila `(va_id, nominal)` cocok, atau `'4092500'` bila beda. "
            f"Jika `va_id` tidak ada -> `'4042512'`. Jika `now_ts > va['exp_ts']` -> `'4042519'`. "
            f"Jika sudah `paid` atau `nominal != va['amount']` -> `'4042514'`. Jika valid, tandai lunas dan simpan ke `kunci_idem`, kembalikan `'2002500'`."
        )
        code = (
            f"def {fn}(va_db: dict[str, dict], kunci_idem: dict[str, dict], ext_key: str, va_id: str, nominal: int, now_ts: int) -> str:\n"
            "    if ext_key in kunci_idem:\n"
            "        rec = kunci_idem[ext_key]\n"
            "        return '2002500' if (rec['va_id'] == va_id and rec['nominal'] == nominal) else '4092500'\n"
            "    if va_id not in va_db:\n"
            "        return '4042512'\n"
            "    va = va_db[va_id]\n"
            "    if now_ts > int(va['exp_ts']):\n"
            "        return '4042519'\n"
            "    if va.get('paid') or int(va['amount']) != int(nominal):\n"
            "        return '4042514'\n"
            "    va['paid'] = True\n"
            "    kunci_idem[ext_key] = {'va_id': va_id, 'nominal': int(nominal)}\n"
            "    return '2002500'"
        )
        test_code = (
            "db = {'VA1': {'amount': 100000, 'exp_ts': 2000, 'paid': False}, 'VA2': {'amount': 50000, 'exp_ts': 100, 'paid': False}}\n"
            "idem = {}\n"
            f"assert {fn}(db, idem, 'K1', 'VA2', 50000, 1500) == '4042519'\n"
            f"assert {fn}(db, idem, 'K2', 'VA1', 100000, 1500) == '2002500'\n"
            f"assert {fn}(db, idem, 'K2', 'VA1', 100000, 1600) == '2002500'\n"
            f"assert {fn}(db, idem, 'K2', 'VA1', 90000, 1600) == '4092500'\n"
        )
        think = [
            "Pengecekan idempotensi `ext_key` wajib ditempatkan sebelum status kedaluwarsa atau status lunas agar replay konsisten.",
            "Bila belum pernah tercatat, cek keberadaan VA, masa berlaku `exp_ts`, dan kecocokan nominal.",
        ]
        steps = [
            "Tangani replay maupun konflik idempotensi berdasarkan `ext_key`.",
            "Verifikasi `exp_ts`, `paid`, dan nominal sebelum menandai lunas.",
        ]
        rubric = ["4092500", "4042519", "2002500", fn]
        schema_seed = "fin_val_va"

    elif arch == "fin_val_idr_amount":
        fn = "parse_nominal_bisnap_val"
        val_amt = rng.randint(25, 200) * 1000
        question = (
            f"Siapkan validator `{fn}(amount_obj: dict) -> int` untuk {merchant} ({city}).\n"
            f"Format amount BI-SNAP berbentuk `{{'value': '125000.00', 'currency': 'IDR'}}`. Validasi `currency == 'IDR'`, `value` memiliki tepat 2 angka desimal sen `'\\.00'` (pakai `Decimal`), "
            f"dan nilainya `> 0`. Kembalikan nilai integer Rupiah, atau lempar `ValueError` jika tidak sesuai."
        )
        code = (
            "from decimal import Decimal, InvalidOperation\nimport re\n\n"
            f"def {fn}(amount_obj: dict) -> int:\n"
            "    if not isinstance(amount_obj, dict) or amount_obj.get('currency') != 'IDR':\n"
            "        raise ValueError('Mata uang harus IDR')\n"
            "    val_str = str(amount_obj.get('value', ''))\n"
            "    if not re.match(r'^\\d+\\.00$', val_str):\n"
            "        raise ValueError('Format value BI-SNAP harus 2 desimal .00')\n"
            "    try:\n"
            "        dec = Decimal(val_str)\n"
            "    except InvalidOperation as exc:\n"
            "        raise ValueError('Nominal tidak valid') from exc\n"
            "    if dec <= 0:\n"
            "        raise ValueError('Nominal harus positif')\n"
            "    return int(dec)"
        )
        test_code = (
            f"assert {fn}({{'value': '{val_amt}.00', 'currency': 'IDR'}}) == {val_amt}\n"
            "for bad in ({'value': '0.00', 'currency': 'IDR'}, {'value': '1000', 'currency': 'IDR'}, {'value': '1000.00', 'currency': 'USD'}):\n"
            "    try:\n"
            f"        {fn}(bad)\n"
            "        raise AssertionError('Harus error')\n"
            "    except ValueError:\n"
            "        pass\n"
        )
        think = [
            "Standar nominal IDR BI-SNAP mewajibkan `currency='IDR'` dan string `value` bertitik desimal dua digit.",
            "Gunakan `Decimal` serta regex `^\\d+\\.00$` supaya konversi ke Rupiah integer bebas kesalahan format.",
        ]
        steps = [
            "Validasi `currency == 'IDR'` dan pola string 2 digit sen `.00`.",
            "Konversi lewat `Decimal`, pastikan positif, dan kembalikan integer.",
        ]
        rubric = ["Decimal", "IDR", "ValueError", fn]
        schema_seed = "fin_val_idr"

    # -------------------- TEST ARCHETYPES (UNSEEN) --------------------
    elif arch == "fin_tst_emv_crc16":
        fn = "bangun_qris_dinamis_emv"
        amt = rng.randint(20, 350) * 1000
        mname = merchant[:18]
        cname = city[:12]
        question = (
            f"Buat prosedur produksi `{fn}(merchant_name: str, city_name: str, nominal_idr: int, nmid: str = 'ID1020030040050') -> str` untuk {merchant} ({city}).\n"
            f"Susun TLV berurutan: `00='01'`, `01='12'` (dinamis), `26` berisi sub-TLV `00='ID.CO.QRIS.WWW'` dan `02=nmid`, `52='5499'`, `53='360'`, `54=str(nominal_idr)`, "
            f"`58='ID'`, `59=merchant_name[:25]`, `60=city_name[:15]`, akhiri dengan `'6304'` lalu lampirkan checksum CRC-16/CCITT-FALSE (`0x1021`, `0xFFFF`) 4 hex huruf kapital."
        )
        code = (
            "def _tlv(tag: str, val: str) -> str:\n"
            "    return f'{tag}{len(val):02d}{val}'\n\n"
            f"def {fn}(merchant_name: str, city_name: str, nominal_idr: int, nmid: str = 'ID1020030040050') -> str:\n"
            "    if nominal_idr <= 0:\n"
            "        raise ValueError('Nominal QRIS harus positif')\n"
            "    tag26 = _tlv('00', 'ID.CO.QRIS.WWW') + _tlv('02', nmid)\n"
            "    body = (\n"
            "        _tlv('00', '01')\n"
            "        + _tlv('01', '12')\n"
            "        + _tlv('26', tag26)\n"
            "        + _tlv('52', '5499')\n"
            "        + _tlv('53', '360')\n"
            "        + _tlv('54', str(int(nominal_idr)))\n"
            "        + _tlv('58', 'ID')\n"
            "        + _tlv('59', merchant_name[:25])\n"
            "        + _tlv('60', city_name[:15])\n"
            "        + '6304'\n"
            "    )\n"
            "    crc = 0xFFFF\n"
            "    for byte in body.encode('utf-8'):\n"
            "        crc ^= byte << 8\n"
            "        for _ in range(8):\n"
            "            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else (crc << 1) & 0xFFFF\n"
            "    return body + f'{crc:04X}'"
        )
        test_code = (
            f"qr = {fn}({mname!r}, {cname!r}, {amt})\n"
            "assert qr.startswith('000201010212') and 'ID.CO.QRIS.WWW' in qr\n"
            f"assert '54{len(str(amt)):02d}{amt}' in qr and qr[-8:-4] == '6304'\n"
            "crc = 0xFFFF\n"
            "for b in qr[:-4].encode('utf-8'):\n"
            "    crc ^= b << 8\n"
            "    for _ in range(8): crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF\n"
            "assert qr[-4:] == f'{crc:04X}'\n"
        )
        think = [
            "Payload QRIS dinamis EMVCo merangkai tag `00` hingga `60` dalam format `TAG+LEN+VAL`, termasuk sub-tag `26` untuk `ID.CO.QRIS.WWW`.",
            "Checksum CRC-16/CCITT-FALSE dihitung atas seluruh string termasuk `'6304'` dan ditempel di akhir.",
        ]
        steps = [
            "Rangkai tag 26 dari sub-tag `00` dan `02` lalu susun TLV lengkap beserta tag `54` nominal.",
            "Hitung CRC-16/CCITT-FALSE (`0x1021`, `0xFFFF`) dan gabungkan 4 digit hex kapital.",
        ]
        rubric = ["ID.CO.QRIS.WWW", "0x1021", "6304", fn]
        schema_seed = "fin_tst_emv_crc"

    elif arch == "fin_tst_tlv_decoder":
        fn = "decode_dan_verifikasi_qris"
        mname = merchant[:15]
        question = (
            f"Tuliskan rutin dekoder `{fn}(payload: str) -> dict` bagi terminal kasir {merchant} ({city}).\n"
            f"Validasi bahwa 4 karakter terakhir cocok dengan CRC-16/CCITT-FALSE (`0x1021`, `0xFFFF`) atas `payload[:-4]` dan tag `63` bernilai CRC tersebut. "
            f"Jika cocok, urai semua tag tingkat atas ke `tags` dan sub-tag dalam tag `'26'` (bila ada) ke `merchant_info`, lalu kembalikan `{{'crc_valid': True, 'tags': dict, 'merchant_info': dict}}`. "
            f"Jika CRC tidak cocok atau TLV rusak, kembalikan `{{'crc_valid': False, 'tags': {{}}, 'merchant_info': {{}}}}`."
        )
        code = (
            "def _parse_tlv(s: str) -> dict[str, str]:\n"
            "    res, i, n = {}, 0, len(s)\n"
            "    while i < n:\n"
            "        if i + 4 > n or not s[i + 2 : i + 4].isdigit():\n"
            "            raise ValueError('TLV rusak')\n"
            "        t, ln = s[i : i + 2], int(s[i + 2 : i + 4])\n"
            "        if i + 4 + ln > n:\n"
            "            raise ValueError('TLV terpotong')\n"
            "        res[t] = s[i + 4 : i + 4 + ln]\n"
            "        i += 4 + ln\n"
            "    return res\n\n"
            f"def {fn}(payload: str) -> dict:\n"
            "    if len(payload) < 8 or payload[-8:-4] != '6304':\n"
            "        return {'crc_valid': False, 'tags': {}, 'merchant_info': {}}\n"
            "    crc = 0xFFFF\n"
            "    for b in payload[:-4].encode('utf-8'):\n"
            "        crc ^= b << 8\n"
            "        for _ in range(8):\n"
            "            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else (crc << 1) & 0xFFFF\n"
            "    if f'{crc:04X}' != payload[-4:].upper():\n"
            "        return {'crc_valid': False, 'tags': {}, 'merchant_info': {}}\n"
            "    try:\n"
            "        tags = _parse_tlv(payload)\n"
            "        minfo = _parse_tlv(tags['26']) if '26' in tags else {}\n"
            "    except ValueError:\n"
            "        return {'crc_valid': False, 'tags': {}, 'merchant_info': {}}\n"
            "    return {'crc_valid': True, 'tags': tags, 'merchant_info': minfo}"
        )
        test_code = (
            f"t26 = '0014ID.CO.QRIS.WWW0206NM1234'\n"
            f"raw = f'00020126{{len(t26):02d}}{{t26}}53033605802ID59{len(mname):02d}{mname}6304'\n"
            "c = 0xFFFF\n"
            "for b in raw.encode():\n"
            "    c ^= b << 8\n"
            "    for _ in range(8): c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF\n"
            "good = raw + f'{c:04X}'\n"
            f"ok = {fn}(good)\n"
            f"assert ok['crc_valid'] is True and ok['tags']['59'] == {mname!r} and ok['merchant_info']['00'] == 'ID.CO.QRIS.WWW'\n"
            f"assert {fn}(raw + 'FFFF')['crc_valid'] is False\n"
        )
        think = [
            "Sebelum mempercayai data tag TLV, dekoder wajib menguji keutuhan CRC-16/CCITT-FALSE terlebih dahulu.",
            "Setelah CRC lolos, urai TLV utama lalu pecah sub-tag `'26'` dengan parser TLV yang sama.",
        ]
        steps = [
            "Verifikasi posisi `'6304'` dan kecocokan CRC-16 terhadap `payload[:-4]`.",
            "Urai tag tingkat atas serta sub-tag `26`, tangkap error bila format terpotong.",
        ]
        rubric = ["crc_valid", "merchant_info", "0x1021", fn]
        schema_seed = "fin_tst_tlv_dec"

    elif arch == "fin_tst_bisnap_auth_hmac256":
        fn = "cek_auth_bisnap_hmac256"
        cid = f"PARTNER-{rng.randint(100, 999)}"
        question = (
            f"Bangun fungsi autentikasi `{fn}(client_key: str, ts_wib: str, now_epoch: int, secret: str, sig_b64: str, max_drift_sec: int = 300) -> dict` untuk {company}.\n"
            f"Urai `ts_wib` ISO-8601 (`datetime.fromisoformat`), periksa selisih waktu `abs(now_epoch - int(dt.timestamp())) <= max_drift_sec`. "
            f"Hitung `HMAC-SHA256` dari `f'{{client_key}}|{{ts_wib}}'` memakai `secret` -> Base64, lalu verifikasi via `hmac.compare_digest`. "
            f"Kembalikan `{{'authenticated': bool, 'reason': 'OK' | 'TIMESTAMP_EXPIRED' | 'BAD_SIGNATURE'}}`."
        )
        code = (
            "import base64\nfrom datetime import datetime\nimport hashlib\nimport hmac\n\n"
            f"def {fn}(client_key: str, ts_wib: str, now_epoch: int, secret: str, sig_b64: str, max_drift_sec: int = 300) -> dict:\n"
            "    try:\n"
            "        dt = datetime.fromisoformat(ts_wib)\n"
            "    except ValueError:\n"
            "        return {'authenticated': False, 'reason': 'TIMESTAMP_EXPIRED'}\n"
            "    if dt.tzinfo is None or abs(int(now_epoch) - int(dt.timestamp())) > max_drift_sec:\n"
            "        return {'authenticated': False, 'reason': 'TIMESTAMP_EXPIRED'}\n"
            "    msg = f'{client_key}|{ts_wib}'.encode('utf-8')\n"
            "    expected = base64.b64encode(hmac.new(secret.encode('utf-8'), msg, hashlib.sha256).digest()).decode('ascii')\n"
            "    if not hmac.compare_digest(expected, sig_b64):\n"
            "        return {'authenticated': False, 'reason': 'BAD_SIGNATURE'}\n"
            "    return {'authenticated': True, 'reason': 'OK'}"
        )
        test_code = (
            "import base64, hashlib, hmac\nfrom datetime import datetime\n"
            "ts = '2026-07-01T12:00:00+07:00'\n"
            "ep = int(datetime.fromisoformat(ts).timestamp())\n"
            f"sig = base64.b64encode(hmac.new(b'topsec', f'{cid}|{{ts}}'.encode(), hashlib.sha256).digest()).decode()\n"
            f"assert {fn}('{cid}', ts, ep + 100, 'topsec', sig) == {{'authenticated': True, 'reason': 'OK'}}\n"
            f"assert {fn}('{cid}', ts, ep + 400, 'topsec', sig) == {{'authenticated': False, 'reason': 'TIMESTAMP_EXPIRED'}}\n"
            f"assert {fn}('{cid}', ts, ep + 10, 'topsec', 'wrong') == {{'authenticated': False, 'reason': 'BAD_SIGNATURE'}}\n"
        )
        think = [
            "Autentikasi BI-SNAP yang aman harus memeriksa jendela kesegaran timestamp (`max_drift_sec`) sebelum atau bersama verifikasi HMAC-SHA256.",
            "Gunakan `datetime.fromisoformat` berzona waktu (`tzinfo`) serta `hmac.compare_digest`.",
        ]
        steps = [
            "Parse timestamp ISO-8601 dan periksa apakah selisihnya masih dalam `max_drift_sec`.",
            "Hitung `HMAC-SHA256` Base64 dari `client_key|ts_wib` dan bandingkan secara constant-time.",
        ]
        rubric = ["fromisoformat", "compare_digest", "TIMESTAMP_EXPIRED", fn]
        schema_seed = "fin_tst_hmac256"

    elif arch == "fin_tst_bisnap_symmetric_sign":
        fn = "bangun_header_bisnap_sym"
        amt = f"{rng.randint(80, 500) * 1000}.00"
        question = (
            f"Susun fungsi `{fn}(http_method: str, relative_url: str, token: str, body_dict: dict | None, ts_iso: str, secret_key: str, partner_id: str, external_id: str) -> dict` bagi {company}.\n"
            f"Buat `X-SIGNATURE` mengikuti BI-SNAP: `SHA-256` lowercase atas `json.dumps(body_dict, separators=(',', ':'), ensure_ascii=False)` (atau `''` bila `None`), "
            f"gabungkan `METHOD:relative_url:token:body_hash:ts_iso`, lalu `HMAC-SHA512` Base64. "
            f"Kembalikan header dict berisi `'X-TIMESTAMP'`, `'X-SIGNATURE'`, `'X-PARTNER-ID'`, dan `'X-EXTERNAL-ID'`."
        )
        code = (
            "import base64\nimport hashlib\nimport hmac\nimport json\n\n"
            f"def {fn}(http_method: str, relative_url: str, token: str, body_dict: dict | None, ts_iso: str, secret_key: str, partner_id: str, external_id: str) -> dict:\n"
            "    body_str = '' if body_dict is None else json.dumps(body_dict, separators=(',', ':'), ensure_ascii=False)\n"
            "    body_hex = hashlib.sha256(body_str.encode('utf-8')).hexdigest().lower()\n"
            "    sts = f'{http_method.upper()}:{relative_url}:{token}:{body_hex}:{ts_iso}'\n"
            "    sig = base64.b64encode(hmac.new(secret_key.encode('utf-8'), sts.encode('utf-8'), hashlib.sha512).digest()).decode('ascii')\n"
            "    return {\n"
            "        'X-TIMESTAMP': ts_iso,\n"
            "        'X-SIGNATURE': sig,\n"
            "        'X-PARTNER-ID': partner_id,\n"
            "        'X-EXTERNAL-ID': external_id,\n"
            "    }"
        )
        test_code = (
            "import base64, hashlib, hmac, json\n"
            f"bd = {{'trxId': 'TX99', 'amount': {{'value': '{amt}', 'currency': 'IDR'}}}}\n"
            "ts = '2026-07-10T08:00:00+07:00'\n"
            f"hdr = {fn}('POST', '/snap/v1.0/qr/qr-mpm-generate', 'tok', bd, ts, 'sec99', 'P01', 'EXT99')\n"
            "bh = hashlib.sha256(json.dumps(bd, separators=(',', ':')).encode()).hexdigest().lower()\n"
            "exp_sts = f'POST:/snap/v1.0/qr/qr-mpm-generate:tok:{bh}:{ts}'\n"
            "exp_sig = base64.b64encode(hmac.new(b'sec99', exp_sts.encode(), hashlib.sha512).digest()).decode()\n"
            "assert hdr['X-SIGNATURE'] == exp_sig and hdr['X-EXTERNAL-ID'] == 'EXT99'\n"
        )
        think = [
            "Header BI-SNAP mengandalkan `X-SIGNATURE` dari digest SHA-256 lowercase body ter-minifikasi dan `HMAC-SHA512`.",
            "Pastikan `X-TIMESTAMP`, `X-PARTNER-ID`, dan `X-EXTERNAL-ID` terpasang lengkap.",
        ]
        steps = [
            "Minifikasi `body_dict` tanpa spasi lalu hitung SHA-256 hex lowercase.",
            "Rangkai string-to-sign, tandatangani `HMAC-SHA512` Base64, dan kembalikan dict header.",
        ]
        rubric = ["X-SIGNATURE", "sha512", "X-EXTERNAL-ID", fn]
        schema_seed = "fin_tst_sym"

    elif arch == "fin_tst_va_idempotent_engine":
        fn = "proses_pembayaran_va_snap"
        va_id = f"7001{rng.randint(10000000, 99999999)}"
        nom = rng.randint(120, 480) * 1000
        question = (
            f"Implementasikan mesin transaksi Virtual Account `{fn}(va_store: dict[str, dict], idem_store: dict[str, dict], external_id: str, va_number: str, amount_idr: int, epoch_now: int) -> dict` bagi {company}.\n"
            f"Aturan respons: (a) Jika `external_id` ada di `idem_store`: cocok `(va_number, amount_idr)` -> kembalikan salinan respons tersimpan dengan `'idempotent_replay': True`; berbeda -> `{{'http_status': 409, 'responseCode': '4092500', 'idempotent_replay': False}}`. "
            f"(b) Jika `va_number` tidak ada -> status `404`, `'4042512'`. (c) Jika `epoch_now > va['expires_at']` -> status `404`, `'4042519'`. "
            f"(d) Jika `va['status'] == 'PAID'` atau `amount_idr != va['expected_amount']` -> status `404`, `'4042514'`. "
            f"(e) Jika valid: ubah `va['status'] = 'PAID'`, simpan di `idem_store`, kembalikan `{{'http_status': 200, 'responseCode': '2002500', 'idempotent_replay': False}}`."
        )
        code = (
            f"def {fn}(va_store: dict[str, dict], idem_store: dict[str, dict], external_id: str, va_number: str, amount_idr: int, epoch_now: int) -> dict:\n"
            "    if external_id in idem_store:\n"
            "        rec = idem_store[external_id]\n"
            "        if rec['va_number'] == va_number and rec['amount_idr'] == int(amount_idr):\n"
            "            return {'http_status': 200, 'responseCode': '2002500', 'idempotent_replay': True}\n"
            "        return {'http_status': 409, 'responseCode': '4092500', 'idempotent_replay': False}\n"
            "    if va_number not in va_store:\n"
            "        return {'http_status': 404, 'responseCode': '4042512', 'idempotent_replay': False}\n"
            "    va = va_store[va_number]\n"
            "    if int(epoch_now) > int(va['expires_at']):\n"
            "        return {'http_status': 404, 'responseCode': '4042519', 'idempotent_replay': False}\n"
            "    if va.get('status') == 'PAID' or int(va['expected_amount']) != int(amount_idr):\n"
            "        return {'http_status': 404, 'responseCode': '4042514', 'idempotent_replay': False}\n"
            "    va['status'] = 'PAID'\n"
            "    idem_store[external_id] = {'va_number': va_number, 'amount_idr': int(amount_idr)}\n"
            "    return {'http_status': 200, 'responseCode': '2002500', 'idempotent_replay': False}"
        )
        test_code = (
            f"vs = {{'{va_id}': {{'expected_amount': {nom}, 'expires_at': 5000, 'status': 'UNPAID'}}}}\n"
            "ims = {}\n"
            f"r1 = {fn}(vs, ims, 'E-10', '{va_id}', {nom}, 1000)\n"
            "assert r1 == {'http_status': 200, 'responseCode': '2002500', 'idempotent_replay': False} and vs['" + va_id + "']['status'] == 'PAID'\n"
            f"assert {fn}(vs, ims, 'E-10', '{va_id}', {nom}, 1100) == {{'http_status': 200, 'responseCode': '2002500', 'idempotent_replay': True}}\n"
            f"assert {fn}(vs, ims, 'E-10', '{va_id}', {nom + 500}, 1100)['http_status'] == 409\n"
            f"assert {fn}(vs, ims, 'E-11', '{va_id}', {nom}, 1100)['responseCode'] == '4042514'\n"
            f"assert {fn}(vs, ims, 'E-12', '99999', {nom}, 1100)['responseCode'] == '4042512'\n"
        )
        think = [
            "Idempotensi pembayaran VA harus menjamin mutasi hanya terjadi satu kali per transaksi meski network melakukan retry dengan `external_id` yang sama.",
            "Perubahan payload pada `external_id` yang telah terpakai harus ditolak dengan HTTP 409 (`4092500`).",
        ]
        steps = [
            "Periksa `idem_store` lebih dulu untuk menangani replay `2002500` maupun konflik `4092500`.",
            "Cek keberadaan VA, kedaluwarsa, status `PAID`, dan nominal sebelum melunaskan VA.",
        ]
        rubric = ["4092500", "2002500", "idempotent_replay", fn]
        schema_seed = "fin_tst_va"

    else:  # fin_tst_qris_settlement_batch
        fn = "hitung_batch_setelmen_qris"
        x1 = rng.randint(100, 480) * 1000
        x2 = rng.randint(600, 950) * 1000
        x3 = rng.randint(200, 500) * 1000
        question = (
            f"Tuliskan prosedur Python `{fn}(batch_trx: list[dict]) -> dict` bagi rekonsiliasi harian {merchant} ({city}).\n"
            f"Setiap dict memuat `'tier'` (`'UMI'` atau `'REGULER'`) dan `'nominal'` (int). Aturan BI QRIS: nominal UMI maksimal Rp500.000 bebas biaya (0 bps), di atas `500_000` bertarif `0,3%` (30 basis poin), "
            f"sedangkan kategori `'REGULER'` bertarif `0,7%` (70 basis poin). Kalkulasi `potongan_mdr = (nominal * bps) // 10_000` per item, lalu kembalikan "
            f"`{{'total_bruto': int, 'total_mdr': int, 'dana_cair': int}}`."
        )
        code = (
            f"def {fn}(batch_trx: list[dict]) -> dict:\n"
            "    tot_bruto = tot_mdr = 0\n"
            "    for trx in batch_trx:\n"
            "        nom = int(trx['nominal'])\n"
            "        tier = str(trx['tier']).upper()\n"
            "        if tier == 'UMI':\n"
            "            bps = 0 if nom <= 500_000 else 30\n"
            "        else:\n"
            "            bps = 70\n"
            "        tot_bruto += nom\n"
            "        tot_mdr += (nom * bps) // 10_000\n"
            "    return {'total_bruto': tot_bruto, 'total_mdr': tot_mdr, 'dana_cair': tot_bruto - tot_mdr}"
        )
        mdr_exp = ((x2 * 30) // 10_000) + ((x3 * 70) // 10_000)
        tot_b = x1 + x2 + x3
        test_code = (
            f"res = {fn}([{{'tier': 'UMI', 'nominal': {x1}}}, {{'tier': 'UMI', 'nominal': {x2}}}, {{'tier': 'REGULER', 'nominal': {x3}}}])\n"
            f"assert res == {{'total_bruto': {tot_b}, 'total_mdr': {mdr_exp}, 'dana_cair': {tot_b - mdr_exp}}}\n"
        )
        think = [
            "Setiap transaksi pada batch harus dinilai terpisah berdasarkan tier merchant (`UMI` vs `REGULER`) dan ambang batas Rp500.000.",
            "Dengan perhitungan integer basis poin, hasil setelmen bersih bebas dari galat pembulatan biner.",
        ]
        steps = [
            "Pilih basis poin `0`, `30`, atau `70` sesuai tier dan nominal transaksi.",
            "Akumulasi total bruto dan MDR lalu hitung `dana_cair = total_bruto - total_mdr`.",
        ]
        rubric = ["dana_cair", "500_000", "30", fn]
        schema_seed = "fin_tst_setel"

    resp = _fmt_py_resp(think, steps, code, f"Fungsi `{fn}` terverifikasi Python")
    return {
        "archetype": arch,
        "schema_seed": schema_seed,
        "entities": entities,
        "question": question,
        "gold_answer": fn,
        "rubric_keywords": rubric,
        "response": resp,
        "proof_spec": {
            "kind": "python_exec",
            "entry_name": fn,
            "gold_code": code,
            "test_code": test_code,
        },
    }
