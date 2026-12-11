"""Clean-room builders for Domain 3 (bpjs_satusehat_fhir) and Domain 4 (sql_analytics_id)."""

from __future__ import annotations

import json
import random
from typing import Any

from .contexts import (
    SPLIT_CITIES,
    SPLIT_COMPANIES,
    SPLIT_FASKES,
    SPLIT_ICD10,
    SPLIT_ITEMS,
    SPLIT_MERCHANTS,
    SPLIT_PEOPLE,
)
from .verifier import execute_sqlite_temp_db


def _fmt_json_resp(think_lines: list[str], steps: list[str], payload_obj: dict[str, Any], final_ans: str) -> str:
    think = "\n".join(think_lines)
    penj = "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))
    jtxt = json.dumps(payload_obj, indent=2, ensure_ascii=False)
    return f"<think>\n{think}\n</think>\n\nPenjelasan:\n{penj}\n\n```json\n{jtxt}\n```\n\nJawaban Akhir: {final_ans}"


def _fmt_py_resp(think_lines: list[str], steps: list[str], code: str, final_ans: str) -> str:
    think = "\n".join(think_lines)
    penj = "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))
    return f"<think>\n{think}\n</think>\n\nPenjelasan:\n{penj}\n\n```python\n{code.strip()}\n```\n\nJawaban Akhir: {final_ans}"


def _fmt_sql_resp(think_lines: list[str], steps: list[str], sql: str) -> str:
    think = "\n".join(think_lines)
    penj = "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))
    return f"<think>\n{think}\n</think>\n\nPenjelasan:\n{penj}\n\n```sql\n{sql}\n```\n\nJawaban Akhir: {sql}"


# ==============================================================================
# DOMAIN 3: bpjs_satusehat_fhir (JSON schema & Python execution-verified)
# ==============================================================================

def build_bpjs_satusehat_sample(split: str, idx: int, rng: random.Random) -> dict[str, Any]:
    person = rng.choice(SPLIT_PEOPLE[split])
    faskes = rng.choice(SPLIT_FASKES[split])
    city = rng.choice(SPLIT_CITIES[split])
    icd_code, icd_disp = rng.choice(SPLIT_ICD10[split])

    if split == "train":
        archs = (
            "hlt_trn_fhir_patient_json",
            "hlt_trn_fhir_condition_json",
            "hlt_trn_bpjs_sep_json",
            "hlt_trn_nik_parser_py",
            "hlt_trn_bpjs_sig_py",
            "hlt_trn_fhir_val_py",
        )
    elif split == "validation":
        archs = (
            "hlt_val_fhir_encounter_json",
            "hlt_val_bpjs_pcare_json",
            "hlt_val_nik_bpjs_check_py",
            "hlt_val_fhir_condition_check_py",
        )
    else:
        archs = (
            "hlt_tst_fhir_patient_r4_json",
            "hlt_tst_fhir_encounter_cond_json",
            "hlt_tst_bpjs_vclaim_sep_json",
            "hlt_tst_nik_ihs_validator_py",
            "hlt_tst_bpjs_auth_headers_py",
            "hlt_tst_satusehat_bundle_val_py",
        )

    arch = archs[idx % len(archs)]
    entities = [person, faskes, city, icd_code, icd_disp]

    def _rand_nik(female: bool = False) -> tuple[str, str, str]:
        prov = rng.randint(11, 73)
        kota = rng.randint(1, 79)
        kec = rng.randint(1, 20)
        day = rng.randint(1, 28)
        mon = rng.randint(1, 12)
        yr = rng.randint(75, 99)
        seq = rng.randint(1, 999)
        dd_code = day + 40 if female else day
        nik = f"{prov:02d}{kota:02d}{kec:02d}{dd_code:02d}{mon:02d}{yr:02d}{seq:04d}"
        bdate = f"19{yr:02d}-{mon:02d}-{day:02d}"
        return nik, bdate, ("female" if female else "male")

    # -------------------- JSON SCHEMA PAYLOAD TASKS --------------------
    if arch in ("hlt_trn_fhir_patient_json", "hlt_tst_fhir_patient_r4_json"):
        female = bool(idx % 2)
        nik, bdate, gender = _rand_nik(female=female)
        ihs = f"P{rng.randint(10000000000, 99999999999)}"
        if split == "train":
            question = (
                f"Rancang payload JSON FHIR R4 `Patient` SATUSEHAT untuk pendaftaran di {faskes} ({city}).\n"
                f"Data pasien: nama `'{person}'`, NIK `'{nik}'`, IHS `'{ihs}'`, gender `'{gender}'`, `birthDate` `'{bdate}'`. "
                f"Sertakan identifier resmi Kemkes (`https://fhir.kemkes.go.id/id/nik` dan `https://fhir.kemkes.go.id/id/ihs-number`), `name`, `gender`, `birthDate`, dan `address` bernegara `'ID'`."
            )
            schema_seed = "hlt_trn_pat"
            final_lbl = f"Patient SATUSEHAT {ihs}"
        else:
            question = (
                f"Bangun objek JSON FHIR R4 `Patient` siap kirim ke API SATUSEHAT bagi pasien {faskes} ({city}).\n"
                f"Detail pasien: nama resmi `'{person}'`, NIK `'{nik}'`, nomor IHS `'{ihs}'`, jenis kelamin FHIR `'{gender}'`, tanggal lahir `'{bdate}'`, alamat kota `'{city}'` (`country='ID'`). "
                f"Wajib memakai `active: true` serta kedua sistem pengenal resmi Kemenkes pada domain `fhir.kemkes.go.id` (yakni `/id/nik` dan `/id/ihs-number`)."
            )
            schema_seed = "hlt_tst_pat"
            final_lbl = f"FHIR Patient {nik}"

        payload = {
            "resourceType": "Patient",
            "active": True,
            "identifier": [
                {"use": "official", "system": "https://fhir.kemkes.go.id/id/nik", "value": nik},
                {"use": "official", "system": "https://fhir.kemkes.go.id/id/ihs-number", "value": ihs},
            ],
            "name": [{"use": "official", "text": person}],
            "gender": gender,
            "birthDate": bdate,
            "address": [{"use": "home", "city": city, "country": "ID"}],
        }
        think = [
            "SATUSEHAT FHIR R4 mewajibkan resource `Patient` mencantumkan system URL Kemenkes `https://fhir.kemkes.go.id/id/nik` dan `https://fhir.kemkes.go.id/id/ihs-number`.",
            "Lengkapi `name`, `gender`, `birthDate` ISO YYYY-MM-DD, serta alamat bertanda negara `'ID'`.",
        ]
        steps = [
            "Isi `resourceType='Patient'` dengan daftar `identifier` NIK dan IHS Kemenkes.",
            "Tambahkan `name`, `gender`, `birthDate`, dan `address` berkode negara `'ID'`.",
        ]
        resp = _fmt_json_resp(think, steps, payload, final_lbl)
        return {
            "archetype": arch,
            "schema_seed": schema_seed,
            "entities": entities,
            "question": question,
            "gold_answer": final_lbl,
            "rubric_keywords": ["Patient", "fhir.kemkes.go.id/id/nik", "ihs-number"],
            "response": resp,
            "proof_spec": {
                "kind": "json_schema",
                "gold_json": json.dumps(payload, ensure_ascii=False),
                "exact": {
                    "resourceType": "Patient",
                    "gender": gender,
                    "birthDate": bdate,
                },
                "list_contains": [
                    {"path": "identifier", "match": {"system": "https://fhir.kemkes.go.id/id/nik", "value": nik}},
                    {"path": "identifier", "match": {"system": "https://fhir.kemkes.go.id/id/ihs-number", "value": ihs}},
                    {"path": "address", "match": {"country": "ID"}},
                ],
                "min_len": {"name": 1},
            },
        }

    if arch in ("hlt_trn_fhir_condition_json", "hlt_tst_fhir_encounter_cond_json"):
        ihs = f"P{rng.randint(10000000000, 99999999999)}"
        enc_id = f"enc-{rng.randint(100000, 999999)}"
        if split == "train":
            question = (
                f"Susun JSON FHIR R4 `Condition` SATUSEHAT untuk diagnosis pasien `{ihs}` di {faskes} ({city}) pada kunjungan `Encounter/{enc_id}`.\n"
                f"Kode ICD-10: `'{icd_code}'` (`'{icd_disp}'`), status klinis `'active'`, sistem `http://hl7.org/fhir/sid/icd-10`."
            )
            schema_seed = "hlt_trn_cond"
            final_lbl = f"Condition {icd_code}"
        else:
            question = (
                f"Buat dokumen JSON FHIR R4 `Condition` SATUSEHAT bagi pasien `Patient/{ihs}` di {faskes} ({city}) terkait `Encounter/{enc_id}`.\n"
                f"Gunakan `clinicalStatus` kode `'active'` (`http://terminology.hl7.org/CodeSystem/condition-clinical`), "
                f"sistem standar ICD-10 FHIR (path `sid/icd-10` di `hl7.org`) berkode `'{icd_code}'` (`display='{icd_disp}'`), dan referensi `subject` serta `encounter`."
            )
            schema_seed = "hlt_tst_cond"
            final_lbl = f"FHIR Condition {icd_code}"

        payload = {
            "resourceType": "Condition",
            "clinicalStatus": {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/condition-clinical",
                        "code": "active",
                        "display": "Active",
                    }
                ]
            },
            "code": {
                "coding": [
                    {
                        "system": "http://hl7.org/fhir/sid/icd-10",
                        "code": icd_code,
                        "display": icd_disp,
                    }
                ]
            },
            "subject": {"reference": f"Patient/{ihs}", "display": person},
            "encounter": {"reference": f"Encounter/{enc_id}"},
        }
        think = [
            "Resource `Condition` SATUSEHAT membutuhkan coding ICD-10 resmi `http://hl7.org/fhir/sid/icd-10` serta `clinicalStatus` `'active'`.",
            "Hubungkan ke `Patient/{ihs}` dan `Encounter/{enc_id}` lewat properti `reference`.",
        ]
        steps = [
            "Isi `clinicalStatus` (`active`) dan `code.coding` dengan ICD-10.",
            "Pasang `subject.reference` dan `encounter.reference`.",
        ]
        resp = _fmt_json_resp(think, steps, payload, final_lbl)
        return {
            "archetype": arch,
            "schema_seed": schema_seed,
            "entities": entities,
            "question": question,
            "gold_answer": final_lbl,
            "rubric_keywords": ["Condition", "icd-10", icd_code],
            "response": resp,
            "proof_spec": {
                "kind": "json_schema",
                "gold_json": json.dumps(payload, ensure_ascii=False),
                "exact": {
                    "resourceType": "Condition",
                    "subject.reference": f"Patient/{ihs}",
                    "encounter.reference": f"Encounter/{enc_id}",
                },
                "list_contains": [
                    {"path": "code.coding", "match": {"system": "http://hl7.org/fhir/sid/icd-10", "code": icd_code}},
                    {"path": "clinicalStatus.coding", "match": {"code": "active"}},
                ],
            },
        }

    if arch == "hlt_val_fhir_encounter_json":
        ihs = f"P{rng.randint(10000000000, 99999999999)}"
        org_id = f"ORG-{rng.randint(1000, 9999)}"
        tgl = f"2026-05-{rng.randint(10, 28):02d}T09:30:00+07:00"
        question = (
            f"Siapkan JSON FHIR R4 `Encounter` SATUSEHAT untuk kunjungan rawat jalan pasien `Patient/{ihs}` ({person}) di `Organization/{org_id}` ({faskes}, {city}).\n"
            f"Tetapkan `status='arrived'`, `class` berkode `'AMB'` (`http://terminology.hl7.org/CodeSystem/v3-ActCode`), dan `period.start='{tgl}'`."
        )
        payload = {
            "resourceType": "Encounter",
            "status": "arrived",
            "class": {
                "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                "code": "AMB",
                "display": "ambulatory",
            },
            "subject": {"reference": f"Patient/{ihs}", "display": person},
            "serviceProvider": {"reference": f"Organization/{org_id}", "display": faskes},
            "period": {"start": tgl},
        }
        think = [
            "Kunjungan rawat jalan SATUSEHAT memakai `Encounter` berstatus `'arrived'` dan class `'AMB'` dari sistem v3-ActCode.",
            "Sertakan `subject`, `serviceProvider`, dan timestamp WIB `+07:00` di `period.start`.",
        ]
        steps = [
            "Konfigurasi `resourceType='Encounter'`, `status='arrived'`, dan `class.code='AMB'`.",
            "Isi referensi pasien, organisasi faskes, serta waktu mulai kunjungan.",
        ]
        final_lbl = f"Encounter {org_id}"
        return {
            "archetype": arch,
            "schema_seed": "hlt_val_enc",
            "entities": entities,
            "question": question,
            "gold_answer": final_lbl,
            "rubric_keywords": ["Encounter", "AMB", "v3-ActCode"],
            "response": _fmt_json_resp(think, steps, payload, final_lbl),
            "proof_spec": {
                "kind": "json_schema",
                "gold_json": json.dumps(payload, ensure_ascii=False),
                "exact": {
                    "resourceType": "Encounter",
                    "status": "arrived",
                    "class.code": "AMB",
                    "subject.reference": f"Patient/{ihs}",
                    "serviceProvider.reference": f"Organization/{org_id}",
                    "period.start": tgl,
                },
            },
        }

    if arch in ("hlt_trn_bpjs_sep_json", "hlt_tst_bpjs_vclaim_sep_json"):
        no_kartu = f"000{rng.randint(1000000000, 9999999999)}"
        ppk = f"{rng.randint(1000, 9999)}R{rng.randint(100, 999)}"
        tgl_sep = f"2026-04-{rng.randint(10, 28):02d}" if split == "train" else f"2026-08-{rng.randint(10, 28):02d}"
        poli = rng.choice(["INT", "ANA", "BED", "SAR"])
        if split == "train":
            question = (
                f"Buat payload JSON BPJS VClaim `request.t_sep` untuk {faskes} ({city}).\n"
                f"Data: `noKartu='{no_kartu}'` (13 digit), `tglSep='{tgl_sep}'`, `ppkPelayanan='{ppk}'`, `jnsPelayanan='2'` (rawat jalan), "
                f"`klsRawatHak='3'`, `diagAwal='{icd_code}'`, `poli.tujuan='{poli}'`, `noTelp='081234567890'`."
            )
            schema_seed = "hlt_trn_sep"
            final_lbl = f"SEP {no_kartu}"
        else:
            question = (
                f"Bangun objek `t_sep` VClaim (dibungkus kunci `request`) untuk penerbitan SEP di {faskes} ({city}).\n"
                f"Nilai field: kartu peserta 13 angka `noKartu='{no_kartu}'`, tanggal `tglSep='{tgl_sep}'`, faskes `ppkPelayanan='{ppk}'`, `jnsPelayanan='2'`, "
                f"`klsRawat.klsRawatHak='3'`, `diagAwal='{icd_code}'`, `poli.tujuan='{poli}'`, `jaminan.lakaLantas='0'`, dan `noTelp='081298765432'`."
            )
            schema_seed = "hlt_tst_sep"
            final_lbl = f"VClaim SEP {ppk}"

        payload = {
            "request": {
                "t_sep": {
                    "noKartu": no_kartu,
                    "tglSep": tgl_sep,
                    "ppkPelayanan": ppk,
                    "jnsPelayanan": "2",
                    "klsRawat": {"klsRawatHak": "3"},
                    "diagAwal": icd_code,
                    "poli": {"tujuan": poli, "eksekutif": "0"},
                    "jaminan": {"lakaLantas": "0"},
                    "noTelp": "081234567890" if split == "train" else "081298765432",
                }
            }
        }
        think = [
            "Skema VClaim SEP menempatkan objek `t_sep` di dalam kunci terluar `request` dengan `noKartu` 13 digit.",
            "Sertakan sub-objek `klsRawat`, `poli`, `jaminan`, serta diagnosa ICD-10 awal.",
        ]
        steps = [
            "Bungkus struktur `request.t_sep` lengkap beserta tanggal SEP dan PPK pelayanan.",
            "Pastikan `diagAwal`, `klsRawat.klsRawatHak`, dan `poli.tujuan` terisi persis.",
        ]
        return {
            "archetype": arch,
            "schema_seed": schema_seed,
            "entities": entities,
            "question": question,
            "gold_answer": final_lbl,
            "rubric_keywords": ["t_sep", "noKartu", icd_code],
            "response": _fmt_json_resp(think, steps, payload, final_lbl),
            "proof_spec": {
                "kind": "json_schema",
                "gold_json": json.dumps(payload, ensure_ascii=False),
                "exact": {
                    "request.t_sep.noKartu": no_kartu,
                    "request.t_sep.tglSep": tgl_sep,
                    "request.t_sep.ppkPelayanan": ppk,
                    "request.t_sep.jnsPelayanan": "2",
                    "request.t_sep.klsRawat.klsRawatHak": "3",
                    "request.t_sep.diagAwal": icd_code,
                    "request.t_sep.poli.tujuan": poli,
                },
                "regex": {"request.t_sep.noKartu": r"^\d{13}$"},
            },
        }

    if arch == "hlt_val_bpjs_pcare_json":
        no_kartu = f"000{rng.randint(1000000000, 9999999999)}"
        ppk = f"0112{rng.randint(1000, 9999)}"
        tgl = f"{rng.randint(10, 28):02d}-05-2026"
        question = (
            f"Siapkan payload JSON pendaftaran kunjungan BPJS PCare FKTP di {faskes} ({city}).\n"
            f"Isi: `kdProviderPeserta='{ppk}'`, `tglDaftar='{tgl}'` (DD-MM-YYYY), `noKartu='{no_kartu}'`, `kdPoli='001'`, `kunjSakit=True`, `kdTkp='10'`."
        )
        payload = {
            "kdProviderPeserta": ppk,
            "tglDaftar": tgl,
            "noKartu": no_kartu,
            "kdPoli": "001",
            "keluhan": f"Konsultasi pasien {icd_code}",
            "kunjSakit": True,
            "kdTkp": "10",
        }
        think = [
            "Endpoint pendaftaran BPJS PCare memakai format tanggal `DD-MM-YYYY` dan tipe boolean `kunjSakit`.",
            "Nomor kartu peserta wajib tepat 13 digit disertai `kdProviderPeserta`, `kdPoli`, dan `kdTkp`.",
        ]
        steps = [
            "Isi parameter registrasi PCare dengan format `tglDaftar` `DD-MM-YYYY`.",
            "Tetapkan `kunjSakit: true` dan `kdTkp: '10'` (RJTP).",
        ]
        final_lbl = f"PCare {no_kartu}"
        return {
            "archetype": arch,
            "schema_seed": "hlt_val_pcare",
            "entities": entities,
            "question": question,
            "gold_answer": final_lbl,
            "rubric_keywords": ["kdProviderPeserta", "noKartu", "kunjSakit"],
            "response": _fmt_json_resp(think, steps, payload, final_lbl),
            "proof_spec": {
                "kind": "json_schema",
                "gold_json": json.dumps(payload, ensure_ascii=False),
                "exact": {
                    "kdProviderPeserta": ppk,
                    "tglDaftar": tgl,
                    "noKartu": no_kartu,
                    "kdPoli": "001",
                    "kunjSakit": True,
                    "kdTkp": "10",
                },
                "regex": {"noKartu": r"^\d{13}$"},
            },
        }

    # -------------------- PYTHON VALIDATOR & AUTH TASKS --------------------
    if arch in ("hlt_trn_nik_parser_py", "hlt_val_nik_bpjs_check_py", "hlt_tst_nik_ihs_validator_py"):
        nik_l, bdate_l, _ = _rand_nik(female=False)
        nik_p, bdate_p, _ = _rand_nik(female=True)
        no_bpjs = f"000{rng.randint(1000000000, 9999999999)}"
        if split == "train":
            fn = "urai_nik_indonesia_trn"
            question = (
                f"Buat fungsi Python `{fn}(nik: str) -> dict` untuk modul registrasi {faskes} ({city}).\n"
                f"Validasi `nik` harus tepat 16 digit angka (kode wilayah 2 digit awal != `'00'`). "
                f"Ekstrak `dd = int(nik[6:8])`, `mm = int(nik[8:10])`, `yy = int(nik[10:12])`: bila `dd > 40`, jenis kelamin `'P'` dan tanggal `dd - 40`; selainnya `'L'`. "
                f"Validasi tanggal kalender memakai `datetime.date(1900 + yy, mm, day)` (atau `2000 + yy` jika `yy <= 26`). Keluaran dict berkunci `'valid'` (boolean), `'gender'` (`'L'`/`'P'`/`''`), dan `'birth_date'` (string ISO)."
            )
            code = (
                "from datetime import date\n\n"
                f"def {fn}(nik: str) -> dict:\n"
                "    s = str(nik).strip()\n"
                "    if len(s) != 16 or not s.isdigit() or s[:2] == '00':\n"
                "        return {'valid': False, 'gender': '', 'birth_date': ''}\n"
                "    dd, mm, yy = int(s[6:8]), int(s[8:10]), int(s[10:12])\n"
                "    gender = 'P' if dd > 40 else 'L'\n"
                "    day = dd - 40 if dd > 40 else dd\n"
                "    year = 2000 + yy if yy <= 26 else 1900 + yy\n"
                "    try:\n"
                "        d = date(year, mm, day)\n"
                "    except ValueError:\n"
                "        return {'valid': False, 'gender': '', 'birth_date': ''}\n"
                "    return {'valid': True, 'gender': gender, 'birth_date': d.isoformat()}"
            )
            test_code = (
                f"assert {fn}('{nik_l}') == {{'valid': True, 'gender': 'L', 'birth_date': '{bdate_l}'}}\n"
                f"assert {fn}('{nik_p}') == {{'valid': True, 'gender': 'P', 'birth_date': '{bdate_p}'}}\n"
                f"assert {fn}('0012345678901234')['valid'] is False\n"
                f"assert {fn}('3275013102900001')['valid'] is False\n"
            )
            schema_seed = "hlt_trn_nik"
        elif split == "validation":
            fn = "cek_nik_dan_bpjs_val"
            question = (
                f"Siapkan validator `{fn}(nik: str, no_kartu: str) -> dict` bagi {faskes}.\n"
                f"Periksa `nik` 16 digit (prefix bukan `'00'`, tanggal kalender valid dengan aturan wanita `dd > 40 -> dd - 40`) dan `no_kartu` BPJS tepat 13 digit angka. "
                f"Kembalikan `{{'nik_ok': bool, 'bpjs_ok': bool, 'gender': 'L'|'P'|''}}`."
            )
            code = (
                "from datetime import date\n\n"
                f"def {fn}(nik: str, no_kartu: str) -> dict:\n"
                "    n = str(nik).strip()\n"
                "    bp = str(no_kartu).strip()\n"
                "    bpjs_ok = len(bp) == 13 and bp.isdigit()\n"
                "    if len(n) != 16 or not n.isdigit() or n[:2] == '00':\n"
                "        return {'nik_ok': False, 'bpjs_ok': bpjs_ok, 'gender': ''}\n"
                "    dd, mm, yy = int(n[6:8]), int(n[8:10]), int(n[10:12])\n"
                "    g = 'P' if dd > 40 else 'L'\n"
                "    day = dd - 40 if dd > 40 else dd\n"
                "    year = 2000 + yy if yy <= 26 else 1900 + yy\n"
                "    try:\n"
                "        date(year, mm, day)\n"
                "        nik_ok = True\n"
                "    except ValueError:\n"
                "        nik_ok, g = False, ''\n"
                "    return {'nik_ok': nik_ok, 'bpjs_ok': bpjs_ok, 'gender': g}"
            )
            test_code = (
                f"assert {fn}('{nik_p}', '{no_bpjs}') == {{'nik_ok': True, 'bpjs_ok': True, 'gender': 'P'}}\n"
                f"assert {fn}('{nik_l}', '12345') == {{'nik_ok': True, 'bpjs_ok': False, 'gender': 'L'}}\n"
            )
            schema_seed = "hlt_val_nik"
        else:
            fn = "validasi_nik_dan_ihs_satusehat"
            ihs_ok = f"P{rng.randint(10000000000, 99999999999)}"
            question = (
                f"Tuliskan validator produksi `{fn}(nik: str, ihs_number: str) -> dict` untuk {faskes} ({city}).\n"
                f"Aturan: `nik` wajib 16 digit ASCII dengan 2 digit provinsi != `'00'` dan tanggal lahir kalender valid (kode hari wanita `dd > 40` dikurangi 40); "
                f"`ihs_number` SATUSEHAT wajib berawalan `'P'` diikuti 10-12 digit angka (`re.match(r'^P\\d{10,12}$', ...)`). "
                f"Kembalikan `{{'valid': bool, 'gender': 'L'|'P'|'', 'birth_date': str, 'ihs_valid': bool}}`."
            )
            code = (
                "from datetime import date\nimport re\n\n"
                f"def {fn}(nik: str, ihs_number: str) -> dict:\n"
                "    ihs_valid = bool(re.match(r'^P\\d{10,12}$', str(ihs_number).strip()))\n"
                "    s = str(nik).strip()\n"
                "    if len(s) != 16 or not s.isdigit() or s[:2] == '00':\n"
                "        return {'valid': False, 'gender': '', 'birth_date': '', 'ihs_valid': ihs_valid}\n"
                "    dd, mm, yy = int(s[6:8]), int(s[8:10]), int(s[10:12])\n"
                "    gender = 'P' if dd > 40 else 'L'\n"
                "    day = dd - 40 if dd > 40 else dd\n"
                "    year = 2000 + yy if yy <= 26 else 1900 + yy\n"
                "    try:\n"
                "        bdate = date(year, mm, day).isoformat()\n"
                "    except ValueError:\n"
                "        return {'valid': False, 'gender': '', 'birth_date': '', 'ihs_valid': ihs_valid}\n"
                "    return {'valid': ihs_valid, 'gender': gender, 'birth_date': bdate, 'ihs_valid': ihs_valid}"
            )
            test_code = (
                f"assert {fn}('{nik_l}', '{ihs_ok}') == {{'valid': True, 'gender': 'L', 'birth_date': '{bdate_l}', 'ihs_valid': True}}\n"
                f"assert {fn}('{nik_p}', '{ihs_ok}') == {{'valid': True, 'gender': 'P', 'birth_date': '{bdate_p}', 'ihs_valid': True}}\n"
                f"assert {fn}('{nik_l}', 'BADIHS')['valid'] is False\n"
            )
            schema_seed = "hlt_tst_nik"

        think = [
            "Struktur NIK 16 digit Indonesia menyimpan kode tanggal lahir pada indeks 6..8 (`dd > 40` berarti perempuan), bulan pada 8..10, dan tahun pada 10..12.",
            "Konstruksi `datetime.date` memastikan tanggal mustahil seperti 31 Februari otomatis ditolak.",
        ]
        steps = [
            "Cek panjang digit dan prefix provinsi != `'00'`.",
            "Ekstrak gender dan tanggal lahir kalender serta validasi format ID terkait.",
        ]
        return {
            "archetype": arch,
            "schema_seed": schema_seed,
            "entities": entities,
            "question": question,
            "gold_answer": fn,
            "rubric_keywords": ["datetime", "40", fn],
            "response": _fmt_py_resp(think, steps, code, f"Fungsi `{fn}` terverifikasi Python"),
            "proof_spec": {
                "kind": "python_exec",
                "entry_name": fn,
                "gold_code": code,
                "test_code": test_code,
            },
        }

    if arch in ("hlt_trn_bpjs_sig_py", "hlt_tst_bpjs_auth_headers_py"):
        cid = str(rng.randint(10000, 99999))
        if split == "train":
            fn = "buat_header_bpjs_trn"
            question = (
                f"Buat fungsi `{fn}(id_konsumen: str, kunci_rahasia: str, kunci_pengguna: str, stempel_waktu: str) -> dict` untuk VClaim {faskes}.\n"
                f"Rumus resmi BPJS: hitung `HMAC-SHA256` dari pesan `f'{{id_konsumen}}&{{stempel_waktu}}'` menggunakan `kunci_rahasia`, lalu encode Base64 menjadi tanda tangan. "
                f"Susun kamus berisi keempat header otorisasi resmi BPJS (`user_key`, `X-signature`, `X-timestamp`, dan `X-cons-id`)."
            )
            code = (
                "import base64\nimport hashlib\nimport hmac\n\n"
                f"def {fn}(id_konsumen: str, kunci_rahasia: str, kunci_pengguna: str, stempel_waktu: str) -> dict:\n"
                "    data = f'{id_konsumen}&{stempel_waktu}'.encode('utf-8')\n"
                "    sig = base64.b64encode(hmac.new(kunci_rahasia.encode('utf-8'), data, hashlib.sha256).digest()).decode('ascii')\n"
                "    return {\n"
                "        'X-cons-id': str(id_konsumen),\n"
                "        'X-timestamp': str(stempel_waktu),\n"
                "        'X-signature': sig,\n"
                "        'user_key': str(kunci_pengguna),\n"
                "    }"
            )
            test_code = (
                "import base64, hashlib, hmac\n"
                f"h = {fn}('{cid}', 'secKeyBPJS', 'uk123', '1700000000')\n"
                f"exp = base64.b64encode(hmac.new(b'secKeyBPJS', b'{cid}&1700000000', hashlib.sha256).digest()).decode()\n"
                "assert h['X-signature'] == exp and h['user_key'] == 'uk123'\n"
            )
            schema_seed = "hlt_trn_bpjs_sig"
        else:
            fn = "sign_and_verify_vclaim_headers"
            question = (
                f"Buat handler otorisasi BPJS VClaim `{fn}(cons_id: str, secret_key: str, user_key: str, ts_epoch: str, candidate_sig: str | None = None) -> dict` bagi {faskes}.\n"
                f"Hitung `X-signature = base64(HMAC-SHA256(cons_id + '&' + ts_epoch, secret_key))`. "
                f"Kembalikan `{{'headers': {{'X-cons-id', 'X-timestamp', 'X-signature', 'user_key'}}, 'matched': bool}}` "
                f"di mana `matched` memakai `hmac.compare_digest` bila `candidate_sig` diberikan (atau `True` bila `None`)."
            )
            code = (
                "import base64\nimport hashlib\nimport hmac\n\n"
                f"def {fn}(cons_id: str, secret_key: str, user_key: str, ts_epoch: str, candidate_sig: str | None = None) -> dict:\n"
                "    msg = f'{cons_id}&{ts_epoch}'.encode('utf-8')\n"
                "    sig = base64.b64encode(hmac.new(secret_key.encode('utf-8'), msg, hashlib.sha256).digest()).decode('ascii')\n"
                "    headers = {'X-cons-id': str(cons_id), 'X-timestamp': str(ts_epoch), 'X-signature': sig, 'user_key': str(user_key)}\n"
                "    matched = True if candidate_sig is None else hmac.compare_digest(sig, candidate_sig)\n"
                "    return {'headers': headers, 'matched': matched}"
            )
            test_code = (
                "import base64, hashlib, hmac\n"
                f"exp = base64.b64encode(hmac.new(b'kunciVclaim', b'{cid}&1770000123', hashlib.sha256).digest()).decode()\n"
                f"r1 = {fn}('{cid}', 'kunciVclaim', 'ukey', '1770000123', exp)\n"
                "assert r1['matched'] is True and r1['headers']['X-signature'] == exp\n"
                f"assert {fn}('{cid}', 'kunciVclaim', 'ukey', '1770000123', 'tampered')['matched'] is False\n"
            )
            schema_seed = "hlt_tst_bpjs_sig"

        think = [
            "Spesifikasi otentikasi BPJS VClaim menggabungkan `cons_id` dan `timestamp` dipisah tanda `&` sebelum di-HMAC-SHA256 dan di-encode Base64.",
            "Gunakan `hmac.compare_digest` ketika memverifikasi kandidat signature.",
        ]
        steps = [
            "Bentuk payload `f'{cons_id}&{timestamp}'` lalu hitung HMAC-SHA256 Base64.",
            "Susun keempat header BPJS VClaim (`X-cons-id`, `X-timestamp`, `X-signature`, `user_key`).",
        ]
        return {
            "archetype": arch,
            "schema_seed": schema_seed,
            "entities": entities,
            "question": question,
            "gold_answer": fn,
            "rubric_keywords": ["sha256", "X-signature", fn],
            "response": _fmt_py_resp(think, steps, code, f"Fungsi `{fn}` terverifikasi Python"),
            "proof_spec": {
                "kind": "python_exec",
                "entry_name": fn,
                "gold_code": code,
                "test_code": test_code,
            },
        }

    # Remaining Python FHIR payload validators across train/val/test
    if split == "train":
        fn = "validasi_fhir_patient_trn"
        question = (
            f"Buat fungsi `{fn}(payload: dict) -> dict` untuk memvalidasi objek FHIR `Patient` SATUSEHAT di {faskes}.\n"
            f"Cek: `resourceType == 'Patient'`, ada identifier dengan `system == 'https://fhir.kemkes.go.id/id/nik'` dan `value` 16 digit angka, "
            f"serta `gender in ('male', 'female')`. Hasil keluaran berupa dict berkunci `'valid'` (boolean) dan `'errors'` (list pesan)."
        )
        code = (
            f"def {fn}(payload: dict) -> dict:\n"
            "    errs = []\n"
            "    if payload.get('resourceType') != 'Patient':\n"
            "        errs.append('resourceType harus Patient')\n"
            "    if payload.get('gender') not in ('male', 'female'):\n"
            "        errs.append('gender tidak valid')\n"
            "    ids = payload.get('identifier') or []\n"
            "    has_nik = any(\n"
            "        isinstance(x, dict)\n"
            "        and x.get('system') == 'https://fhir.kemkes.go.id/id/nik'\n"
            "        and str(x.get('value', '')).isdigit()\n"
            "        and len(str(x.get('value', ''))) == 16\n"
            "        for x in ids\n"
            "    )\n"
            "    if not has_nik:\n"
            "        errs.append('identifier NIK 16 digit Kemenkes tidak ditemukan')\n"
            "    return {'valid': len(errs) == 0, 'errors': errs}"
        )
        test_code = (
            f"ok_p = {{'resourceType': 'Patient', 'gender': 'male', 'identifier': [{{'system': 'https://fhir.kemkes.go.id/id/nik', 'value': '3275011204900001'}}]}}\n"
            f"assert {fn}(ok_p) == {{'valid': True, 'errors': []}}\n"
            f"assert {fn}({{'resourceType': 'Patient', 'gender': 'unknown', 'identifier': []}})['valid'] is False\n"
        )
        schema_seed = "hlt_trn_fval"
        fval_kws = ["fhir.kemkes.go.id", "errors", fn]
    elif split == "validation":
        fn = "validasi_fhir_condition_val"
        question = (
            f"Implementasikan fungsi `{fn}(doc: dict) -> dict` bagi {faskes}.\n"
            f"Periksa `resourceType == 'Condition'`, terdapat pengkodean ICD-10 standar (`sid/icd-10` di domain `hl7.org`) dengan `code` tak kosong, "
            f"ditambah properti rujukan `subject.reference` diawali `'Patient/'`. Hasilkan dict berkolom `'valid'` (boolean) dan `'errors'` (daftar string)."
        )
        code = (
            f"def {fn}(doc: dict) -> dict:\n"
            "    errs = []\n"
            "    if doc.get('resourceType') != 'Condition':\n"
            "        errs.append('resourceType bukan Condition')\n"
            "    codings = (doc.get('code') or {}).get('coding') or []\n"
            "    has_icd = any(\n"
            "        isinstance(c, dict) and c.get('system') == 'http://hl7.org/fhir/sid/icd-10' and bool(str(c.get('code', '')).strip())\n"
            "        for c in codings\n"
            "    )\n"
            "    if not has_icd:\n"
            "        errs.append('Coding ICD-10 hilang')\n"
            "    ref = str((doc.get('subject') or {}).get('reference', ''))\n"
            "    if not ref.startswith('Patient/'):\n"
            "        errs.append('subject.reference wajib Patient/...')\n"
            "    return {'valid': len(errs) == 0, 'errors': errs}"
        )
        test_code = (
            f"c_ok = {{'resourceType': 'Condition', 'code': {{'coding': [{{'system': 'http://hl7.org/fhir/sid/icd-10', 'code': '{icd_code}'}}]}}, 'subject': {{'reference': 'Patient/P123'}}}}\n"
            f"assert {fn}(c_ok) == {{'valid': True, 'errors': []}}\n"
            f"assert {fn}({{'resourceType': 'Observation'}})['valid'] is False\n"
        )
        schema_seed = "hlt_val_fval"
        fval_kws = ["icd-10", "errors", fn]
    else:
        fn = "audit_fhir_satusehat_resource"
        question = (
            f"Buat validator `{fn}(resource: dict) -> dict` bagi gerbang middleware SATUSEHAT {faskes} ({city}).\n"
            f"Aturan: jika `resourceType == 'Patient'`, wajib memiliki pengenal NIK Kemenkes (`fhir.kemkes.go.id` path `/id/nik`) 16 digit dan `gender in ('male', 'female')`; "
            f"jika `resourceType == 'Condition'`, wajib memiliki coding ICD-10 FHIR (`hl7.org` path `sid/icd-10`) berkode tak kosong serta `subject.reference` berawalan `'Patient/'`; "
            f"selain kedua resource tersebut tambahkan pesan error `'resourceType tidak didukung'`. Kembalikan `{{'valid': bool, 'errors': list[str]}}`."
        )
        code = (
            f"def {fn}(resource: dict) -> dict:\n"
            "    errs = []\n"
            "    rtype = resource.get('resourceType')\n"
            "    if rtype == 'Patient':\n"
            "        if resource.get('gender') not in ('male', 'female'):\n"
            "            errs.append('gender harus male atau female')\n"
            "        ids = resource.get('identifier') or []\n"
            "        ok_nik = any(\n"
            "            isinstance(x, dict)\n"
            "            and x.get('system') == 'https://fhir.kemkes.go.id/id/nik'\n"
            "            and len(str(x.get('value', ''))) == 16\n"
            "            and str(x.get('value', '')).isdigit()\n"
            "            for x in ids\n"
            "        )\n"
            "        if not ok_nik:\n"
            "            errs.append('NIK 16 digit SATUSEHAT tidak valid')\n"
            "    elif rtype == 'Condition':\n"
            "        codings = (resource.get('code') or {}).get('coding') or []\n"
            "        ok_icd = any(\n"
            "            isinstance(c, dict)\n"
            "            and c.get('system') == 'http://hl7.org/fhir/sid/icd-10'\n"
            "            and bool(str(c.get('code', '')).strip())\n"
            "            for c in codings\n"
            "        )\n"
            "        if not ok_icd:\n"
            "            errs.append('Coding ICD-10 wajib ada')\n"
            "        if not str((resource.get('subject') or {}).get('reference', '')).startswith('Patient/'):\n"
            "            errs.append('Referensi Patient tidak valid')\n"
            "    else:\n"
            "        errs.append('resourceType tidak didukung')\n"
            "    return {'valid': len(errs) == 0, 'errors': errs}"
        )
        test_code = (
            f"p_ok = {{'resourceType': 'Patient', 'gender': 'female', 'identifier': [{{'system': 'https://fhir.kemkes.go.id/id/nik', 'value': '3171015204900001'}}]}}\n"
            f"c_ok = {{'resourceType': 'Condition', 'code': {{'coding': [{{'system': 'http://hl7.org/fhir/sid/icd-10', 'code': '{icd_code}'}}]}}, 'subject': {{'reference': 'Patient/P999'}}}}\n"
            f"assert {fn}(p_ok)['valid'] is True and {fn}(c_ok)['valid'] is True\n"
            f"assert {fn}({{'resourceType': 'Patient', 'gender': 'female', 'identifier': []}})['valid'] is False\n"
            f"assert {fn}({{'resourceType': 'Bundle'}})['valid'] is False\n"
        )
        schema_seed = "hlt_tst_fval"
        fval_kws = ["fhir.kemkes.go.id", "errors", fn]

    think = [
        "Validator SATUSEHAT harus memeriksa `resourceType` beserta sistem pengenal resmi Kemenkes dan ICD-10 HL7.",
        "Kumpulkan seluruh temuan pelanggaran ke daftar `errors` sehingga `valid = (len(errors) == 0)`.",
    ]
    steps = [
        "Periksa `resourceType` dan aturan wajib sesuai jenis resource FHIR.",
        "Kembalikan `{'valid': len(errs) == 0, 'errors': errs}`.",
    ]
    return {
        "archetype": arch,
        "schema_seed": schema_seed,
        "entities": entities,
        "question": question,
        "gold_answer": fn,
        "rubric_keywords": fval_kws,
        "response": _fmt_py_resp(think, steps, code, f"Fungsi `{fn}` terverifikasi Python"),
        "proof_spec": {
            "kind": "python_exec",
            "entry_name": fn,
            "gold_code": code,
            "test_code": test_code,
        },
    }


# ==============================================================================
# DOMAIN 4: sql_analytics_id (Live sqlite3 execution against real temp DBs)
# ==============================================================================

def build_sql_analytics_sample(split: str, idx: int, rng: random.Random) -> dict[str, Any]:
    cities = SPLIT_CITIES[split]
    companies = SPLIT_COMPANIES[split]
    merchants = SPLIT_MERCHANTS[split]
    faskes_pool = SPLIT_FASKES[split]
    items = SPLIT_ITEMS[split]

    if split == "train":
        archs = (
            "sql_trn_pos_gerai",
            "sql_trn_coretax_faktur",
            "sql_trn_qris_setelmen",
            "sql_trn_bpjs_kunjungan",
            "sql_trn_logistik_resi",
            "sql_trn_stok_gudang",
        )
    elif split == "validation":
        archs = (
            "sql_val_umkm_kasir",
            "sql_val_pajak_setoran",
            "sql_val_faskes_klaim",
            "sql_val_escrow_kanal",
        )
    else:
        archs = (
            "sql_tst_warung_digital",
            "sql_tst_efaktur_nasional",
            "sql_tst_bisnap_va",
            "sql_tst_satusehat_poli",
            "sql_tst_pengadaan_gov",
            "sql_tst_umkm_retur",
        )

    arch = archs[idx % len(archs)]
    ordered = True

    # -------------------- TRAIN SCHEMAS (6 disjoint) --------------------
    if arch == "sql_trn_pos_gerai":
        schema_seed = "trn_pos_gerai"
        c1, c2, c3 = rng.sample(cities, 3)
        p1, p2, p3 = rng.sample(items, 3)
        q1, q2, q3, q4 = [rng.randint(2, 10) for _ in range(4)]
        h1, h2, h3 = [rng.randint(20, 90) * 1000 for _ in range(3)]
        metode = rng.choice(["QRIS", "DEBIT"])
        schema_sql = (
            "CREATE TABLE gerai_cabang (id_gerai INTEGER PRIMARY KEY, kota_gerai TEXT);\n"
            "CREATE TABLE struk_penjualan (id_struk INTEGER PRIMARY KEY, id_gerai INTEGER, kanal_bayar TEXT, status_bayar TEXT);\n"
            "CREATE TABLE item_struk (id_item INTEGER PRIMARY KEY, id_struk INTEGER, nama_produk TEXT, qty INTEGER, harga_satuan INTEGER);\n"
            f"INSERT INTO gerai_cabang VALUES (1, '{c1}'), (2, '{c2}'), (3, '{c3}');\n"
            "INSERT INTO struk_penjualan VALUES (10, 1, 'QRIS', 'SELESAI'), (11, 2, 'DEBIT', 'SELESAI'), (12, 1, 'DEBIT', 'SELESAI'), (13, 3, 'QRIS', 'SELESAI'), (14, 2, 'QRIS', 'BATAL');\n"
            f"INSERT INTO item_struk VALUES (1, 10, '{p1}', {q1}, {h1}), (2, 11, '{p2}', {q2}, {h2}), (3, 12, '{p1}', {q3}, {h1}), (4, 13, '{p3}', {q4}, {h3}), (5, 14, '{p2}', 4, {h2});"
        )
        gold_sql = (
            "SELECT gc.kota_gerai, SUM(ist.qty * ist.harga_satuan) AS total_omzet "
            "FROM gerai_cabang gc "
            "JOIN struk_penjualan sp ON sp.id_gerai = gc.id_gerai "
            "JOIN item_struk ist ON ist.id_struk = sp.id_struk "
            f"WHERE sp.status_bayar = 'SELESAI' AND sp.kanal_bayar = '{metode}' "
            "GROUP BY gc.kota_gerai ORDER BY total_omzet DESC"
        )
        question = (
            f"Diberikan skema SQLite `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            f"Tulis kueri SQL untuk menghitung total omzet (`qty * harga_satuan`) per `kota_gerai` khusus struk `status_bayar = 'SELESAI'` dan `kanal_bayar = '{metode}'`, diurutkan dari yang terbesar."
        )
        think = [
            f"Tabel `gerai_cabang`, `struk_penjualan`, dan `item_struk` perlu digabung dengan `JOIN` melalui `id_gerai` dan `id_struk`.",
            f"Saring `status_bayar = 'SELESAI'` serta `kanal_bayar = '{metode}'`, kelompokkan per kota, lalu urutkan `DESC`.",
        ]
        steps = [
            "Gabungkan ketiga tabel lewat kunci relasi masing-masing.",
            f"Terapkan filter `SELESAI` dan `'{metode}'` lalu agregasi `SUM(qty * harga_satuan)` per `kota_gerai`.",
        ]
        rubric = ["gerai_cabang", "struk_penjualan", "item_struk", metode]
        entities = [c1, c2, c3, p1, p2, p3]

    elif arch == "sql_trn_coretax_faktur":
        schema_seed = "trn_coretax_faktur"
        co1, co2 = rng.sample(companies, 2)
        d1, d2, d3 = [rng.randint(10, 45) * 1_200_000 for _ in range(3)]
        v1, v2, v3 = [(d * 11) // 100 for d in (d1, d2, d3)]
        question_kode = rng.choice(["04", "01"])
        schema_sql = (
            "CREATE TABLE wajib_pajak_pkp (id_pkp INTEGER PRIMARY KEY, nama_pt TEXT, npwp16 TEXT);\n"
            "CREATE TABLE faktur_keluaran (id_faktur INTEGER PRIMARY KEY, id_pkp INTEGER, kode_trx TEXT, status_faktur TEXT);\n"
            "CREATE TABLE baris_faktur (id_baris INTEGER PRIMARY KEY, id_faktur INTEGER, dpp_nominal INTEGER, nilai_ppn INTEGER);\n"
            f"INSERT INTO wajib_pajak_pkp VALUES (1, '{co1}', '0111111111111111'), (2, '{co2}', '0222222222222222');\n"
            "INSERT INTO faktur_keluaran VALUES (100, 1, '04', 'APPROVED'), (101, 1, '01', 'APPROVED'), (102, 2, '04', 'APPROVED'), (103, 2, '04', 'REJECTED');\n"
            f"INSERT INTO baris_faktur VALUES (1, 100, {d1}, {v1}), (2, 101, {d2}, {v2}), (3, 102, {d3}, {v3}), (4, 103, 5000000, 550000);"
        )
        gold_sql = (
            "SELECT wp.nama_pt, SUM(bf.nilai_ppn) AS total_ppn "
            "FROM wajib_pajak_pkp wp "
            "JOIN faktur_keluaran fk ON fk.id_pkp = wp.id_pkp "
            "JOIN baris_faktur bf ON bf.id_faktur = fk.id_faktur "
            f"WHERE fk.status_faktur = 'APPROVED' AND fk.kode_trx = '{question_kode}' "
            "GROUP BY wp.nama_pt ORDER BY total_ppn DESC"
        )
        question = (
            f"Skema SQLite e-Faktur `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            f"Buat kueri SQL menampilkan `nama_pt` dan total `nilai_ppn` untuk faktur berstatus `'APPROVED'` dengan `kode_trx = '{question_kode}'`, urut menurun."
        )
        think = [
            "Filter `status_faktur = 'APPROVED'` memastikan faktur `'REJECTED'` tidak ikut terhitung.",
            f"Agregasikan `SUM(nilai_ppn)` per `nama_pt` khusus `kode_trx = '{question_kode}'`.",
        ]
        steps = [
            "Join `wajib_pajak_pkp`, `faktur_keluaran`, dan `baris_faktur`.",
            "Saring status `'APPROVED'` serta `kode_trx`, lalu kelompokkan dan urutkan `DESC`.",
        ]
        rubric = ["wajib_pajak_pkp", "faktur_keluaran", "APPROVED"]
        entities = [co1, co2]

    elif arch == "sql_trn_qris_setelmen":
        schema_seed = "trn_qris_setelmen"
        m1, m2, m3 = rng.sample(merchants, 3)
        a1, a2, a3 = [rng.randint(250, 900) * 1000 for _ in range(3)]
        f1, f2, f3 = [int(a * 0.003) for a in (a1, a2, a3)]
        min_net = 200_000
        schema_sql = (
            "CREATE TABLE akun_merchant (id_akun INTEGER PRIMARY KEY, nama_toko TEXT);\n"
            "CREATE TABLE trx_qris (id_qr INTEGER PRIMARY KEY, id_akun INTEGER, nominal_kotor INTEGER, status_qr TEXT);\n"
            "CREATE TABLE mutasi_setel (id_mut INTEGER PRIMARY KEY, id_qr INTEGER, biaya_mdr INTEGER, status_cair TEXT);\n"
            f"INSERT INTO akun_merchant VALUES (1, '{m1}'), (2, '{m2}'), (3, '{m3}');\n"
            f"INSERT INTO trx_qris VALUES (11, 1, {a1}, 'SUKSES'), (12, 2, {a2}, 'SUKSES'), (13, 3, {a3}, 'SUKSES'), (14, 1, 150000, 'GAGAL');\n"
            f"INSERT INTO mutasi_setel VALUES (1, 11, {f1}, 'CAIR'), (2, 12, {f2}, 'CAIR'), (3, 13, {f3}, 'TUNDA'), (4, 14, 0, 'BATAL');"
        )
        gold_sql = (
            "SELECT am.nama_toko, SUM(tq.nominal_kotor - ms.biaya_mdr) AS dana_bersih "
            "FROM akun_merchant am "
            "JOIN trx_qris tq ON tq.id_akun = am.id_akun "
            "JOIN mutasi_setel ms ON ms.id_qr = tq.id_qr "
            "WHERE ms.status_cair = 'CAIR' "
            f"GROUP BY am.nama_toko HAVING dana_bersih >= {min_net} ORDER BY dana_bersih DESC"
        )
        question = (
            f"Skema SQLite rekonsiliasi QRIS `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            f"Tampilkan `nama_toko` dan total dana bersih (`nominal_kotor - biaya_mdr`) bagi mutasi berstatus `'CAIR'` dengan total minimal `{min_net}`, urut dari terbesar."
        )
        think = [
            "Filter `status_cair = 'CAIR'` di `WHERE`, lalu batasi hasil agregasi dengan klausa `HAVING`.",
        ]
        steps = [
            "Gabungkan `akun_merchant`, `trx_qris`, dan `mutasi_setel`.",
            "Saring `status_cair = 'CAIR'`, hitung `SUM(nominal_kotor - biaya_mdr)`, terapkan `HAVING`, dan urutkan `DESC`.",
        ]
        rubric = ["akun_merchant", "mutasi_setel", "HAVING"]
        entities = [m1, m2, m3]

    elif arch == "sql_trn_bpjs_kunjungan":
        schema_seed = "trn_bpjs_kunjungan"
        fk1, fk2 = rng.sample(faskes_pool, 2)
        t1, t2, t3 = [rng.randint(15, 65) * 100_000 for _ in range(3)]
        schema_sql = (
            "CREATE TABLE faskes_mitra (id_fk INTEGER PRIMARY KEY, nama_fk TEXT);\n"
            "CREATE TABLE peserta_jkn (id_pes INTEGER PRIMARY KEY, kelas_rawat TEXT);\n"
            "CREATE TABLE kunjungan_poli (id_kunj INTEGER PRIMARY KEY, id_fk INTEGER, id_pes INTEGER, biaya_klaim INTEGER, status_sep TEXT);\n"
            f"INSERT INTO faskes_mitra VALUES (1, '{fk1}'), (2, '{fk2}');\n"
            "INSERT INTO peserta_jkn VALUES (10, '1'), (11, '2'), (12, '3');\n"
            f"INSERT INTO kunjungan_poli VALUES (1, 1, 10, {t1}, 'FINAL'), (2, 1, 11, {t2}, 'FINAL'), (3, 2, 12, {t3}, 'FINAL'), (4, 2, 10, 900000, 'BATAL');"
        )
        gold_sql = (
            "SELECT fm.nama_fk, COUNT(kp.id_kunj) AS jml_kunjungan, SUM(kp.biaya_klaim) AS total_klaim "
            "FROM faskes_mitra fm "
            "JOIN kunjungan_poli kp ON kp.id_fk = fm.id_fk "
            "WHERE kp.status_sep = 'FINAL' "
            "GROUP BY fm.nama_fk ORDER BY total_klaim DESC"
        )
        question = (
            f"Skema SQLite kunjungan BPJS `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Hitung jumlah kunjungan (`jml_kunjungan`) dan total `biaya_klaim` per `nama_fk` khusus `status_sep = 'FINAL'`, urutkan dari `total_klaim` tertinggi."
        )
        think = [
            "Hitung baris kunjungan dan akumulasi klaim per fasilitas kesehatan hanya untuk SEP berstatus `'FINAL'`.",
        ]
        steps = [
            "Join `faskes_mitra` dan `kunjungan_poli`, filter `status_sep = 'FINAL'`.",
            "Gunakan `COUNT` dan `SUM` dengan `GROUP BY fm.nama_fk` serta `ORDER BY total_klaim DESC`.",
        ]
        rubric = ["faskes_mitra", "kunjungan_poli", "FINAL"]
        entities = [fk1, fk2]

    elif arch == "sql_trn_logistik_resi":
        schema_seed = "trn_logistik_resi"
        c1, c2 = rng.sample(cities, 2)
        d1, d2 = rng.randint(2, 5), rng.randint(1, 3)
        schema_sql = (
            "CREATE TABLE kurir_ekspedisi (id_kurir INTEGER PRIMARY KEY, nama_kurir TEXT);\n"
            "CREATE TABLE paket_kirim (id_paket INTEGER PRIMARY KEY, id_kurir INTEGER, kota_tujuan TEXT, ongkir INTEGER);\n"
            "CREATE TABLE log_status (id_log INTEGER PRIMARY KEY, id_paket INTEGER, kondisi TEXT, tepat_waktu INTEGER);\n"
            "INSERT INTO kurir_ekspedisi VALUES (1, 'NusaKilat'), (2, 'AntarCepat');\n"
            f"INSERT INTO paket_kirim VALUES (1, 1, '{c1}', 25000), (2, 1, '{c2}', 30000), (3, 2, '{c1}', 22000), (4, 2, '{c2}', 28000);\n"
            f"INSERT INTO log_status VALUES (1, 1, 'TERKIRIM', 1), (2, 2, 'TERKIRIM', {d1 % 2}), (3, 3, 'TERKIRIM', 1), (4, 4, 'PROSES', {d2 % 2});"
        )
        gold_sql = (
            "SELECT ke.nama_kurir, SUM(ls.tepat_waktu) AS sukses_sla "
            "FROM kurir_ekspedisi ke "
            "JOIN paket_kirim pk ON pk.id_kurir = ke.id_kurir "
            "JOIN log_status ls ON ls.id_paket = pk.id_paket "
            "WHERE ls.kondisi = 'TERKIRIM' "
            "GROUP BY ke.nama_kurir ORDER BY sukses_sla DESC, ke.nama_kurir ASC"
        )
        question = (
            f"Skema SQLite logistik `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Tampilkan `nama_kurir` dan jumlah paket tepat waktu (`SUM(tepat_waktu)`) khusus paket berstatus `kondisi = 'TERKIRIM'`, urutkan `sukses_sla DESC, nama_kurir ASC`."
        )
        think = [
            "Filter `kondisi = 'TERKIRIM'` terlebih dahulu sebelum menjumlahkan indikator biner `tepat_waktu`.",
        ]
        steps = [
            "Join ketiga tabel logistik, terapkan filter `'TERKIRIM'`, dan hitung `SUM(tepat_waktu)`.",
            "Urutkan berdasarkan `sukses_sla DESC` lalu `ke.nama_kurir ASC`.",
        ]
        rubric = ["kurir_ekspedisi", "log_status", "TERKIRIM"]
        entities = [c1, c2]

    elif arch == "sql_trn_stok_gudang":
        schema_seed = "trn_stok_gudang"
        c1, c2 = rng.sample(cities, 2)
        p1, p2, p3 = rng.sample(items, 3)
        q1, q2, q3 = rng.randint(5, 20), rng.randint(10, 30), rng.randint(4, 15)
        u1, u2, u3 = [rng.randint(15, 60) * 1000 for _ in range(3)]
        schema_sql = (
            "CREATE TABLE gudang_wilayah (id_gdg INTEGER PRIMARY KEY, kota TEXT);\n"
            "CREATE TABLE produk_sku (id_sku INTEGER PRIMARY KEY, nama_sku TEXT, hpp INTEGER);\n"
            "CREATE TABLE mutasi_stok (id_mut INTEGER PRIMARY KEY, id_gdg INTEGER, id_sku INTEGER, stok_akhir INTEGER);\n"
            f"INSERT INTO gudang_wilayah VALUES (1, '{c1}'), (2, '{c2}');\n"
            f"INSERT INTO produk_sku VALUES (10, '{p1}', {u1}), (11, '{p2}', {u2}), (12, '{p3}', {u3});\n"
            f"INSERT INTO mutasi_stok VALUES (1, 1, 10, {q1}), (2, 1, 11, {q2}), (3, 2, 12, {q3});"
        )
        gold_sql = (
            "SELECT gw.kota, SUM(ms.stok_akhir * ps.hpp) AS nilai_persediaan "
            "FROM gudang_wilayah gw "
            "JOIN mutasi_stok ms ON ms.id_gdg = gw.id_gdg "
            "JOIN produk_sku ps ON ps.id_sku = ms.id_sku "
            "GROUP BY gw.kota ORDER BY nilai_persediaan DESC"
        )
        question = (
            f"Skema SQLite persediaan `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Hitung total valuasi persediaan (`SUM(stok_akhir * hpp)`) per `kota` gudang dan urutkan dari nilai tertinggi."
        )
        think = [
            "Nilai persediaan diperoleh dari perkalian `stok_akhir` di `mutasi_stok` dengan `hpp` di `produk_sku` per kota.",
        ]
        steps = [
            "Join `gudang_wilayah`, `mutasi_stok`, dan `produk_sku`.",
            "Agregasikan `SUM(ms.stok_akhir * ps.hpp)` per `gw.kota` lalu urutkan `DESC`.",
        ]
        rubric = ["gudang_wilayah", "mutasi_stok", "produk_sku"]
        entities = [c1, c2, p1, p2, p3]

    # -------------------- VALIDATION SCHEMAS (4 disjoint) --------------------
    elif arch == "sql_val_umkm_kasir":
        schema_seed = "val_umkm_kasir"
        m1, m2 = rng.sample(merchants, 2)
        v1, v2, v3 = [rng.randint(30, 120) * 1000 for _ in range(3)]
        schema_sql = (
            "CREATE TABLE toko_mitra (id_toko INTEGER PRIMARY KEY, label_toko TEXT);\n"
            "CREATE TABLE bon_kasir (id_bon INTEGER PRIMARY KEY, id_toko INTEGER, status_bon TEXT);\n"
            "CREATE TABLE rincian_bon (id_rinci INTEGER PRIMARY KEY, id_bon INTEGER, subtotal INTEGER);\n"
            f"INSERT INTO toko_mitra VALUES (1, '{m1}'), (2, '{m2}');\n"
            "INSERT INTO bon_kasir VALUES (1, 1, 'LUNAS'), (2, 1, 'LUNAS'), (3, 2, 'LUNAS'), (4, 2, 'VOID');\n"
            f"INSERT INTO rincian_bon VALUES (1, 1, {v1}), (2, 2, {v2}), (3, 3, {v3}), (4, 4, 500000);"
        )
        gold_sql = (
            "SELECT tm.label_toko, ROUND(AVG(rb.subtotal), 2) AS rerata_bon "
            "FROM toko_mitra tm "
            "JOIN bon_kasir bk ON bk.id_toko = tm.id_toko "
            "JOIN rincian_bon rb ON rb.id_bon = bk.id_bon "
            "WHERE bk.status_bon = 'LUNAS' "
            "GROUP BY tm.label_toko ORDER BY rerata_bon DESC"
        )
        question = (
            f"Skema SQLite kasir `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Tampilkan `label_toko` dan rata-rata `subtotal` dibulatkan 2 desimal (`ROUND(AVG(...), 2)`) untuk bon berstatus `'LUNAS'`, urut menurun."
        )
        think = ["Gabungkan ketiga tabel kasir, saring `status_bon = 'LUNAS'`, lalu hitung `ROUND(AVG(subtotal), 2)`."]
        steps = ["Join tabel mitra, bon, dan rincian.", "Filter `'LUNAS'` dan hitung rata-rata per toko."]
        rubric = ["toko_mitra", "bon_kasir", "ROUND"]
        entities = [m1, m2]

    elif arch == "sql_val_pajak_setoran":
        schema_seed = "val_pajak_setoran"
        co1, co2 = rng.sample(companies, 2)
        c1, c2 = rng.sample(cities, 2)
        s1, s2 = rng.randint(10, 40) * 1_000_000, rng.randint(15, 50) * 1_000_000
        schema_sql = (
            "CREATE TABLE kpp_wilayah (id_kpp INTEGER PRIMARY KEY, kota_kpp TEXT);\n"
            "CREATE TABLE npwp_badan (id_wp INTEGER PRIMARY KEY, id_kpp INTEGER, badan TEXT);\n"
            "CREATE TABLE setor_ssp (id_ssp INTEGER PRIMARY KEY, id_wp INTEGER, jenis_pajak TEXT, nominal_setor INTEGER);\n"
            f"INSERT INTO kpp_wilayah VALUES (1, '{c1}'), (2, '{c2}');\n"
            f"INSERT INTO npwp_badan VALUES (10, 1, '{co1}'), (11, 2, '{co2}');\n"
            f"INSERT INTO setor_ssp VALUES (1, 10, 'PPN', {s1}), (2, 10, 'PPH21', 5000000), (3, 11, 'PPN', {s2});"
        )
        gold_sql = (
            "SELECT kw.kota_kpp, SUM(ss.nominal_setor) AS setor_ppn "
            "FROM kpp_wilayah kw "
            "JOIN npwp_badan nb ON nb.id_kpp = kw.id_kpp "
            "JOIN setor_ssp ss ON ss.id_wp = nb.id_wp "
            "WHERE ss.jenis_pajak = 'PPN' "
            "GROUP BY kw.kota_kpp ORDER BY setor_ppn DESC"
        )
        question = (
            f"Skema SQLite setoran pajak `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Hitung total setoran `jenis_pajak = 'PPN'` per `kota_kpp` dan urutkan dari nilai tertinggi."
        )
        think = ["Hubungkan `kpp_wilayah`, `npwp_badan`, dan `setor_ssp`, lalu saring `jenis_pajak = 'PPN'`."]
        steps = ["Join tiga tabel setoran pajak.", "Filter `'PPN'` dan agregasikan per `kota_kpp`."]
        rubric = ["kpp_wilayah", "setor_ssp", "PPN"]
        entities = [co1, co2, c1, c2]

    elif arch == "sql_val_faskes_klaim":
        schema_seed = "val_faskes_klaim"
        fk1, fk2 = rng.sample(faskes_pool, 2)
        k1, k2 = rng.randint(20, 60) * 100_000, rng.randint(15, 55) * 100_000
        schema_sql = (
            "CREATE TABLE klinik_val (id_kl INTEGER PRIMARY KEY, nama_klinik TEXT);\n"
            "CREATE TABLE sep_rawat (id_sep INTEGER PRIMARY KEY, id_kl INTEGER, status_verif TEXT);\n"
            "CREATE TABLE tagihan_ina (id_tag INTEGER PRIMARY KEY, id_sep INTEGER, tarif_cbgs INTEGER);\n"
            f"INSERT INTO klinik_val VALUES (1, '{fk1}'), (2, '{fk2}');\n"
            "INSERT INTO sep_rawat VALUES (1, 1, 'LAYAK'), (2, 2, 'LAYAK'), (3, 2, 'PENDING');\n"
            f"INSERT INTO tagihan_ina VALUES (1, 1, {k1}), (2, 2, {k2}), (3, 3, 750000);"
        )
        gold_sql = (
            "SELECT kv.nama_klinik, SUM(ti.tarif_cbgs) AS total_layak "
            "FROM klinik_val kv "
            "JOIN sep_rawat sr ON sr.id_kl = kv.id_kl "
            "JOIN tagihan_ina ti ON ti.id_sep = sr.id_sep "
            "WHERE sr.status_verif = 'LAYAK' "
            "GROUP BY kv.nama_klinik ORDER BY total_layak DESC"
        )
        question = (
            f"Skema SQLite klaim INA-CBGs `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Tampilkan `nama_klinik` dan total `tarif_cbgs` berstatus `'LAYAK'`, diurutkan menurun."
        )
        think = ["Klaim yang dihitung hanya SEP berstatus `'LAYAK'`."]
        steps = ["Join `klinik_val`, `sep_rawat`, dan `tagihan_ina`.", "Filter `'LAYAK'` dan urutkan `DESC`."]
        rubric = ["klinik_val", "tagihan_ina", "LAYAK"]
        entities = [fk1, fk2]

    elif arch == "sql_val_escrow_kanal":
        schema_seed = "val_escrow_kanal"
        m1, m2 = rng.sample(merchants, 2)
        e1, e2 = rng.randint(300, 900) * 1000, rng.randint(250, 800) * 1000
        schema_sql = (
            "CREATE TABLE kanal_bayar (id_knl INTEGER PRIMARY KEY, nama_kanal TEXT);\n"
            "CREATE TABLE order_toko (id_ord INTEGER PRIMARY KEY, id_knl INTEGER, nama_seller TEXT);\n"
            "CREATE TABLE cair_dana (id_cair INTEGER PRIMARY KEY, id_ord INTEGER, bruto INTEGER, potongan INTEGER);\n"
            "INSERT INTO kanal_bayar VALUES (1, 'VA_SNAP'), (2, 'QRIS_DINAMIS');\n"
            f"INSERT INTO order_toko VALUES (10, 1, '{m1}'), (11, 2, '{m2}');\n"
            f"INSERT INTO cair_dana VALUES (1, 10, {e1}, 4000), (2, 11, {e2}, 2500);"
        )
        gold_sql = (
            "SELECT kb.nama_kanal, SUM(cd.bruto - cd.potongan) AS neto_cair "
            "FROM kanal_bayar kb "
            "JOIN order_toko ot ON ot.id_knl = kb.id_knl "
            "JOIN cair_dana cd ON cd.id_ord = ot.id_ord "
            "GROUP BY kb.nama_kanal ORDER BY neto_cair DESC"
        )
        question = (
            f"Skema SQLite pencairan kanal `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Hitung total neto pencairan (`SUM(bruto - potongan)`) per `nama_kanal`, urut menurun."
        )
        think = ["Gabungkan ketiga tabel pencairan dan hitung selisih bruto dikurangi potongan per kanal."]
        steps = ["Join `kanal_bayar`, `order_toko`, dan `cair_dana`.", "Agregasikan neto per `nama_kanal` dan urutkan `DESC`."]
        rubric = ["kanal_bayar", "cair_dana"]
        entities = [m1, m2]

    # -------------------- TEST SCHEMAS (6 unseen disjoint) --------------------
    elif arch == "sql_tst_warung_digital":
        schema_seed = "tst_warung_digital"
        c1, c2, c3 = rng.sample(cities, 3)
        p1, p2, p3 = rng.sample(items, 3)
        q1, q2, q3 = rng.randint(3, 12), rng.randint(4, 15), rng.randint(2, 9)
        h1, h2, h3 = [rng.randint(25, 85) * 1000 for _ in range(3)]
        b1, b2, b3 = [int(h * 0.6) for h in (h1, h2, h3)]
        schema_sql = (
            "CREATE TABLE cabang_usaha (id_cab INTEGER PRIMARY KEY, kota_cabang TEXT);\n"
            "CREATE TABLE pesanan_pos (id_pes INTEGER PRIMARY KEY, id_cab INTEGER, status_pesanan TEXT);\n"
            "CREATE TABLE detail_menu (id_det INTEGER PRIMARY KEY, id_pes INTEGER, item_nama TEXT, jml INTEGER, harga_jual INTEGER, modal_unit INTEGER);\n"
            f"INSERT INTO cabang_usaha VALUES (1, '{c1}'), (2, '{c2}'), (3, '{c3}');\n"
            "INSERT INTO pesanan_pos VALUES (201, 1, 'LUNAS'), (202, 2, 'LUNAS'), (203, 3, 'LUNAS'), (204, 2, 'DIBATALKAN');\n"
            f"INSERT INTO detail_menu VALUES (1, 201, '{p1}', {q1}, {h1}, {b1}), (2, 202, '{p2}', {q2}, {h2}, {b2}), (3, 203, '{p3}', {q3}, {h3}, {b3}), (4, 204, '{p2}', 5, {h2}, {b2});"
        )
        gold_sql = (
            "SELECT cu.kota_cabang, SUM(dm.jml * (dm.harga_jual - dm.modal_unit)) AS laba_kotor "
            "FROM cabang_usaha cu "
            "JOIN pesanan_pos pp ON pp.id_cab = cu.id_cab "
            "JOIN detail_menu dm ON dm.id_pes = pp.id_pes "
            "WHERE pp.status_pesanan = 'LUNAS' "
            "GROUP BY cu.kota_cabang ORDER BY laba_kotor DESC"
        )
        question = (
            f"Skema produksi SQLite `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Tulis kueri SQL untuk menampilkan `kota_cabang` dan total laba kotor (`SUM(jml * (harga_jual - modal_unit))`) bagi pesanan `'LUNAS'`, diurutkan dari laba terbesar."
        )
        think = [
            "Laba kotor per baris diperoleh dari `jml * (harga_jual - modal_unit)`.",
            "Saring hanya pesanan `'LUNAS'` agar transaksi batal tidak masuk perhitungan.",
        ]
        steps = [
            "Join `cabang_usaha`, `pesanan_pos`, dan `detail_menu`.",
            "Filter `status_pesanan = 'LUNAS'`, hitung laba kotor per kota, dan urutkan `DESC`.",
        ]
        rubric = ["cabang_usaha", "detail_menu", "LUNAS"]
        entities = [c1, c2, c3, p1, p2, p3]

    elif arch == "sql_tst_efaktur_nasional":
        schema_seed = "tst_efaktur_nasional"
        co1, co2, co3 = rng.sample(companies, 3)
        d1, d2 = rng.randint(12, 48) * 1_200_000, rng.randint(10, 36) * 1_200_000
        p1, p2 = (d1 * 11) // 100, (d2 * 11) // 100
        schema_sql = (
            "CREATE TABLE entitas_pkp (id_ent INTEGER PRIMARY KEY, nama_entitas TEXT);\n"
            "CREATE TABLE dokumen_efaktur (id_dok INTEGER PRIMARY KEY, id_ent INTEGER, status_approval TEXT);\n"
            "CREATE TABLE detil_bkp (id_bkp INTEGER PRIMARY KEY, id_dok INTEGER, ppn_terutang INTEGER);\n"
            f"INSERT INTO entitas_pkp VALUES (1, '{co1}'), (2, '{co2}'), (3, '{co3}');\n"
            "INSERT INTO dokumen_efaktur VALUES (10, 1, 'TERBIT'), (11, 2, 'TERBIT'), (12, 3, 'DRAFT');\n"
            f"INSERT INTO detil_bkp VALUES (1, 10, {p1}), (2, 11, {p2}), (3, 12, 990000);"
        )
        gold_sql = (
            "SELECT ep.nama_entitas, COALESCE(SUM(CASE WHEN de.status_approval = 'TERBIT' THEN db.ppn_terutang ELSE 0 END), 0) AS ppn_terbit "
            "FROM entitas_pkp ep "
            "LEFT JOIN dokumen_efaktur de ON de.id_ent = ep.id_ent "
            "LEFT JOIN detil_bkp db ON db.id_dok = de.id_dok "
            "GROUP BY ep.nama_entitas ORDER BY ppn_terbit DESC, ep.nama_entitas ASC"
        )
        question = (
            f"Skema SQLite CoreTax `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Tampilkan seluruh `nama_entitas` PKP beserta total `ppn_terutang` dari faktur berstatus `'TERBIT'` (pakai `0` bila belum ada faktur terbit, melalui `LEFT JOIN` dan `COALESCE`), urut `ppn_terbit DESC, nama_entitas ASC`."
        )
        think = [
            "Karena wajib menampilkan semua PKP termasuk yang belum punya faktur `'TERBIT'`, gunakan `LEFT JOIN` dengan kondisi `CASE WHEN` di dalam `SUM`.",
            "Gunakan `COALESCE(..., 0)` agar entitas tanpa baris terbit bernilai `0`, bukan `NULL`.",
        ]
        steps = [
            "Lakukan `LEFT JOIN` dari `entitas_pkp` ke `dokumen_efaktur` dan `detil_bkp`.",
            "Hitung `COALESCE(SUM(CASE WHEN de.status_approval = 'TERBIT' THEN db.ppn_terutang ELSE 0 END), 0)` per entitas.",
        ]
        rubric = ["LEFT JOIN", "COALESCE", "TERBIT"]
        entities = [co1, co2, co3]

    elif arch == "sql_tst_bisnap_va":
        schema_seed = "tst_bisnap_va"
        co1, co2, co3 = rng.sample(companies, 3)
        a1, a2, a3 = [rng.randint(200, 800) * 1000 for _ in range(3)]
        schema_sql = (
            "CREATE TABLE mitra_fintech (id_mitra INTEGER PRIMARY KEY, nama_mitra TEXT);\n"
            "CREATE TABLE tagihan_va (id_va INTEGER PRIMARY KEY, id_mitra INTEGER, nominal_tagihan INTEGER);\n"
            "CREATE TABLE bayar_snap (id_byr INTEGER PRIMARY KEY, id_va INTEGER, biaya_admin INTEGER, kode_rc TEXT);\n"
            f"INSERT INTO mitra_fintech VALUES (1, '{co1}'), (2, '{co2}'), (3, '{co3}');\n"
            f"INSERT INTO tagihan_va VALUES (1, 1, {a1}), (2, 1, 150000), (3, 2, {a2}), (4, 3, {a3});\n"
            "INSERT INTO bayar_snap VALUES (10, 1, 2500, '2002500'), (11, 2, 2500, '2002500'), (12, 3, 2500, '2002500'), (13, 4, 0, '4042512');"
        )
        gold_sql = (
            "SELECT mf.nama_mitra, COUNT(bs.id_byr) AS trx_sukses, SUM(tv.nominal_tagihan - bs.biaya_admin) AS dana_bersih "
            "FROM mitra_fintech mf "
            "JOIN tagihan_va tv ON tv.id_mitra = mf.id_mitra "
            "JOIN bayar_snap bs ON bs.id_va = tv.id_va "
            "WHERE bs.kode_rc = '2002500' "
            "GROUP BY mf.nama_mitra HAVING COUNT(bs.id_byr) >= 1 ORDER BY dana_bersih DESC"
        )
        question = (
            f"Skema SQLite pembayaran VA BI-SNAP `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Tampilkan `nama_mitra`, jumlah transaksi sukses (`kode_rc = '2002500'`), dan total neto (`nominal_tagihan - biaya_admin`), urut dari `dana_bersih` tertinggi."
        )
        think = [
            "Transaksi VA yang sukses pada BI-SNAP ditandai `kode_rc = '2002500'`.",
            "Agregasikan jumlah transaksi dan neto per `nama_mitra` lalu urutkan menurun.",
        ]
        steps = [
            "Join `mitra_fintech`, `tagihan_va`, dan `bayar_snap`, saring `kode_rc = '2002500'`.",
            "Hitung `COUNT` dan `SUM(nominal_tagihan - biaya_admin)` per mitra.",
        ]
        rubric = ["mitra_fintech", "2002500", "bayar_snap"]
        entities = [co1, co2, co3]

    elif arch == "sql_tst_satusehat_poli":
        schema_seed = "tst_satusehat_poli"
        fk1, fk2 = rng.sample(faskes_pool, 2)
        p1, p2, p3 = rng.sample(SPLIT_PEOPLE[split], 3)
        t1, t2, t3 = rng.randint(150, 400) * 1000, rng.randint(180, 450) * 1000, rng.randint(200, 500) * 1000
        schema_sql = (
            "CREATE TABLE rs_rujukan (id_rs INTEGER PRIMARY KEY, nama_rs TEXT);\n"
            "CREATE TABLE pasien_ihs (id_pas INTEGER PRIMARY KEY, nama_pasien TEXT, no_ihs TEXT);\n"
            "CREATE TABLE rekam_encounter (id_enc INTEGER PRIMARY KEY, id_rs INTEGER, id_pas INTEGER, poli TEXT, tarif_klaim INTEGER, status_enc TEXT);\n"
            f"INSERT INTO rs_rujukan VALUES (1, '{fk1}'), (2, '{fk2}');\n"
            f"INSERT INTO pasien_ihs VALUES (1, '{p1}', 'P1001'), (2, '{p2}', 'P1002'), (3, '{p3}', 'P1003');\n"
            f"INSERT INTO rekam_encounter VALUES (1, 1, 1, 'POLI_UMUM', {t1}, 'finished'), (2, 1, 2, 'POLI_UMUM', {t2}, 'finished'), (3, 2, 3, 'POLI_ANAK', {t3}, 'finished'), (4, 2, 1, 'POLI_UMUM', 500000, 'cancelled');"
        )
        gold_sql = (
            "SELECT rr.nama_rs, re.poli, COUNT(re.id_enc) AS jml_kunjungan, ROUND(AVG(re.tarif_klaim), 2) AS rerata_tarif "
            "FROM rs_rujukan rr "
            "JOIN rekam_encounter re ON re.id_rs = rr.id_rs "
            "WHERE re.status_enc = 'finished' "
            "GROUP BY rr.nama_rs, re.poli ORDER BY rerata_tarif DESC"
        )
        question = (
            f"Skema SQLite SATUSEHAT `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Tampilkan `nama_rs`, `poli`, `jml_kunjungan`, dan rata-rata `tarif_klaim` (dibulatkan 2 desimal) khusus `status_enc = 'finished'`, diurutkan dari rata-rata tarif tertinggi."
        )
        think = [
            "Kelompokkan berdasarkan pasangan `nama_rs` dan `poli` setelah membuang kunjungan `cancelled`.",
            "Gunakan `ROUND(AVG(tarif_klaim), 2)` sesuai spesifikasi.",
        ]
        steps = [
            "Join `rs_rujukan` dan `rekam_encounter`, saring `status_enc = 'finished'`.",
            "Kelompokkan per `(nama_rs, poli)` dan urutkan `rerata_tarif DESC`.",
        ]
        rubric = ["rs_rujukan", "rekam_encounter", "finished", "ROUND"]
        entities = [fk1, fk2, p1, p2, p3]

    elif arch == "sql_tst_pengadaan_gov":
        schema_seed = "tst_pengadaan_gov"
        c1, c2, c3 = rng.sample(cities, 3)
        k1, k2, k3 = rng.randint(400, 900) * 1_000_000, rng.randint(300, 700) * 1_000_000, rng.randint(200, 500) * 1_000_000
        b1, b2 = int(k1 * 0.6), int(k2 * 0.5)
        schema_sql = (
            "CREATE TABLE dinas_pemda (id_dinas INTEGER PRIMARY KEY, pemda_kota TEXT);\n"
            "CREATE TABLE paket_lelang (id_paket INTEGER PRIMARY KEY, id_dinas INTEGER, nilai_kontrak INTEGER);\n"
            "CREATE TABLE realisasi_bayar (id_real INTEGER PRIMARY KEY, id_paket INTEGER, nominal_termin INTEGER);\n"
            f"INSERT INTO dinas_pemda VALUES (1, 'Dinas Kominfo {c1}'), (2, 'Dinas Kesehatan {c2}'), (3, 'Dinas PU {c3}');\n"
            f"INSERT INTO paket_lelang VALUES (10, 1, {k1}), (11, 2, {k2}), (12, 3, {k3});\n"
            f"INSERT INTO realisasi_bayar VALUES (1, 10, {b1}), (2, 11, {b2});"
        )
        gold_sql = (
            "SELECT dp.pemda_kota, (pl.nilai_kontrak - COALESCE(SUM(rb.nominal_termin), 0)) AS sisa_anggaran "
            "FROM dinas_pemda dp "
            "JOIN paket_lelang pl ON pl.id_dinas = dp.id_dinas "
            "LEFT JOIN realisasi_bayar rb ON rb.id_paket = pl.id_paket "
            "GROUP BY dp.pemda_kota, pl.id_paket, pl.nilai_kontrak "
            "ORDER BY sisa_anggaran DESC"
        )
        question = (
            f"Skema SQLite pengadaan daerah `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Hitung `sisa_anggaran` (`nilai_kontrak - COALESCE(SUM(nominal_termin), 0)`) bagi setiap paket beserta `pemda_kota` (termasuk paket yang belum memiliki termin bayar lewat `LEFT JOIN`), urutkan dari sisa terbesar."
        )
        think = [
            "Paket yang belum memiliki termin di `realisasi_bayar` harus tetap tampil lewat `LEFT JOIN` dan `COALESCE(..., 0)`.",
        ]
        steps = [
            "Join `dinas_pemda` dan `paket_lelang`, lalu `LEFT JOIN` ke `realisasi_bayar`.",
            "Hitung selisih `nilai_kontrak - COALESCE(SUM(nominal_termin), 0)` dan urutkan `DESC`.",
        ]
        rubric = ["LEFT JOIN", "COALESCE", "realisasi_bayar"]
        entities = [c1, c2, c3]

    else:  # sql_tst_umkm_retur
        schema_seed = "tst_umkm_retur"
        co1, co2 = rng.sample(companies, 2)
        q1, q2 = rng.randint(80, 150), rng.randint(90, 160)
        r1, r2 = rng.randint(5, 18), rng.randint(4, 15)
        schema_sql = (
            "CREATE TABLE pemasok_lokal (id_sup INTEGER PRIMARY KEY, nama_pemasok TEXT);\n"
            "CREATE TABLE kirim_barang (id_krm INTEGER PRIMARY KEY, id_sup INTEGER, qty_kirim INTEGER);\n"
            "CREATE TABLE klaim_retur (id_ret INTEGER PRIMARY KEY, id_krm INTEGER, qty_rusak INTEGER);\n"
            f"INSERT INTO pemasok_lokal VALUES (1, '{co1}'), (2, '{co2}');\n"
            f"INSERT INTO kirim_barang VALUES (10, 1, {q1}), (11, 2, {q2});\n"
            f"INSERT INTO klaim_retur VALUES (1, 10, {r1}), (2, 11, {r2});"
        )
        gold_sql = (
            "SELECT pl.nama_pemasok, SUM(kb.qty_kirim - COALESCE(kr.qty_rusak, 0)) AS unit_lolos "
            "FROM pemasok_lokal pl "
            "JOIN kirim_barang kb ON kb.id_sup = pl.id_sup "
            "LEFT JOIN klaim_retur kr ON kr.id_krm = kb.id_krm "
            "GROUP BY pl.nama_pemasok ORDER BY unit_lolos DESC"
        )
        question = (
            f"Skema SQLite pengendalian mutu pemasok `{schema_seed}`:\n```sql\n{schema_sql}\n```\n\n"
            "Tampilkan `nama_pemasok` dan total unit lolos inspeksi (`SUM(qty_kirim - COALESCE(qty_rusak, 0))`), urut menurun."
        )
        think = [
            "Gunakan `LEFT JOIN` ke `klaim_retur` dengan `COALESCE` agar pengiriman tanpa retur tetap menghitung penuh `qty_kirim`.",
        ]
        steps = [
            "Hubungkan `pemasok_lokal`, `kirim_barang`, dan `LEFT JOIN` `klaim_retur`.",
            "Hitung `SUM(qty_kirim - COALESCE(qty_rusak, 0))` per pemasok dan urutkan `DESC`.",
        ]
        rubric = ["pemasok_lokal", "COALESCE", "klaim_retur"]
        entities = [co1, co2]

    res = execute_sqlite_temp_db(schema_sql, gold_sql, ordered=ordered)
    assert res["ok"] and res["row_count"] > 0, f"Empty gold SQL result for {arch}"

    return {
        "archetype": arch,
        "schema_seed": schema_seed,
        "entities": entities,
        "question": question,
        "gold_answer": gold_sql,
        "rubric_keywords": rubric,
        "response": _fmt_sql_resp(think, steps, gold_sql),
        "proof_spec": {
            "kind": "sqlite_exec",
            "schema_sql": schema_sql,
            "gold_sql": gold_sql,
            "expected_rows": [list(r) for r in res["rows"]],
            "ordered": ordered,
        },
    }
